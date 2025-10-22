"""Auth API - Placeholder for authentication endpoints"""
from fastapi import APIRouter

router = APIRouter()

@router.post("/signup")
async def signup():
    return {"message": "Auth not yet implemented - using demo user"}

@router.post("/login")
async def login():
    return {"message": "Auth not yet implemented - using demo user"}
