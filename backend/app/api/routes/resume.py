"""Resume upload and retrieval endpoints."""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.connection import get_db_session
from app.services.resume_service import ResumeService

router = APIRouter()


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    db: Session = Depends(get_db_session),
):
    """Upload and process a resume PDF or DOCX."""
    file_bytes = await file.read()
    service = ResumeService()
    try:
        resume = service.process_upload(
            db=db,
            file_bytes=file_bytes,
            file_name=file.filename,
            mime_type=file.content_type or "application/octet-stream",
            user_id=UUID(user_id),
        )
        return {
            "resume_id": str(resume.id),
            "file_name": resume.file_name,
            "extracted_text_preview": (resume.extracted_text or "")[:500],
            "structured_data": resume.structured_data,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{resume_id}")
async def get_resume(resume_id: UUID, db: Session = Depends(get_db_session)):
    from app.database.models import Resume
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {
        "resume_id": str(resume.id),
        "file_name": resume.file_name,
        "extracted_text": resume.extracted_text,
        "structured_data": resume.structured_data,
        "uploaded_at": resume.uploaded_at.isoformat() if resume.uploaded_at else None,
    }


@router.delete("/{resume_id}")
async def delete_resume(resume_id: UUID, db: Session = Depends(get_db_session)):
    from app.database.models import Resume, DocumentChunk
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    # Delete associated chunks first
    db.query(DocumentChunk).filter(DocumentChunk.document_id == resume_id).delete()
    db.delete(resume)
    db.commit()
    return {"message": "Resume and associated data deleted"}