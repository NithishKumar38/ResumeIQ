"""Factory to select the correct parser by file extension or MIME type."""

from app.parsers.pdf_parser import extract_text as extract_pdf
from app.parsers.docx_parser import extract_text as extract_docx


EXTENSION_PARSERS = {
    ".pdf": extract_pdf,
    ".docx": extract_docx,
}


def get_parser(file_name: str):
    """Return the parser function for the given file name extension.

    Raises ValueError if the extension is not supported.
    """
    from pathlib import Path
    ext = Path(file_name).suffix.lower()
    parser = EXTENSION_PARSERS.get(ext)
    if parser is None:
        raise ValueError(f"Unsupported file extension: {ext}")
    return parser