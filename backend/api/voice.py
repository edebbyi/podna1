"""Voice API - Voice command interface (Phase 2)"""
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from models.database import User
from api.upload import get_current_user

router = APIRouter()

@router.post("/intent")
async def parse_voice_intent(
    audio: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Parse voice command into intent (Phase 2 - Not yet implemented)"""
    return {
        "message": "Voice commands coming in Phase 2",
        "status": "not_implemented"
    }
