"""Portfolio API - Manage user portfolios and images"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from models import schemas
from models.database import User, Portfolio, Image
from api.upload import get_current_user

router = APIRouter()

@router.get("", response_model=List[schemas.Portfolio])
async def get_portfolios(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all portfolios for current user"""
    portfolios = db.query(Portfolio).filter(
        Portfolio.user_id == current_user.id
    ).all()
    return portfolios

@router.get("/{portfolio_id}/images", response_model=List[schemas.Image])
async def get_portfolio_images(
    portfolio_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all images in a portfolio"""
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()
    
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    images = db.query(Image).filter(
        Image.portfolio_id == portfolio_id
    ).all()
    
    return images
