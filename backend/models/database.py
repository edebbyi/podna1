"""
SQLAlchemy ORM models for Podna database
"""

from sqlalchemy import Column, String, Integer, Float, Text, ForeignKey, TIMESTAMP, JSON, BigInteger, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from core.database import Base

class FeedbackType(str, enum.Enum):
    LIKE = "like"
    DISLIKE = "dislike"
    SWIPE_LEFT = "swipe_left"
    SWIPE_RIGHT = "swipe_right"

class JobStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    portfolios = relationship("Portfolio", back_populates="user", cascade="all, delete-orphan")
    style_profiles = relationship("StyleProfile", back_populates="user", cascade="all, delete-orphan")
    prompts = relationship("Prompt", back_populates="user", cascade="all, delete-orphan")
    generations = relationship("Generation", back_populates="user", cascade="all, delete-orphan")

class Portfolio(Base):
    __tablename__ = "portfolios"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="portfolios")
    images = relationship("Image", back_populates="portfolio", cascade="all, delete-orphan")

class Image(Base):
    __tablename__ = "images"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey("portfolios.id", ondelete="CASCADE"), nullable=False)
    url_original = Column(Text, nullable=False)
    url_preview = Column(Text, nullable=False)
    width = Column(Integer)
    height = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="images")
    embeddings = relationship("ImageEmbedding", back_populates="image", cascade="all, delete-orphan")
    descriptors = relationship("ImageDescriptor", back_populates="image", cascade="all, delete-orphan", uselist=False)

class ImageEmbedding(Base):
    __tablename__ = "image_embeddings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    image_id = Column(UUID(as_uuid=True), ForeignKey("images.id", ondelete="CASCADE"), nullable=False)
    # vector column is handled by pgvector extension - defined in SQL
    model_name = Column(String(100), default="clip-vit-b32")
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    image = relationship("Image", back_populates="embeddings")

class ImageDescriptor(Base):
    __tablename__ = "image_descriptors"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    image_id = Column(UUID(as_uuid=True), ForeignKey("images.id", ondelete="CASCADE"), nullable=False)
    garment_type = Column(String(100))
    silhouette = Column(String(100))
    fit = Column(String(100))
    neckline = Column(String(100))
    sleeve_length = Column(String(100))
    fabric = Column(String(100))
    finish = Column(String(100))
    texture = Column(String(100))
    color_palette = Column(JSONB)
    pattern = Column(String(100))
    embellishments = Column(JSONB)
    lighting = Column(JSONB)
    camera = Column(JSONB)
    background = Column(Text)
    pose = Column(Text)
    raw_json = Column(JSONB)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    image = relationship("Image", back_populates="descriptors")

class StyleProfile(Base):
    __tablename__ = "style_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    clusters = Column(JSONB, nullable=False)
    summary_text = Column(Text)
    garment_distribution = Column(JSONB)
    color_distribution = Column(JSONB)
    fabric_distribution = Column(JSONB)
    style_labels = Column(JSONB)
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    version = Column(Integer, default=1)
    
    # Relationships
    user = relationship("User", back_populates="style_profiles")

class Prompt(Base):
    __tablename__ = "prompts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    image_id = Column(UUID(as_uuid=True), ForeignKey("images.id", ondelete="SET NULL"), nullable=True)
    text = Column(Text, nullable=False)
    json_spec = Column(JSONB)
    weights = Column(JSONB)
    created_at = Column(TIMESTAMP, server_default=func.now())
    score = Column(Float)
    
    # Relationships
    user = relationship("User", back_populates="prompts")
    generations = relationship("Generation", back_populates="prompt")

class Generation(Base):
    __tablename__ = "generations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    prompt_id = Column(UUID(as_uuid=True), ForeignKey("prompts.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(100), default="imagen-4-ultra")
    params = Column(JSONB, nullable=False)
    url = Column(Text, nullable=False)
    url_upscaled = Column(Text)
    width = Column(Integer)
    height = Column(Integer)
    seed = Column(BigInteger)
    cost_cents = Column(Integer)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="generations")
    prompt = relationship("Prompt", back_populates="generations")
    feedback = relationship("Feedback", back_populates="generation", cascade="all, delete-orphan")

class Feedback(Base):
    __tablename__ = "feedback"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    generation_id = Column(UUID(as_uuid=True), ForeignKey("generations.id", ondelete="CASCADE"), nullable=False)
    type = Column(SQLEnum(FeedbackType), nullable=False)
    note = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())
    
    # Relationships
    generation = relationship("Generation", back_populates="feedback")

class LearningEvent(Base):
    __tablename__ = "learning_events"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    generation_id = Column(UUID(as_uuid=True), ForeignKey("generations.id", ondelete="SET NULL"), nullable=True)
    delta = Column(JSONB, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(100), nullable=False)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING)
    progress = Column(Float, default=0.0)
    error = Column(Text)
    metadata = Column(JSONB)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
