"""Report service: generate PDF analysis reports."""

from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session

from app.database.models import ResumeAnalysis


class ReportService:
    def get_analysis_for_report(
        self,
        db: Session,
        analysis_id: UUID,
    ) -> Optional[ResumeAnalysis]:
        return db.query(ResumeAnalysis).filter(ResumeAnalysis.id == analysis_id).first()

    def generate_pdf_data(self, analysis: ResumeAnalysis) -> bytes:
        """Generate PDF report bytes.

        Placeholder: in production, use reportlab or weasyprint to render
        a professional PDF from the analysis data.
        """
        # Minimal PDF placeholder
        content = f"""
        ResumeIQ Analysis Report
        ========================
        Analysis ID: {analysis.id}
        Total Score: {analysis.total_score} / 100
        Category Scores: {analysis.category_scores}
        Matched Skills: {analysis.matched_skills}
        Missing Skills: {analysis.missing_skills}
        Related Skills: {analysis.related_skills}
        Suggestions: {analysis.suggestions}
        """
        return content.encode("utf-8")