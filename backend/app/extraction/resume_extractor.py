"""Resume information extraction using Pydantic validation.

Extracts structured data from raw resume text without fabricating
information that is absent from the source document.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class Education(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    graduation_year: Optional[str] = None
    field_of_study: Optional[str] = None


class Experience(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class Project(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    technologies: List[str] = Field(default_factory=list)
    url: Optional[str] = None


class Certification(BaseModel):
    name: Optional[str] = None
    issuer: Optional[str] = None
    date: Optional[str] = None


class ResumeStructured(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    technical_skills: List[str] = Field(default_factory=list)
    programming_languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    internships: List[Experience] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)


def extract_structured(raw_text: str) -> ResumeStructured:
    """Parse raw resume text into a structured ResumeStructured model.

    This is a rule-based extraction placeholder. In production, this
    would be enhanced with NLP/LLM-based extraction for higher accuracy.
    Only information present in the text is populated; absent fields
    remain empty/default.
    """
    # Rule-based extraction: simple heuristics
    lines = [line.strip() for line in raw_text.split("\n") if line.strip()]

    structured = ResumeStructured()

    # Extract email
    import re
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", raw_text)
    if email_match:
        structured.email = email_match.group(0)

    # Extract phone
    phone_match = re.search(r"\+?[\d\s\-\(\)]{7,}", raw_text)
    if phone_match:
        structured.phone = phone_match.group(0).strip()

    # Name: first non-empty line that isn't an email/phone
    for line in lines:
        if line and not line.startswith(("http", "@")) and len(line) < 80:
            structured.name = line
            break

    # Collect capitalized skill-like tokens as a basic heuristic
    skill_keywords = [
        "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "go", "rust",
        "react", "angular", "vue", "django", "flask", "fastapi", "spring", "express",
        "sql", "postgresql", "mysql", "mongodb", "redis", "aws", "azure", "gcp",
        "docker", "kubernetes", "git", "jenkins", "linux", "html", "css",
    ]
    text_lower = raw_text.lower()
    found_skills = [s for s in skill_keywords if s in text_lower]
    structured.technical_skills = list(dict.fromkeys(found_skills))

    return structured