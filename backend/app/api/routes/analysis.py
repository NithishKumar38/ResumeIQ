"""Analysis creation, status, and retrieval endpoints."""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.connection import get_db_session
from app.database.models import ResumeAnalysis

router = APIRouter()


def get_vector_store():
    """Get vector store, returns None if Supabase is not configured."""
    try:
        from supabase import create_client
        from app.config import settings
        from app.rag.vector_store import VectorStore

        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)
        return VectorStore(client)
    except Exception:
        return None


def _latest_analysis(db: Session, user_id: UUID, resume_id: UUID, job_id: UUID):
    """Return the newest analysis row for this user/resume/job triple."""
    return (
        db.query(ResumeAnalysis)
        .filter(
            ResumeAnalysis.resume_id == resume_id,
            ResumeAnalysis.job_id == job_id,
            ResumeAnalysis.user_id == user_id,
        )
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
    )


def run_analysis_background(
    user_id: UUID,
    resume_id: UUID,
    job_id: UUID,
):
    """Run analysis in the background (called by FastAPI BackgroundTasks)."""
    from app.database.connection import SessionLocal

    db = SessionLocal()
    try:
        # Record that the background task actually started before doing any
        # heavy imports or model loading, so stalls are visible to polling.
        queued = _latest_analysis(db, user_id, resume_id, job_id)
        if queued:
            data = dict(queued.analysis_data or {})
            data["status"] = "processing"
            data["stage"] = "queued"
            queued.analysis_data = data
            db.add(queued)
            db.commit()

        from app.services.analysis_service import AnalysisService

        vector_store = get_vector_store()
        service = AnalysisService(db=db, vector_store=vector_store)
        service.run_analysis(
            user_id=user_id,
            resume_id=resume_id,
            job_id=job_id,
        )
    except Exception as exc:
        import logging

        logger = logging.getLogger("resumeiq")
        logger.error("Background analysis failed: %s", exc, exc_info=True)
        # Mark analysis as failed
        try:
            db.rollback()
            failed_analysis = _latest_analysis(db, user_id, resume_id, job_id)
            if failed_analysis:
                failed_analysis.analysis_data = {
                    "status": "failed",
                    "error": str(exc),
                }
                db.add(failed_analysis)
                db.commit()
        except Exception:
            logger.exception("Failed to persist analysis failure state")
    finally:
        db.close()


@router.post("/create")
async def create_analysis(
    background_tasks: BackgroundTasks,
    resume_id: str,
    job_id: str,
    user_id: str,
    db: Session = Depends(get_db_session),
):
    """Start resume-job analysis as a background job.

    Returns immediately with a processing status. The frontend should
    poll /api/analysis/{analysis_id}/status until the job completes.
    """
    # Validate resume and job exist
    from app.database.models import Resume, JobDescription
    resume = db.query(Resume).filter(Resume.id == UUID(resume_id)).first()
    job = db.query(JobDescription).filter(JobDescription.id == UUID(job_id)).first()

    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")

    # Create analysis record with processing status
    analysis = ResumeAnalysis(
        user_id=UUID(user_id),
        resume_id=UUID(resume_id),
        job_id=UUID(job_id),
        total_score=0.0,
        category_scores={},
        matched_skills=[],
        missing_skills=[],
        related_skills=[],
        suggestions=[],
        analysis_data={"status": "processing"},
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    # Schedule background analysis
    background_tasks.add_task(
        run_analysis_background,
        user_id=UUID(user_id),
        resume_id=UUID(resume_id),
        job_id=UUID(job_id),
    )

    return {
        "analysis_id": str(analysis.id),
        "status": "processing",
        "message": "Analysis started. Poll /api/analysis/{analysis_id}/status for results.",
    }


@router.get("/{analysis_id}/status")
async def get_analysis_status(
    analysis_id: UUID,
    db: Session = Depends(get_db_session),
):
    """Check the status of a background analysis job."""
    analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    # Check if analysis data indicates completion
    analysis_data = analysis.analysis_data or {}
    status = analysis_data.get("status", "processing")

    if status == "completed":
        return {
            "analysis_id": str(analysis.id),
            "status": "completed",
            "total_score": analysis.total_score,
            "category_scores": analysis.category_scores,
            "matched_skills": analysis.matched_skills,
            "missing_skills": analysis.missing_skills,
            "related_skills": analysis.related_skills,
            "suggestions": analysis.suggestions,
            "analysis_data": analysis.analysis_data,
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        }
    elif status == "failed":
        return {
            "analysis_id": str(analysis.id),
            "status": "failed",
            "error": analysis_data.get("error", "Analysis failed"),
        }
    else:
        return {
            "analysis_id": str(analysis.id),
            "status": "processing",
            "stage": analysis_data.get("stage"),
            "message": "Analysis is still running.",
        }


@router.get("/{analysis_id}")
async def get_analysis(analysis_id: UUID, db: Session = Depends(get_db_session)):
    """Retrieve analysis results (only available after completion)."""
    analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    analysis_data = analysis.analysis_data or {}
    if analysis_data.get("status") != "completed":
        raise HTTPException(
            status_code=400,
            detail="Analysis not yet completed. Check /api/analysis/{analysis_id}/status",
        )

    return {
        "analysis_id": str(analysis.id),
        "total_score": analysis.total_score,
        "category_scores": analysis.category_scores,
        "matched_skills": analysis.matched_skills,
        "missing_skills": analysis.missing_skills,
        "related_skills": analysis.related_skills,
        "suggestions": analysis.suggestions,
        "analysis_data": analysis.analysis_data,
        "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
    }


@router.delete("/{analysis_id}")
async def delete_analysis(analysis_id: UUID, db: Session = Depends(get_db_session)):
    """Delete an analysis."""
    analysis = db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    db.delete(analysis)
    db.commit()
    return {"message": "Analysis deleted"}