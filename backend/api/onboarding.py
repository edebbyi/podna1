"""
Onboarding API - Multi-step user onboarding with preference learning
Critical for understanding user's aesthetic and design preferences
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from uuid import UUID
import json

from core.database import get_db
from models.database import User, Portfolio
from api.upload import get_current_user

router = APIRouter()

# Onboarding step schemas
class OnboardingStep1(BaseModel):
    """Step 1: Basic Info"""
    name: str
    email: EmailStr
    role: str  # "designer", "creative_director", "brand_manager", "student", "other"
    company: Optional[str] = None

class OnboardingStep2(BaseModel):
    """Step 2: Style Preferences"""
    favorite_brands: List[str]  # ["Jacquemus", "The Row", "Bottega Veneta"]
    style_descriptors: List[str]  # ["minimalist", "avant-garde", "classic", "streetwear"]
    color_preferences: List[str]  # ["neutral", "bold", "monochrome", "colorful"]
    silhouettes: List[str]  # ["oversized", "tailored", "fluid", "structured"]
    occasions: List[str]  # ["editorial", "commercial", "runway", "everyday"]

class OnboardingStep3(BaseModel):
    """Step 3: Design Goals"""
    primary_goal: str  # "inspiration", "client_presentations", "trend_forecasting", "portfolio_building"
    secondary_goals: List[str]
    generation_frequency: str  # "daily", "weekly", "monthly", "as_needed"
    team_size: str  # "solo", "small_team", "large_team"

class OnboardingStep4(BaseModel):
    """Step 4: Technical Preferences"""
    preferred_aspect_ratios: List[str]  # ["square", "portrait", "landscape"]
    output_styles: List[str]  # ["photorealistic", "editorial", "sketch", "mood_board"]
    detail_level: str  # "high", "medium", "low"
    experimentation_level: str  # "conservative", "balanced", "experimental"

class OnboardingComplete(BaseModel):
    """Complete onboarding data"""
    step1: OnboardingStep1
    step2: OnboardingStep2
    step3: OnboardingStep3
    step4: OnboardingStep4
    portfolio_images: Optional[int] = None  # Number of images uploaded


@router.post("/step1")
async def onboarding_step1(
    data: OnboardingStep1,
    db: Session = Depends(get_db)
):
    """
    Step 1: Collect basic user information
    This is the first interaction - set the tone!
    """
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Create user with onboarding metadata
    user = User(
        email=data.email,
        name=data.name,
        # Store onboarding data in a metadata field (you'd add this to the User model)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {
        "user_id": user.id,
        "step": 1,
        "message": f"Welcome {data.name}! Let's learn about your style.",
        "next_step": "/onboarding/step2"
    }


@router.post("/step2")
async def onboarding_step2(
    data: OnboardingStep2,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Step 2: Capture style preferences
    This is CRITICAL - it seeds the initial style profile
    """
    
    # Store preferences (would normally save to user profile/metadata)
    onboarding_data = {
        "favorite_brands": data.favorite_brands,
        "style_descriptors": data.style_descriptors,
        "color_preferences": data.color_preferences,
        "silhouettes": data.silhouettes,
        "occasions": data.occasions,
    }
    
    # You'd save this to a user_preferences table or JSONB field
    
    return {
        "step": 2,
        "message": "Great! Your style preferences have been captured.",
        "insights": {
            "detected_aesthetic": _detect_aesthetic(data),
            "brand_alignment": _analyze_brand_alignment(data.favorite_brands),
        },
        "next_step": "/onboarding/step3"
    }


