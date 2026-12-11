"""Job description upload and text submission endpoints."""
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.connection import get_db_session
from app.services.job_service import JobService

router = APIRouter()


@router.post("/upload")
async def upload_job_description(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    db: Session = Depends(get_db_session),
):
    """Upload a job description PDF or DOCX."""
    file_bytes = await file.read()
    service = JobService()
    try:
        jd = service.process_upload(
            db=db,
            file_bytes=file_bytes,
            file_name=file.filename,
            mime_type=file.content_type or "application/octet-stream",
            user_id=UUID(user_id),
        )
        return {
            "job_id": str(jd.id),
            "job_title": jd.job_title,
            "company_name": jd.company_name,
            "structured_data": jd.structured_data,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/text")
async def submit_job_description_text(
    job_title: str = Form(...),
    description: str = Form(...),
    user_id: str = Form(...),
    company_name: Optional[str] = Form(None),
    db: Session = Depends(get_db_session),
):
    """Submit a pasted job description."""
    from typing import Optional
    service = JobService()
    jd = service.process_text(
        db=db,
        job_title=job_title,
        description_text=description,
        user_id=UUID(user_id),
        company_name=company_name,
    )
    return {
        "job_id": str(jd.id),
        "job_title": jd.job_title,
        "company_name": jd.company_name,
        "structured_data": jd.structured_data,
    }


@router.get("/{job_id}")
async def get_job_description(job_id: UUID, db: Session = Depends(get_db_session)):
    from app.database.models import JobDescription
    jd = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")
    return {
        "job_id": str(jd.id),
        "job_title": jd.job_title,
        "company_name": jd.company_name,
        "description": jd.description,
        "structured_data": jd.structured_data,
        "created_at": jd.created_at.isoformat() if jd.created_at else None,
    }