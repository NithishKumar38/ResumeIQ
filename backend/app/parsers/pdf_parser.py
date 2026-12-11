"""PDF text extraction using PyMuPDF (fitz)."""


def extract_text(file_path: str) -> str:
    """Extract all text from a PDF file.

    Returns the concatenated text of all pages.
    Raises ValueError if PyMuPDF is not installed or the PDF is corrupted.
    """
    try:
        import pymupdf as fitz
    except ImportError:
        fitz = None

    if fitz is None:
        raise ValueError(
            "PyMuPDF (fitz) is not installed. Install it with: pip install pymupdf"
        )

    try:
        doc = fitz.open(file_path)
    except Exception as exc:
        raise ValueError(f"Corrupted or unreadable PDF: {exc}")

    text_parts = []
    for page in doc:
        text_parts.append(page.get_text())

    doc.close()
    return "\n".join(text_parts).strip()