"""Job description information extraction using Pydantic validation.

Extracts structured job requirements from raw job description text.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class JobDescriptionStructured(BaseModel):
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    educational_qualifications: List[str] = Field(default_factory=list)
    required_experience: Optional[str] = None
    responsibilities: List[str] = Field(default_factory=list)
    technical_tools: List[str] = Field(default_factory=list)
    additional_requirements: List[str] = Field(default_factory=list)


def extract_structured(raw_text: str) -> JobDescriptionStructured:
    """Parse raw job description text into a structured model.

    Rule-based extraction placeholder. Only information present in the
    text is populated; absent fields remain empty/default.
    """
    import re

    structured = JobDescriptionStructured()

    # Job title: first substantial line
    lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
    for line in lines:
        if len(line) < 100 and not line.startswith(("http", "@", "http")):
            structured.job_title = line
            break

    # Section-based extraction using common headers
    section_patterns = {
        "required_skills": r"(?i)(?:required|must have|essential)\s*(?:skills?|qualifications?)[:\s]*(.+?)(?=\n\n|\n[A-Z]|$)",
        "preferred_skills": r"(?i)(?:preferred|nice to have|bonus|plus)\s*(?:skills?|qualifications?)[:\s]*(.+?)(?=\n\n|\n[A-Z]|$)",
        "responsibilities": r"(?i)(?:responsibilities|duties|what you.ll do)[:\s]*(.+?)(?=\n\n|\n[A-Z]|$)",
    }

    for field, pattern in section_patterns.items():
        match = re.search(pattern, raw_text, re.DOTALL)
        if match:
            content = match.group(1).strip()
            items = [item.strip("•- ").strip() for item in re.split(r"\n|,|;", content) if item.strip()]
            setattr(structured, field, items[:20])

    # Experience requirement
    exp_match = re.search(
        r"(?i)(\d+)\s*(?:\+?\s*)?years?\s*(?:of\s*)?experience",
        raw_text,
    )
    if exp_match:
        structured.required_experience = f"{exp_match.group(1)} years"

    return structured