"""Secure temporary file handling, validation, and cleanup."""

import os
import uuid
import tempfile
from pathlib import Path
from typing import Tuple

# Allowed file extensions and MIME types
ALLOWED_EXTENSIONS = {".pdf", ".docx"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def validate_file(file_name: str, mime_type: str, file_size: int) -> Tuple[bool, str | None]:
    """Validate file extension, MIME type, and size.

    Returns (is_valid, error_message).
    """
    ext = Path(file_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Unsupported file extension '{ext}'. Allowed: .pdf, .docx"

    if mime_type not in ALLOWED_MIME_TYPES:
        return False, f"Unsupported MIME type '{mime_type}'."

    if file_size > MAX_FILE_SIZE_BYTES:
        return False, f"File size exceeds {MAX_FILE_SIZE_MB} MB limit."

    return True, None


def save_temp_file(file_bytes: bytes, file_name: str) -> str:
    """Save uploaded bytes to a secure temporary file and return its path."""
    ext = Path(file_name).suffix.lower()
    temp_name = f"{uuid.uuid4()}{ext}"
    temp_path = Path(tempfile.gettempdir()) / temp_name
    temp_path.write_bytes(file_bytes)
    return str(temp_path)


def cleanup_temp_file(file_path: str) -> None:
    """Delete a temporary file if it exists."""
    try:
        os.remove(file_path)
    except FileNotFoundError:
        pass