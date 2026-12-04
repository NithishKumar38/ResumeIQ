"""Job description business logic: upload, text submission, extraction."""

from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session

from app.storage.file_manager import validate_file, save_temp_file, cleanup_temp_file
from app.parsers.parser_factory import get_parser
from app.parsers.document_cleaner import clean_text, sanitize_for_llm
from app.extraction.job_extractor import extract_structured as extract_jd_structured
from app.database.models import JobDescription


class JobService:
    def process_upload(
        self,
        db: Session,
        file_bytes: bytes,
        file_name: str,
        mime_type: str,
        user_id: UUID,
    ) -> JobDescription:
        """Validate, parse, extract, and store a job description from a file."""
        is_valid, error = validate_file(file_name, mime_type, len(file_bytes))
        if not is_valid:
            raise ValueError(error)

        temp_path = save_temp_file(file_bytes, file_name)

        try:
            parser = get_parser(file_name)
            raw_text = parser(temp_path)
            cleaned_text = clean_text(raw_text)
            sanitized_text = sanitize_for_llm(cleaned_text)
            structured = extract_jd_structured(sanitized_text)

            jd = JobDescription(
                user_id=user_id,
                job_title=structured.job_title or "Untitled Position",
                description=sanitized_text,
                structured_data=structured.model_dump(),
            )
            db.add(jd)
            db.commit()
            db.refresh(jd)
            return jd
        finally:
            cleanup_temp_file(temp_path)

    def process_text(
        self,
        db: Session,
        job_title: str,
        description_text: str,
        user_id: UUID,
        company_name: Optional[str] = None,
    ) -> JobDescription:
        """Store a pasted job description."""
        cleaned = clean_text(description_text)
        sanitized = sanitize_for_llm(cleaned)

        from app.extraction.job_extractor import extract_structured as extract_jd
        structured = extract_jd(sanitized)

        jd = JobDescription(
            user_id=user_id,
            job_title=job_title,
            company_name=company_name,
            description=sanitized,
            structured_data=structured.model_dump(),
        )
        db.add(jd)
        db.commit()
        db.refresh(jd)
        return jd