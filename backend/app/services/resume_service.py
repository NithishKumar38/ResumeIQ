"""Resume business logic: upload, parsing, extraction, storage."""

from typing import Optional
from uuid import UUID
from sqlalchemy.orm import Session

from app.storage.file_manager import validate_file, save_temp_file, cleanup_temp_file
from app.parsers.parser_factory import get_parser
from app.parsers.document_cleaner import clean_text, sanitize_for_llm
from app.extraction.resume_extractor import extract_structured
from app.database.models import Resume


class ResumeService:
    def process_upload(
        self,
        db: Session,
        file_bytes: bytes,
        file_name: str,
        mime_type: str,
        user_id: UUID,
    ) -> Resume:
        """Validate, parse, extract, and store a resume.

        Returns the created Resume ORM object.
        """
        # Validate file
        is_valid, error = validate_file(file_name, mime_type, len(file_bytes))
        if not is_valid:
            raise ValueError(error)

        # Save to temp file
        temp_path = save_temp_file(file_bytes, file_name)

        try:
            # Parse text
            parser = get_parser(file_name)
            raw_text = parser(temp_path)

            # Clean text
            cleaned_text = clean_text(raw_text)
            sanitized_text = sanitize_for_llm(cleaned_text)

            # Extract structured data
            structured = extract_structured(sanitized_text)

            # Store in database
            resume = Resume(
                user_id=user_id,
                file_name=file_name,
                file_path=temp_path,
                extracted_text=sanitized_text,
                structured_data=structured.model_dump(),
            )
            db.add(resume)
            db.commit()
            db.refresh(resume)
            return resume
        finally:
            # Cleanup temp file after processing
            cleanup_temp_file(temp_path)