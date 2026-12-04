"""Report generation endpoints."""

from fastapi import APIRouter, HTTPException, Depends, Response
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.connection import get_db_session
from app.services.report_service import ReportService

router = APIRouter()


@router.get("/{analysis_id}/pdf")
async def download_report(
    analysis_id: UUID,
    db: Session = Depends(get_db_session),
):
    """Generate and download a PDF analysis report."""
    service = ReportService()
    analysis = service.get_analysis_for_report(db=db, analysis_id=analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    pdf_bytes = service.generate_pdf_data(analysis)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=resumeiq-analysis-{analysis_id}.pdf"},
    )