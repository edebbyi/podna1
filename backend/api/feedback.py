"""Feedback API - Handle user feedback and critiques"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from loguru import logger

from core.database import get_db
from models import schemas
from models.database import User, Feedback, Generation
from api.upload import get_current_user
from agents.feedback_learner import FeedbackLearnerAgent

router = APIRouter()

@router.post("", response_model=schemas.Feedback)
async def submit_feedback(
    feedback: schemas.FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit like/dislike/swipe feedback"""
    
    # Verify generation exists and belongs to user
    generation = db.query(Generation).filter(
        Generation.id == feedback.generation_id,
        Generation.user_id == current_user.id
    ).first()
    
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    # Create feedback record
    db_feedback = Feedback(
        user_id=current_user.id,
        generation_id=feedback.generation_id,
        type=feedback.type,
        note=feedback.note
    )
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    
    # Trigger learning agent
    learner = FeedbackLearnerAgent(db)
    await learner.process_feedback(db_feedback)
    
    logger.info(f"Feedback recorded: {feedback.type} for generation {feedback.generation_id}")
    
    return db_feedback

@router.post("/critique")
async def submit_critique(
    critique: schemas.CritiqueCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Submit text critique for targeted improvement"""
    
    # Verify generation exists
    generation = db.query(Generation).filter(
        Generation.id == critique.generation_id,
        Generation.user_id == current_user.id
    ).first()
    
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    # Create feedback with critique note
    db_feedback = Feedback(
        user_id=current_user.id,
        generation_id=critique.generation_id,
        type=schemas.FeedbackType.DISLIKE,  # Critique implies improvement needed
        note=critique.text
    )
    db.add(db_feedback)
    db.commit()
    
    # Parse critique and create learning event
    learner = FeedbackLearnerAgent(db)
    delta = await learner.parse_critique(critique.text)
    await learner.create_learning_event(
        user_id=current_user.id,
        generation_id=critique.generation_id,
        delta=delta
    )
    
    logger.info(f"Critique processed: '{critique.text}' -> delta: {delta}")
    
    return {"message": "Critique recorded", "delta": delta}
