"""Load parsed documents into LangChain Document objects with metadata."""

from typing import List, Dict
from langchain_core.documents import Document


def load_resume_document(text: str, document_id: str, metadata: Dict | None = None) -> List[Document]:
    """Wrap resume text into a LangChain Document with document metadata."""
    base_meta = {
        "document_id": document_id,
        "document_type": "resume",
        **(metadata or {}),
    }
    return [Document(page_content=text, metadata=base_meta)]


def load_job_description_document(text: str, document_id: str, metadata: Dict | None = None) -> List[Document]:
    """Wrap job description text into a LangChain Document with document metadata."""
    base_meta = {
        "document_id": document_id,
        "document_type": "job_description",
        **(metadata or {}),
    }
    return [Document(page_content=text, metadata=base_meta)]