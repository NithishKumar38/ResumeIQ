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

    # Collect known skills found anywhere in the document.
    from app.extraction.skill_extractor import (
        SKILL_VOCABULARY,
        TOOLS_VOCABULARY,
        extract_skills_from_text,
    )

    structured.technical_skills = extract_skills_from_text(raw_text, SKILL_VOCABULARY)
    structured.tools = extract_skills_from_text(raw_text, TOOLS_VOCABULARY)

    # Section-based extraction for education, experience, projects, etc.
    sections = _split_sections(raw_text)
    structured.education = _parse_education(sections.get("education", []))
    structured.experience = _parse_experience(sections.get("experience", []))
    structured.projects = _parse_projects(sections.get("projects", []))
    structured.certifications = _parse_certifications(sections.get("certifications", []))
    structured.achievements = [
        line.strip("•- ").strip()
        for line in sections.get("achievements", [])
        if line.strip()
    ][:20]

    return structured


# Common resume section headings mapped to canonical names.
SECTION_ALIASES = {
    "education": {"education", "academic background", "academics", "qualifications"},
    "experience": {
        "experience", "work experience", "professional experience",
        "employment history", "work history", "employment",
    },
    "projects": {"projects", "personal projects", "academic projects", "selected projects"},
    "certifications": {"certifications", "certificates", "licenses", "certifications & licenses"},
    "achievements": {"achievements", "awards", "honors", "accomplishments"},
    "skills": {"skills", "technical skills", "core skills", "technologies", "tech stack"},
}

DATE_RANGE_RE = (
    r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}|\d{4})"
    r"\s*(?:-|–|—|to)\s*"
    r"((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}|\d{4}|present|current)"
)

DEGREE_KEYWORDS = (
    "bachelor", "master", "b.tech", "m.tech", "b.e.", "m.e.", "b.sc", "m.sc",
    "b.s.", "m.s.", "phd", "doctorate", "mba", "bca", "mca", "diploma",
    "high school", "associate degree",
)

INSTITUTION_KEYWORDS = ("university", "college", "institute", "school", "academy")


def _normalize_heading(line: str) -> str:
    """Normalize a line so it can be compared against section aliases."""
    import re

    text = line.strip().strip(":").strip().lower()
    text = re.sub(r"[^a-z& ]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _split_sections(raw_text: str) -> dict:
    """Group lines by recognized section headings."""
    sections: dict[str, list[str]] = {}
    current: str | None = None

    for raw_line in raw_text.split("\n"):
        heading = _normalize_heading(raw_line)
        matched = next(
            (name for name, aliases in SECTION_ALIASES.items() if heading in aliases),
            None,
        )
        # Headings are short standalone lines; avoid treating prose as a heading.
        if matched and len(raw_line.strip()) <= 40:
            current = matched
            sections.setdefault(current, [])
            continue
        if current:
            sections[current].append(raw_line.rstrip())

    return sections


def _clean_entry_lines(lines: list[str]) -> list[str]:
    return [line.strip("•●▪-* \t").strip() for line in lines if line.strip()]


def _parse_education(lines: list[str]) -> list[Education]:
    """Parse education entries from lines containing degrees or institutions."""
    import re

    entries: list[Education] = []
    for line in _clean_entry_lines(lines):
        lower = line.lower()
        if not (any(k in lower for k in DEGREE_KEYWORDS) or any(k in lower for k in INSTITUTION_KEYWORDS)):
            continue

        parts = [p.strip() for p in re.split(r"\s*[|,–—]\s*|\s+at\s+", line) if p.strip()]
        degree = next(
            (p for p in parts if any(k in p.lower() for k in DEGREE_KEYWORDS)),
            line,
        )
        institution = next(
            (p for p in parts if any(k in p.lower() for k in INSTITUTION_KEYWORDS)),
            None,
        )
        year_match = re.search(
            r"((?:19|20)\d{2})(?:\s*(?:-|–|—|to)\s*((?:19|20)\d{2}|present|current))?",
            line,
            re.IGNORECASE,
        )
        field_match = re.search(r"(?i)\bin\s+([A-Za-z &]+)", degree)

        entries.append(
            Education(
                degree=degree,
                institution=institution,
                graduation_year=year_match.group(2) or year_match.group(1) if year_match else None,
                field_of_study=field_match.group(1).strip() if field_match else None,
            )
        )
        if len(entries) >= 5:
            break

    return entries


def _parse_experience(lines: list[str]) -> list[Experience]:
    """Parse experience entries, using date ranges as entry boundaries."""
    import re

    entries: list[Experience] = []
    current: Experience | None = None

    for line in _clean_entry_lines(lines):
        date_match = re.search(DATE_RANGE_RE, line, re.IGNORECASE)
        is_header = bool(date_match) and len(line) <= 140

        if is_header:
            if current:
                entries.append(current)
            parts = [p.strip() for p in re.split(r"\s*[|–—]\s*|\s+at\s+|,\s*", line) if p.strip()]
            title = parts[0] if parts else line
            company = None
            for part in parts[1:]:
                if not re.search(r"\b(?:19|20)\d{2}\b", part) and not re.search(
                    r"(?i)present|current", part
                ):
                    company = part
                    break
            current = Experience(
                title=title,
                company=company,
                start_date=date_match.group(1).strip(),
                end_date=date_match.group(2).strip(),
                description="",
            )
        elif current is not None:
            current.description = f"{current.description} {line}".strip()

    if current:
        entries.append(current)

    # Fallback: no date-based headers, treat the first line as a role.
    if not entries:
        cleaned = _clean_entry_lines(lines)
        if cleaned:
            entries.append(
                Experience(
                    title=cleaned[0][:120],
                    description=" ".join(cleaned[1:]) or None,
                )
            )

    return entries[:10]


def _parse_projects(lines: list[str]) -> list[Project]:
    """Parse project blocks separated by blank lines or bullets."""
    from app.extraction.skill_extractor import SKILL_VOCABULARY, extract_skills_from_text

    blocks: list[list[str]] = []
    current: list[str] = []
    for raw in lines:
        if not raw.strip():
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(raw)
    if current:
        blocks.append(current)

    # No blank lines: fall back to one block per bulleted entry.
    if len(blocks) == 1 and len(blocks[0]) > 6:
        bullets = [line for line in blocks[0] if line.strip().startswith(("•", "●", "▪", "-"))]
        if len(bullets) > 1:
            blocks = [[line] for line in blocks[0] if line not in bullets] + [[b] for b in bullets]

    projects: list[Project] = []
    for block in blocks:
        cleaned = _clean_entry_lines(block)
        if not cleaned:
            continue
        name = cleaned[0][:120]
        description = " ".join(cleaned[1:]) or None
        technologies = extract_skills_from_text(" ".join(cleaned), SKILL_VOCABULARY)
        projects.append(
            Project(name=name, description=description, technologies=technologies)
        )
        if len(projects) >= 10:
            break

    return projects


def _parse_certifications(lines: list[str]) -> list[Certification]:
    """Parse certification entries (one per non-empty line)."""
    import re

    entries: list[Certification] = []
    for line in _clean_entry_lines(lines):
        year_match = re.search(r"\b((?:19|20)\d{2})\b", line)
        name = re.sub(r"\s*[|,–—]\s*(?:19|20)\d{2}\s*$", "", line).strip()
        entries.append(
            Certification(name=name or line, date=year_match.group(1) if year_match else None)
        )
        if len(entries) >= 10:
            break

    return entries