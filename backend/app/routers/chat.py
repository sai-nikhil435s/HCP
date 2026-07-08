"""
Chat endpoint — used by the CHAT (right panel) side of the Log Interaction Screen.
Every message here goes through the LangGraph agent, which decides which
tool(s) to call (log_interaction, edit_interaction, search, summarize, etc).

The LEFT-PANEL form is never edited directly by the user — it only ever
reflects whatever the agent's tools have written to the database. That's why
this endpoint parses structured JSON out of the log_interaction /
edit_interaction tool results and returns it as `interaction` in the response,
so the frontend can update the read-only form immediately.
"""
import json

from fastapi import APIRouter
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from app.agent.graph import hcp_agent
from app.schemas import ChatMessage, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])

# NOTE: For simplicity this keeps conversation history + "last touched interaction"
# in memory, per rep name. In production you'd persist this (e.g. Redis or DB)
# keyed by session/user instead.
_conversation_memory: dict[str, list] = {}


@router.post("/", response_model=ChatResponse)
def chat_with_agent(payload: ChatMessage):
    history = _conversation_memory.get(payload.rep_name, [])
    history.append(HumanMessage(content=payload.message))

    result = hcp_agent.invoke({"messages": history, "rep_name": payload.rep_name})

    new_messages = result["messages"]
    _conversation_memory[payload.rep_name] = new_messages

    reply_text = ""
    tool_used = None
    interaction_data = None

    for msg in new_messages:
        if isinstance(msg, ToolMessage) and msg.name in ("log_interaction", "edit_interaction"):
            tool_used = msg.name
            try:
                parsed = json.loads(msg.content)
                interaction_data = parsed.get("interaction")
            except (json.JSONDecodeError, AttributeError):
                pass
        elif isinstance(msg, ToolMessage):
            tool_used = msg.name

    for msg in reversed(new_messages):
        if isinstance(msg, AIMessage) and msg.content:
            reply_text = msg.content
            break

    return ChatResponse(reply=reply_text or "Done.", tool_used=tool_used, interaction=interaction_data)
