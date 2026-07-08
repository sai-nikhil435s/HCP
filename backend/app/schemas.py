"""
Pydantic schemas — define the shape of data going in/out of the API.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class InteractionCreate(BaseModel):
    hcp_name: str
    rep_name: str
    interaction_date: Optional[datetime] = None
    interaction_type: Optional[str] = "Meeting"
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    notes: Optional[str] = None


class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    rep_name: Optional[str] = None
    interaction_date: Optional[datetime] = None
    interaction_type: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    notes: Optional[str] = None


class InteractionOut(BaseModel):
    id: str
    hcp_name: str
    rep_name: str
    interaction_date: Optional[str]
    interaction_type: Optional[str]
    attendees: Optional[str]
    topics_discussed: Optional[str]
    materials_shared: Optional[str]
    samples_distributed: Optional[str]
    sentiment: Optional[str]
    outcomes: Optional[str]
    follow_up_actions: Optional[str]
    notes: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]


class ChatMessage(BaseModel):
    """A single message sent from the frontend chat interface to the agent."""
    message: str
    rep_name: str = "Unknown Rep"


class ChatResponse(BaseModel):
    """What the agent sends back to the chat UI."""
    reply: str
    tool_used: Optional[str] = None
    interaction: Optional[dict] = None
