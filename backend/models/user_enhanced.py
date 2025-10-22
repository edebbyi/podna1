"""
Enhanced User model with onboarding and preference tracking
"""

from sqlalchemy import Column, String, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy import TIMESTAMP
import uuid
from core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255))
    
    # Authentication
    hashed_password = Column(String(255))  # For JWT auth
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Onboarding
    onboarding_completed = Column(Boolean, default=False)
    onboarding_step = Column(Integer, default=0)
    
    # User Profile
    role = Column(String(100))  # designer, creative_director, etc.
    company = Column(String(255))
    
    # Style Preferences (from onboarding)
    style_preferences = Column(JSONB)  # Stores all onboarding answers
    """
    Example structure:
    {
        "favorite_brands": ["The Row", "Jacquemus"],
        "style_descriptors": ["minimalist", "elegant"],
        "color_preferences": ["neutral", "monochrome"],
        "silhouettes": ["tailored", "oversized"],
        "occasions": ["editorial", "commercial"],
        "primary_goal": "inspiration",
        "generation_frequency": "daily",
        "team_size": "solo",
        "preferred_aspect_ratios": ["square", "portrait"],
        "output_styles": ["photorealistic", "editorial"],
        "detail_level": "high",
        "experimentation_level": "balanced"
    }
    """
    
    # Generation Settings (learned from onboarding + usage)
    generation_settings = Column(JSONB)
    """
    {
        "epsilon": 0.10,  # Exploration rate based on experimentation_level
        "default_width": 1024,
        "default_height": 1024,
        "default_count": 12,
        "default_style": "photorealistic",
        "temperature": 1.0
    }
    """
    
    # Usage Metrics
    total_generations = Column(Integer, default=0)
    total_likes = Column(Integer, default=0)
    total_dislikes = Column(Integer, default=0)
    total_critiques = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    last_login_at = Column(TIMESTAMP)
    onboarding_completed_at = Column(TIMESTAMP)
    
    # Relationships (from original model)
    # portfolios = relationship("Portfolio", back_populates="user")
    # style_profiles = relationship("StyleProfile", back_populates="user")
    # etc.