@router.post("/step3")
async def onboarding_step3(
    data: OnboardingStep3,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Step 3: Understand design goals and usage patterns
    Helps us recommend features and set generation parameters
    """
    
    # Store goal-related preferences
    goals_data = {
        "primary_goal": data.primary_goal,
        "secondary_goals": data.secondary_goals,
        "generation_frequency": data.generation_frequency,
        "team_size": data.team_size,
    }
    
    # Recommend features based on goals
    recommendations = _recommend_features(data)
    
    return {
        "step": 3,
        "message": "Perfect! We understand your goals.",
        "recommendations": recommendations,
        "next_step": "/onboarding/step4"
    }


@router.post("/step4")
async def onboarding_step4(
    data: OnboardingStep4,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Step 4: Technical preferences for generation
    Sets default generation parameters
    """
    
    # Store technical preferences
    tech_prefs = {
        "preferred_aspect_ratios": data.preferred_aspect_ratios,
        "output_styles": data.output_styles,
        "detail_level": data.detail_level,
        "experimentation_level": data.experimentation_level,
    }
    
    # Set epsilon (exploration rate) based on experimentation level
    epsilon = {
        "conservative": 0.05,
        "balanced": 0.10,
        "experimental": 0.20,
    }[data.experimentation_level]
    
    return {
        "step": 4,
        "message": "All set! Now let's add some portfolio images.",
        "settings_configured": {
            "exploration_rate": epsilon,
            "default_aspect_ratio": data.preferred_aspect_ratios[0] if data.preferred_aspect_ratios else "square",
            "output_style": data.output_styles[0] if data.output_styles else "photorealistic",
        },
        "next_step": "/onboarding/upload-portfolio"
    }


@router.post("/upload-portfolio")
async def upload_portfolio_onboarding(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Step 5: Upload portfolio images (can be individual files or ZIP)
    This is the most important step - it creates the baseline style profile
    """
    
    if len(files) < 10:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least 10 images to create an accurate style profile. "
                   "For best results, we recommend 50+ images."
        )
    
    # Process uploads (would integrate with existing upload logic)
    # For now, just acknowledge
    
    return {
        "step": 5,
        "message": f"Excellent! Analyzing {len(files)} images...",
        "status": "processing",
        "estimated_time": len(files) * 2,  # ~2 seconds per image
        "next_step": "/onboarding/generate-first"
    }


@router.post("/generate-first")
async def generate_first_images(
    count: int = 12,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Step 6: Generate first batch of images
    This is the "aha moment" - user sees their style come to life
    """
    
    # Trigger generation with user's learned preferences
    # This would call the generation agent
    
    return {
        "step": 6,
        "message": "Generating your first personalized designs...",
        "status": "generating",
        "count": count,
        "next_step": "/onboarding/complete"
    }


@router.post("/complete")
async def complete_onboarding(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Final step: Mark onboarding as complete and show tutorial
    """
    
    # Mark user as onboarded
    # Update user.onboarding_completed = True
    
    return {
        "completed": True,
        "message": "Welcome to Podna! Your AI design partner is ready.",
        "tutorial": {
            "like_dislike": "Click heart to like, X to dislike. We learn from every interaction.",
            "critique": "Click any image and add text feedback like 'make this blue' or 'longer sleeves'",
            "regenerate": "Generate more images anytime - your style profile improves with each batch",
            "style_profile": "View your evolving style profile to see what Podna has learned",
        },
        "redirect": "/gallery"
    }


# Helper functions
def _detect_aesthetic(data: OnboardingStep2) -> str:
    """Analyze style preferences to detect overall aesthetic"""
    
    # Simple heuristic - in production, this could use ML
    descriptors = set(data.style_descriptors)
    
    if {"minimalist", "clean", "simple"} & descriptors:
        return "Minimalist Modern"
    elif {"avant-garde", "experimental", "conceptual"} & descriptors:
        return "Avant-Garde"
    elif {"classic", "timeless", "elegant"} & descriptors:
        return "Classic Elegance"
    elif {"streetwear", "urban", "casual"} & descriptors:
        return "Contemporary Streetwear"
    elif {"bohemian", "romantic", "flowing"} & descriptors:
        return "Romantic Bohemian"
    else:
        return "Eclectic Contemporary"


def _analyze_brand_alignment(brands: List[str]) -> dict:
    """Analyze brand preferences to understand aesthetic leanings"""
    
    # Map brands to aesthetic categories
    brand_aesthetics = {
        "The Row": "minimalist luxury",
        "Jacquemus": "mediterranean modern",
        "Bottega Veneta": "quiet luxury",
        "Balenciaga": "avant-garde",
        "Celine": "understated chic",
        "Off-White": "streetwear luxury",
        "Lemaire": "architectural minimalism",
        "Khaite": "american sensibility",
    }
    
    alignments = [brand_aesthetics.get(brand, "contemporary") for brand in brands]
    
    return {
        "primary_aesthetic": max(set(alignments), key=alignments.count) if alignments else "contemporary",
        "diversity_score": len(set(alignments)) / max(len(alignments), 1),
    }


def _recommend_features(data: OnboardingStep3) -> dict:
    """Recommend features based on user goals"""
    
    recommendations = {
        "inspiration": [
            "Daily generation batches",
            "Mood board collections",
            "Save favorites to Pinterest-style boards"
        ],
        "client_presentations": [
            "High-resolution exports",
            "Presentation templates",
            "Shareable galleries"
        ],
        "trend_forecasting": [
            "Trend analysis dashboard",
            "Seasonal predictions",
            "Color palette evolution"
        ],
        "portfolio_building": [
            "Consistent aesthetic across generations",
            "Portfolio curation tools",
            "Export options"
        ],
    }
    
    return {
        "recommended_features": recommendations.get(data.primary_goal, []),
        "suggested_frequency": data.generation_frequency,
        "team_features": data.team_size != "solo",
    }


@router.get("/status")
async def get_onboarding_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current onboarding progress"""
    
    # This would check what steps are completed
    return {
        "completed": False,  # Would check user.onboarding_completed
        "current_step": 1,
        "steps": {
            "step1": {"completed": True, "label": "Basic Info"},
            "step2": {"completed": False, "label": "Style Preferences"},
            "step3": {"completed": False, "label": "Design Goals"},
            "step4": {"completed": False, "label": "Technical Preferences"},
            "step5": {"completed": False, "label": "Portfolio Upload"},
            "step6": {"completed": False, "label": "First Generation"},
        }
    }
