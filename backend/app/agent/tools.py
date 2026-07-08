"""
The 5 tools available to the LangGraph HCP agent.

Each tool is a plain Python function decorated with @tool so LangGraph/LangChain
can present it to the LLM as something it's allowed to call. The LLM decides
WHICH tool to call and WITH WHAT arguments; the function itself does the real work
(talking to the database, formatting data, etc).
"""
import json
from datetime import datetime
from typing import Optional

from langchain_core.tools import tool

from app.database import SessionLocal
from app.models import Interaction
from app.agent.llm import get_llm


# ---------------------------------------------------------------------------
# Tool 1 (required): Log Interaction
# ---------------------------------------------------------------------------
@tool
def log_interaction(raw_text: str, rep_name: str = "Unknown Rep") -> str:
    """
    Logs a new HCP interaction from free-form text typed/spoken by a sales rep.

    Uses the LLM to extract structured fields (HCP name, date/time, interaction
    type, attendees, topics discussed, materials/samples shared, sentiment,
    outcomes, follow-up actions) from the raw text, then saves a new row to
    the database.

    Args:
        raw_text: The rep's free-form description of what happened, e.g.
            "Met Dr. Sharma today, discussed side effects of Drug X, she wants
            more clinical trial data before prescribing, shared brochures,
            follow up in 2 weeks"
        rep_name: Name of the sales rep logging this interaction.
    """
    llm = get_llm(temperature=0)
    now_iso = datetime.utcnow().isoformat()

    extraction_prompt = f"""Extract structured data from this sales rep's note about a
meeting with a healthcare professional (HCP). Return ONLY valid JSON, no other text,
with exactly these keys:
- hcp_name (string)
- interaction_date (ISO 8601 datetime string; if the rep says "today"/doesn't
  specify, use "{now_iso}"; if they mention a relative or specific date, resolve it
  relative to "{now_iso}")
- interaction_type (one of: Meeting, Call, Email, Video — guess "Meeting" if unclear)
- attendees (comma-separated names mentioned, or null)
- topics_discussed (short summary string)
- materials_shared (short string describing any materials/brochures mentioned, or null)
- samples_distributed (short string describing any samples mentioned, or null)
- sentiment (one of: positive, neutral, negative)
- outcomes (short string of key outcomes/agreements, or null)
- follow_up_actions (short string, or null if none mentioned)

Note: "{raw_text}"

JSON:"""

    response = llm.invoke(extraction_prompt)
    content = response.content.strip()
    content = content.replace("```json", "").replace("```", "").strip()

    try:
        extracted = json.loads(content)
    except json.JSONDecodeError:
        extracted = {
            "hcp_name": "Unknown HCP",
            "interaction_date": now_iso,
            "interaction_type": "Meeting",
            "attendees": None,
            "topics_discussed": None,
            "materials_shared": None,
            "samples_distributed": None,
            "sentiment": "neutral",
            "outcomes": None,
            "follow_up_actions": None,
        }

    try:
        parsed_date = datetime.fromisoformat(extracted.get("interaction_date", now_iso))
    except (ValueError, TypeError):
        parsed_date = datetime.utcnow()

    db = SessionLocal()
    try:
        interaction = Interaction(
            hcp_name=extracted.get("hcp_name") or "Unknown HCP",
            rep_name=rep_name,
            interaction_date=parsed_date,
            interaction_type=extracted.get("interaction_type") or "Meeting",
            attendees=extracted.get("attendees"),
            topics_discussed=extracted.get("topics_discussed"),
            materials_shared=extracted.get("materials_shared"),
            samples_distributed=extracted.get("samples_distributed"),
            sentiment=extracted.get("sentiment") or "neutral",
            outcomes=extracted.get("outcomes"),
            follow_up_actions=extracted.get("follow_up_actions"),
            notes=raw_text,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        result = {
            "message": f"Logged interaction with {interaction.hcp_name}. "
                       f"Topics: {interaction.topics_discussed}. Sentiment: {interaction.sentiment}.",
            "interaction": interaction.to_dict(),
        }
        return json.dumps(result)
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 2 (required): Edit Interaction
# ---------------------------------------------------------------------------
@tool
def edit_interaction(interaction_id: str, field: str, new_value: str) -> str:
    """
    Edits a single field of an already-logged interaction, leaving all other
    fields unchanged.

    Args:
        interaction_id: The UUID of the interaction to update (rep must provide
            or reference this, e.g. "the one I just logged").
        field: Which field to change. Must be one of: hcp_name, interaction_type,
            attendees, topics_discussed, materials_shared, samples_distributed,
            sentiment, outcomes, follow_up_actions, notes.
        new_value: The new value for that field.
    """
    allowed_fields = {
        "hcp_name", "interaction_type", "attendees", "topics_discussed",
        "materials_shared", "samples_distributed", "sentiment", "outcomes",
        "follow_up_actions", "notes",
    }
    if field not in allowed_fields:
        return f"Cannot edit '{field}'. Allowed fields: {', '.join(allowed_fields)}"

    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with id {interaction_id}"

        setattr(interaction, field, new_value)
        interaction.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(interaction)
        result = {
            "message": f"Updated {field} to '{new_value}' for {interaction.hcp_name}.",
            "interaction": interaction.to_dict(),
        }
        return json.dumps(result)
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 3: Search Past Interactions
# ---------------------------------------------------------------------------
@tool
def search_interactions(hcp_name: Optional[str] = None, topic: Optional[str] = None, limit: int = 5) -> str:
    """
    Searches past logged interactions, optionally filtering by HCP name and/or topic.

    Args:
        hcp_name: Filter to interactions with this HCP (partial match ok).
        topic: Filter to interactions mentioning this topic (partial match ok).
        limit: Max number of results to return.
    """
    db = SessionLocal()
    try:
        query = db.query(Interaction)
        if hcp_name:
            query = query.filter(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
        if topic:
            query = query.filter(Interaction.topics_discussed.ilike(f"%{topic}%"))
        results = query.order_by(Interaction.interaction_date.desc()).limit(limit).all()

        if not results:
            return "No matching interactions found."

        lines = [
            f"- [{r.id}] {r.interaction_date.strftime('%Y-%m-%d') if r.interaction_date else '?'} "
            f"with {r.hcp_name}: {r.topics_discussed or 'no topic'} ({r.sentiment or 'unknown sentiment'})"
            for r in results
        ]
        return "\n".join(lines)
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 4: Summarize HCP History
# ---------------------------------------------------------------------------
@tool
def summarize_hcp_history(hcp_name: str) -> str:
    """
    Pulls all past interactions with a given HCP and produces an LLM-generated
    summary of the relationship history and trends (sentiment over time,
    recurring concerns, topics discussed).

    Args:
        hcp_name: Name of the HCP to summarize history for.
    """
    db = SessionLocal()
    try:
        results = (
            db.query(Interaction)
            .filter(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
            .order_by(Interaction.interaction_date.asc())
            .all()
        )
        if not results:
            return f"No interaction history found for {hcp_name}."

        history_text = "\n".join(
            f"{r.interaction_date.strftime('%Y-%m-%d') if r.interaction_date else '?'}: "
            f"topics={r.topics_discussed}, sentiment={r.sentiment}, outcomes={r.outcomes}"
            for r in results
        )
    finally:
        db.close()

    llm = get_llm(temperature=0.3)
    prompt = f"""Summarize this sales rep's interaction history with HCP "{hcp_name}"
in 3-4 sentences. Highlight sentiment trend, recurring topics/concerns, and
anything the rep should know before the next visit.

History:
{history_text}

Summary:"""
    response = llm.invoke(prompt)
    return response.content.strip()


# ---------------------------------------------------------------------------
# Tool 5: Suggest Next Steps
# ---------------------------------------------------------------------------
@tool
def suggest_next_steps(interaction_id: str) -> str:
    """
    Given a logged interaction, uses the LLM to suggest recommended next steps
    / follow-up actions for the sales rep.

    Args:
        interaction_id: The UUID of the interaction to generate suggestions for.
    """
    db = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with id {interaction_id}"
        details = (
            f"HCP: {interaction.hcp_name}, topics: {interaction.topics_discussed}, "
            f"sentiment: {interaction.sentiment}, outcomes: {interaction.outcomes}"
        )
    finally:
        db.close()

    llm = get_llm(temperature=0.4)
    prompt = f"""Based on this HCP interaction, suggest 2-3 concrete next steps
the sales rep should take. Be specific and actionable.

Interaction details: {details}

Next steps:"""
    response = llm.invoke(prompt)
    return response.content.strip()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    search_interactions,
    summarize_hcp_history,
    suggest_next_steps,
]
