"""Style Profile API - Manage user style profiles"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from core.database import get_db
from models import schemas
from models.database import User, StyleProfile
from api.upload import get_current_user
from agents.trend_analysis import TrendAnalysisAgent

router = APIRouter()

@router.get("", response_model=schemas.StyleProfile)
async def get_style_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's style profile"""
    
    profile = db.query(StyleProfile).filter(
        StyleProfile.user_id == current_user.id
    ).order_by(StyleProfile.updated_at.desc()).first()
    
    if not profile:
        raise HTTPException(
            status_code=404,
            detail="No style profile found. Please upload portfolio images first."
        )
    
    return profile

@router.post("/regenerate", response_model=schemas.StyleProfile)
async def regenerate_style_profile(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Regenerate style profile from current portfolio"""
    
    # Queue regeneration task
    trend_agent = TrendAnalysisAgent(db)
    profile = await trend_agent.analyze_portfolio(current_user.id)
    
    return profile
