"""DOCX text extraction using python-docx."""

from docx import Document


def extract_text(file_path: str) -> str:
    """Extract all text from a DOCX file.

    Returns paragraph text joined by newlines.
    Raises ValueError if the DOCX is corrupted or unreadable.
    """
    try:
        doc = Document(file_path)
    except Exception as exc:
        raise ValueError(f"Corrupted or unreadable DOCX: {exc}")

    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs).strip()