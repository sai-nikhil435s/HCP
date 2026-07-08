"""
Standard CRUD endpoints — used by the FORM side of the Log Interaction Screen
(as opposed to the chat side, which goes through /chat and the LangGraph agent).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Interaction
from app.schemas import InteractionCreate, InteractionUpdate

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.get("/")
def list_interactions(db: Session = Depends(get_db)):
    interactions = db.query(Interaction).order_by(Interaction.interaction_date.desc()).all()
    return [i.to_dict() for i in interactions]


@router.get("/{interaction_id}")
def get_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction.to_dict()


@router.post("/")
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    interaction = Interaction(**payload.model_dump(exclude_none=True))
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction.to_dict()


@router.put("/{interaction_id}")
def update_interaction(interaction_id: str, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction.to_dict()


@router.delete("/{interaction_id}")
def delete_interaction(interaction_id: str, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"status": "deleted", "id": interaction_id}
