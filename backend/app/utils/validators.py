"""Input validators for API requests."""

from pydantic import BaseModel, Field, field_validator


class FileUploadValidator(BaseModel):
    file_name: str
    mime_type: str
    file_size: int

    @field_validator("file_size")
    @classmethod
    def size_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("File size must be positive")
        return v


class AnalysisRequest(BaseModel):
    resume_id: str
    job_id: str