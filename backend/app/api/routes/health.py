"""Health check endpoint."""

from fastapi import APIRouter
from app.config import settings

router = APIRouter()


@router.get("")
async def health():
    return {
        "status": "healthy",
        "service": "resumeiq-backend",
        "version": "1.0.0",
        "gemini_model": settings.GEMINI_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
    }