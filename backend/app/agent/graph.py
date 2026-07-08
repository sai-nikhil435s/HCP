"""
The LangGraph agent that powers the "chat" side of the Log Interaction Screen.

How it works (the graph):

    [entry] --> agent_node --(LLM decides to call a tool?)--> tool_node --> agent_node
                    |
                    (no tool needed / done)
                    v
                 [END]

- agent_node: sends the conversation to the LLM, which is bound to our 5 tools.
  The LLM decides whether it needs to call a tool (e.g. "log_interaction") or
  just reply in plain text.
- tool_node: actually executes whichever tool the LLM asked for, and feeds the
  result back to the LLM so it can respond to the user in natural language.

This loop (agent -> tool -> agent) lets the model call multiple tools in
sequence if needed (e.g. search_interactions, then summarize_hcp_history).
"""
from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage

from app.agent.llm import get_llm
from app.agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """You are an AI assistant embedded in a pharma CRM, helping a
field sales rep log and manage their interactions with Healthcare Professionals (HCPs).

You have tools to log new interactions, edit existing ones, search past
interactions, summarize an HCP's history, and suggest next steps.

When the rep describes a visit/call/email in free text, use the log_interaction
tool. When they ask to change something, use edit_interaction. Be concise and
professional in your replies — this is used by busy sales reps in the field."""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    rep_name: str


def agent_node(state: AgentState):
    llm = get_llm(temperature=0.2).bind_tools(ALL_TOOLS)
    messages = state["messages"]

    # Ensure system prompt is present on first turn
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

    response = llm.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


def build_agent_graph():
    """Compiles and returns the LangGraph agent."""
    graph = StateGraph(AgentState)

    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


# Compiled once at import time, reused across requests
hcp_agent = build_agent_graph()
