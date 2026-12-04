"""Analysis history endpoint."""

from fastapi import APIRouter, HTTPException, Depends, Query
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.connection import get_db_session
from app.database.models import ResumeAnalysis

router = APIRouter()


@router.get("")
async def get_analysis_history(
    user_id: str,
    db: Session = Depends(get_db_session),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
):
    """Retrieve previous analyses for a user."""
    analyses = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == UUID(user_id))
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        {
            "analysis_id": str(a.id),
            "resume_id": str(a.resume_id),
            "job_id": str(a.job_id),
            "total_score": a.total_score,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in analyses
    ]