"""
Pydantic models for API request/response validation
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum

# Enums
class FeedbackType(str, Enum):
    LIKE = "like"
    DISLIKE = "dislike"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"

class JobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class GenerationMode(str, Enum):
    EXPLORATORY = "exploratory"
    TARGETED = "targeted"

# Base schemas
class UserBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

# Portfolio schemas
class PortfolioBase(BaseModel):
    title: str

class PortfolioCreate(PortfolioBase):
    pass

class Portfolio(PortfolioBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

# Image schemas
class ImageBase(BaseModel):
    url_original: str
    url_preview: str
    width: Optional[int] = None
    height: Optional[int] = None

class Image(ImageBase):
    id: UUID
    portfolio_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

# Image descriptor schemas
class ImageDescriptorBase(BaseModel):
    garment_type: Optional[str] = None
    silhouette: Optional[str] = None
    fit: Optional[str] = None
    neckline: Optional[str] = None
    sleeve_length: Optional[str] = None
    fabric: Optional[str] = None
    finish: Optional[str] = None
    texture: Optional[str] = None
    color_palette: Optional[List[str]] = None
    pattern: Optional[str] = None
    embellishments: Optional[List[str]] = None
    lighting: Optional[Dict[str, Any]] = None
    camera: Optional[Dict[str, Any]] = None
    background: Optional[str] = None
    pose: Optional[str] = None

class ImageDescriptor(ImageDescriptorBase):
    id: UUID
    image_id: UUID
    raw_json: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Style profile schemas
class StyleLabel(BaseModel):
    name: str
    score: float

class StyleCluster(BaseModel):
    name: str
    weight: float
    signature: List[str]

class StyleProfileBase(BaseModel):
    clusters: List[Dict[str, Any]]
    summary_text: Optional[str] = None
    style_labels: Optional[List[StyleLabel]] = None

class StyleProfile(StyleProfileBase):
    id: UUID
    user_id: UUID
    garment_distribution: Optional[Dict[str, float]] = None
    color_distribution: Optional[Dict[str, float]] = None
    fabric_distribution: Optional[Dict[str, float]] = None
    updated_at: datetime
    version: int
    
    class Config:
        from_attributes = True

# Prompt schemas
class PromptBase(BaseModel):
    text: str
    json_spec: Optional[Dict[str, Any]] = None
    weights: Optional[Dict[str, float]] = None

class Prompt(PromptBase):
    id: UUID
    user_id: UUID
    image_id: Optional[UUID] = None
    created_at: datetime
    score: Optional[float] = None
    
    class Config:
        from_attributes = True

# Generation schemas
class GenerationParams(BaseModel):
    mode: GenerationMode = GenerationMode.EXPLORATORY
    constraints: Optional[Dict[str, Any]] = None
    count: int = Field(default=12, ge=1, le=50)
    width: int = Field(default=1024, ge=512, le=2048)
    height: int = Field(default=1024, ge=512, le=2048)

class GenerationBase(BaseModel):
    prompt_id: UUID
    provider: str = "imagen-4-ultra"
    params: Dict[str, Any]
    url: str
    width: Optional[int] = None
    height: Optional[int] = None
    seed: Optional[int] = None

class Generation(GenerationBase):
    id: UUID
    user_id: UUID
    url_upscaled: Optional[str] = None
    cost_cents: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Feedback schemas
class FeedbackCreate(BaseModel):
    generation_id: UUID
    type: FeedbackType
    note: Optional[str] = None

class Feedback(FeedbackCreate):
    id: UUID
    user_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True

# Critique schema
class CritiqueCreate(BaseModel):
    generation_id: UUID
    text: str

# Job schemas
class JobBase(BaseModel):
    type: str
    metadata: Optional[Dict[str, Any]] = None

class Job(JobBase):
    id: UUID
    user_id: UUID
    status: JobStatus
    progress: float
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Upload schemas
class UploadResponse(BaseModel):
    job_id: UUID
    status: str
    message: str

# Gallery filter schemas
class GalleryFilters(BaseModel):
    garment_type: Optional[str] = None
    color: Optional[str] = None
    fabric: Optional[str] = None
    cluster: Optional[str] = None
    liked_only: bool = False
    limit: int = Field(default=50, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

# Voice intent schemas
class VoiceIntent(BaseModel):
    action: str  # 'generate', 'filter', 'critique'
    filters: Optional[Dict[str, Any]] = None
    text: Optional[str] = None
