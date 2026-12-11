"""Health check endpoint."""

import os

from fastapi import APIRouter
from app.config import settings

router = APIRouter()


@router.get("")
async def health():
    # Render exposes the deployed commit; useful for confirming a roll-out
    # without opening the dashboard. Not sensitive.
    commit = os.environ.get("RENDER_GIT_COMMIT", "")[:7] or None
    return {
        "status": "healthy",
        "service": "resumeiq-backend",
        "version": "1.0.0",
        "commit": commit,
        "gemini_model": settings.GEMINI_MODEL,
        "gemini_fallback_model": settings.GEMINI_FALLBACK_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
    }
