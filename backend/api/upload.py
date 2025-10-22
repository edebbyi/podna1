"""
Upload API - Handle ZIP file uploads and trigger ingestion
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from uuid import uuid4
from loguru import logger

from core.database import get_db
from core.config import settings
from models import schemas
from models.database import User, Job, JobStatus
from workers.ingestion_task import process_upload

router = APIRouter()

def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current authenticated user - simplified for MVP"""
    # In production, implement proper JWT authentication
    user = db.query(User).filter(User.email == "demo@podna.ai").first()
    if not user:
        user = User(email="demo@podna.ai", name="Demo User")
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

@router.post("/zip", response_model=schemas.UploadResponse)
async def upload_zip(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a ZIP file containing portfolio images (minimum 50 images)
    Returns a job_id for tracking progress
    """
    
    # Validate file
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="File must be a ZIP archive")
    
    # Check file size
    contents = await file.read()
    if len(contents) > settings.UPLOAD_MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {settings.UPLOAD_MAX_SIZE / 1024 / 1024}MB"
        )
    
    # Create job record
    job = Job(
        id=uuid4(),
        user_id=current_user.id,
        type="ingestion",
        status=JobStatus.PENDING,
        metadata={"filename": file.filename, "size": len(contents)}
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    logger.info(f"Created ingestion job {job.id} for user {current_user.email}")
    
    # Queue background task
    background_tasks.add_task(
        process_upload,
        job_id=str(job.id),
        user_id=str(current_user.id),
        file_content=contents,
        filename=file.filename
    )
    
    return schemas.UploadResponse(
        job_id=job.id,
        status="queued",
        message=f"Upload queued for processing. Minimum {settings.MIN_PORTFOLIO_IMAGES} images required."
    )

@router.get("/jobs/{job_id}", response_model=schemas.Job)
async def get_job_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get the status of an upload/processing job"""
    
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job
