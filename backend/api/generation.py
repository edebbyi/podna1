"""
Generation API - Handle image generation requests
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from loguru import logger

from core.database import get_db
from core.config import settings
from models import schemas
from models.database import User, StyleProfile, Generation
from api.upload import get_current_user
from agents.prompt_builder import PromptBuilderAgent
from agents.generation import ImageGenerationAgent

router = APIRouter()

@router.post("", response_model=List[schemas.Generation])
async def generate_images(
    params: schemas.GenerationParams,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate images based on user's style profile
    Supports two modes:
    - exploratory: AI explores variations
    - targeted: User provides specific constraints
    """
    
    # Get user's style profile
    style_profile = db.query(StyleProfile).filter(
        StyleProfile.user_id == current_user.id
    ).order_by(StyleProfile.updated_at.desc()).first()
    
    if not style_profile:
        raise HTTPException(
            status_code=400,
            detail="No style profile found. Please upload portfolio images first."
        )
    
    # Validate generation count
    if params.count > settings.MAX_GENERATION_BATCH:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum batch size is {settings.MAX_GENERATION_BATCH}"
        )
    
    logger.info(
        f"Generating {params.count} images for user {current_user.email} "
        f"in {params.mode} mode"
    )
    
    # Initialize agents
    prompt_builder = PromptBuilderAgent(db)
    image_generator = ImageGenerationAgent(db)
    
    # Build prompts
    prompts = await prompt_builder.build_prompts(
        user_id=current_user.id,
        style_profile=style_profile,
        mode=params.mode,
        constraints=params.constraints,
        count=params.count
    )
    
    # Generate images
    generations = []
    for prompt_data in prompts:
        try:
            generation = await image_generator.generate(
                user_id=current_user.id,
                prompt=prompt_data['prompt'],
                prompt_id=prompt_data['prompt_id'],
                width=params.width,
                height=params.height
            )
            generations.append(generation)
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            continue
    
    if not generations:
        raise HTTPException(
            status_code=500,
            detail="Image generation failed"
        )
    
    logger.info(f"Successfully generated {len(generations)} images")
    
    return generations

@router.get("/gallery", response_model=List[schemas.Generation])
async def get_gallery(
    filters: schemas.GalleryFilters = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get generated images gallery with optional filters
    """
    
    query = db.query(Generation).filter(Generation.user_id == current_user.id)
    
    # Apply filters
    if filters.liked_only:
        from models.database import Feedback, FeedbackType
        query = query.join(Feedback).filter(
            Feedback.type == FeedbackType.LIKE
        )
    
    # Order by newest first
    query = query.order_by(Generation.created_at.desc())
    
    # Pagination
    query = query.offset(filters.offset).limit(filters.limit)
    
    generations = query.all()
    
    return generations

@router.get("/{generation_id}", response_model=schemas.Generation)
async def get_generation(
    generation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific generation by ID"""
    
    generation = db.query(Generation).filter(
        Generation.id == generation_id,
        Generation.user_id == current_user.id
    ).first()
    
    if not generation:
        raise HTTPException(status_code=404, detail="Generation not found")
    
    return generation
