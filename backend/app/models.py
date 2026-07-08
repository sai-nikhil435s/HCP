"""
SQLAlchemy ORM models.
"""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class Interaction(Base):
    """
    A single logged interaction between a sales rep and a Healthcare Professional (HCP).
    """
    __tablename__ = "interactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    hcp_name = Column(String(255), nullable=False)
    rep_name = Column(String(255), nullable=False)

    interaction_date = Column(DateTime, default=datetime.utcnow)  # combined date+time
    interaction_type = Column(String(50), default="Meeting")      # Meeting, Call, Email, Video

    attendees = Column(String(500), nullable=True)                # comma-separated names

    topics_discussed = Column(Text, nullable=True)
    materials_shared = Column(Text, nullable=True)                # e.g. "Brochures"
    samples_distributed = Column(Text, nullable=True)              # e.g. "10x Product X samples"

    sentiment = Column(String(50), nullable=True)                 # positive, neutral, negative

    outcomes = Column(Text, nullable=True)                        # key outcomes/agreements
    follow_up_actions = Column(Text, nullable=True)                # next steps

    notes = Column(Text, nullable=True)                           # raw free text from rep

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": str(self.id),
            "hcp_name": self.hcp_name,
            "rep_name": self.rep_name,
            "interaction_date": self.interaction_date.isoformat() if self.interaction_date else None,
            "interaction_type": self.interaction_type,
            "attendees": self.attendees,
            "topics_discussed": self.topics_discussed,
            "materials_shared": self.materials_shared,
            "samples_distributed": self.samples_distributed,
            "sentiment": self.sentiment,
            "outcomes": self.outcomes,
            "follow_up_actions": self.follow_up_actions,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
