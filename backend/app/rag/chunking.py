"""Section-aware semantic chunking for resumes and job descriptions.

Splits documents into meaningful chunks based on section headers,
preserving section metadata for filtered retrieval.
"""

import re
from typing import List, Dict
from langchain_core.documents import Document


# Common section headers for resumes and job descriptions
RESUME_SECTION_PATTERNS = [
    r"(?i)(technical skills|skills|technologies|programming languages|frameworks|tools)",
    r"(?i)(experience|work experience|employment|professional experience)",
    r"(?i)(projects|key projects|project experience)",
    r"(?i)(education|academic background|qualifications)",
    r"(?i)(certifications|certificates|licenses)",
    r"(?i)(summary|professional summary|objective|profile)",
    r"(?i)(internships|internship experience)",
    r"(?i)(achievements|awards|honors)",
]

JD_SECTION_PATTERNS = [
    r"(?i)(required qualifications|required skills|must have|essential)",
    r"(?i)(preferred qualifications|preferred skills|nice to have|bonus)",
    r"(?i)(responsibilities|duties|role overview|what you.ll do)",
    r"(?i)(technical requirements|tools|technologies)",
    r"(?i)(education|degree|qualifications)",
    r"(?i)(experience|years of experience|background)",
]


def _detect_sections(text: str, patterns: List[str]) -> List[Dict]:
    """Detect section boundaries in text using regex patterns.

    Returns a list of {section_name, start_index, end_index}.
    """
    sections = []
    matches = []

    for pattern in patterns:
        for match in re.finditer(pattern, text):
            matches.append({
                "section_name": match.group(1).strip().title(),
                "start": match.start(),
                "end": match.end(),
            })

    matches.sort(key=lambda m: m["start"])

    for i, match in enumerate(matches):
        start = match["end"]
        end = matches[i + 1]["start"] if i + 1 < len(matches) else len(text)
        sections.append({
            "section_name": match["section_name"],
            "start": start,
            "end": end,
        })

    # If no sections detected, treat the whole document as one section
    if not sections:
        sections.append({
            "section_name": "General",
            "start": 0,
            "end": len(text),
        })

    return sections


def chunk_document(
    text: str,
    document_id: str,
    document_type: str,
    metadata: Dict | None = None,
) -> List[Document]:
    """Split a document into section-aware chunks.

    Each chunk preserves its section name and document metadata.
    """
    if document_type == "resume":
        patterns = RESUME_SECTION_PATTERNS
    else:
        patterns = JD_SECTION_PATTERNS

    sections = _detect_sections(text, patterns)
    documents = []

    for section in sections:
        chunk_text = text[section["start"]:section["end"]].strip()
        if not chunk_text:
            continue

        chunk_metadata = {
            "document_id": document_id,
            "document_type": document_type,
            "section_name": section["section_name"],
            **(metadata or {}),
        }

        documents.append(
            Document(page_content=chunk_text, metadata=chunk_metadata)
        )

    return documents