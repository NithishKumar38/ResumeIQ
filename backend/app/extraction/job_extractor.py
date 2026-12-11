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

    Rule-based extraction: section headers first, then a vocabulary scan so
    job descriptions that list technologies inline ("Requirements: Python,
    FastAPI, SQL") still produce structured requirements. Only information
    present in the text is populated; absent fields remain empty/default.
    """
    import re

    from app.extraction.skill_extractor import (
        SKILL_VOCABULARY,
        TOOLS_VOCABULARY,
        extract_skills_from_text,
    )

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

    # Vocabulary scan: capture technologies mentioned anywhere in the text.
    # Section parsing misses inline lists ("Requirements: Python, FastAPI").
    detected_skills = extract_skills_from_text(raw_text, SKILL_VOCABULARY)
    if detected_skills:
        structured.required_skills = list(
            dict.fromkeys([*structured.required_skills, *detected_skills])
        )

    detected_tools = extract_skills_from_text(raw_text, TOOLS_VOCABULARY)
    if detected_tools:
        structured.technical_tools = list(
            dict.fromkeys([*structured.technical_tools, *detected_tools])
        )

    return structured