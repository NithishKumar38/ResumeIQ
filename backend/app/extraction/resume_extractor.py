"""Resume information extraction using Pydantic validation.

Extracts structured data from raw resume text without fabricating
information that is absent from the source document.
"""

from pydantic import BaseModel, Field
from typing import List, Optional
import re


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
    "achievements": {
        "achievements", "technical achievements", "key achievements",
        "awards", "awards and honors", "honors",
    },
    "skills": {"skills", "technical skills", "core skills", "technologies", "tech stack"},
}

_MONTH_YEAR = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*\d{4}"

DATE_RANGE_RE = (
    rf"({_MONTH_YEAR}|\d{{4}})"
    r"\s*(?:-|–|—|to)\s*"
    rf"({_MONTH_YEAR}|\d{{4}}|present|current)"
)

# A line that is nothing but a date (or date range), e.g. "Jun 2026" or
# "Sep 2026 – Nov 2026". Many PDF layouts put the date on its own line,
# directly under the role/project title.
DATE_ONLY_RE = re.compile(
    rf"^(?:{_MONTH_YEAR}|\d{{4}})"
    rf"(?:\s*(?:-|–|—|to)\s*(?:{_MONTH_YEAR}|\d{{4}}|present|current))?$",
    re.IGNORECASE,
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
    """Parse education entries from lines containing degrees or institutions.

    Handles both one-line entries ("B.Tech in CS, XYZ University, 2019") and
    layouts that spread an entry over several lines (institution, then dates,
    then the degree).
    """

    def _contains_keyword(text: str, keywords) -> bool:
        lower = text.lower()
        return any(
            re.search(rf"(?<![a-z]){re.escape(k)}(?![a-z])", lower) for k in keywords
        )

    def is_degree(text: str) -> bool:
        # Whole-word matching so "Coimbatore" does not match "mba".
        return _contains_keyword(text, DEGREE_KEYWORDS)

    def is_institution(text: str) -> bool:
        return _contains_keyword(text, INSTITUTION_KEYWORDS)

    def split_parts(text: str) -> list[str]:
        return [p.strip() for p in re.split(r"\s*[|,–—]\s*|\s+at\s+", text) if p.strip()]

    def find_year(text: str) -> str | None:
        match = re.search(
            r"((?:19|20)\d{2})(?:\s*(?:-|–|—|to)\s*((?:19|20)\d{2}|present|current))?",
            text,
            re.IGNORECASE,
        )
        if not match:
            return None
        return match.group(2) or match.group(1)

    def new_entry() -> dict:
        return {
            "degree": None,
            "institution": None,
            "graduation_year": None,
            "field_of_study": None,
        }

    entries: list[Education] = []
    current = None

    def flush() -> None:
        nonlocal current
        if current and (current["degree"] or current["institution"]):
            entries.append(Education(**current))
        current = None

    for line in _clean_entry_lines(lines):
        has_degree = is_degree(line)
        has_institution = is_institution(line)
        year = find_year(line)
        if not (has_degree or has_institution or year):
            continue

        # A single line that names both the degree and the school is complete.
        if has_degree and has_institution:
            flush()
            parts = split_parts(line)
            degree = next((p for p in parts if is_degree(p)), line)
            field_match = re.search(r"(?i)\bin\s+([A-Za-z &]+)", degree)
            entries.append(
                Education(
                    degree=degree,
                    institution=next((p for p in parts if is_institution(p)), None),
                    graduation_year=year,
                    field_of_study=field_match.group(1).strip() if field_match else None,
                )
            )
            if len(entries) >= 5:
                break
            continue

        # A repeated degree or school marks the start of the next entry.
        if current is None:
            current = new_entry()
        elif (has_degree and current["degree"]) or (
            has_institution and current["institution"]
        ):
            flush()
            current = new_entry()

        if has_degree and not current["degree"]:
            current["degree"] = line
            field_match = re.search(r"(?i)\bin\s+([A-Za-z &]+)", line)
            if field_match:
                current["field_of_study"] = field_match.group(1).strip()
        if has_institution and not current["institution"]:
            parts = split_parts(line)
            current["institution"] = next(
                (p for p in parts if is_institution(p)), line
            )
        if year and not current["graduation_year"]:
            current["graduation_year"] = year

    flush()
    return entries[:5]


def _parse_experience(lines: list[str]) -> list[Experience]:
    """Parse experience entries, using date ranges as entry boundaries."""
    entries: list[Experience] = []
    current: Experience | None = None

    def split_header(text: str) -> list[str]:
        parts = [
            p.strip()
            for p in re.split(r"\s*[|–—]\s*|\s+at\s+|,\s*", text)
            if p.strip()
        ]
        return [
            p
            for p in parts
            if not re.search(r"\b(?:19|20)\d{2}\b", p)
            and not re.fullmatch(r"(?i)present|current", p)
        ]

    def detach_title(entry: Experience, title_line: str) -> None:
        """Undo an earlier append of the next entry's title as a description."""
        if not title_line or not entry.description:
            return
        description = entry.description
        if description == title_line:
            entry.description = None
        elif description.endswith(" " + title_line):
            entry.description = description[: -len(title_line) - 1].strip() or None

    cleaned = _clean_entry_lines(lines)
    for index, line in enumerate(cleaned):
        date_match = re.search(DATE_RANGE_RE, line, re.IGNORECASE)
        if not date_match or len(line) > 140:
            if current is not None:
                current.description = f"{current.description} {line}".strip()
            continue

        remainder = (
            line[: date_match.start()] + " " + line[date_match.end() :]
        ).strip(" |,;–—-")
        title_line = None
        if not remainder and index > 0:
            previous = cleaned[index - 1]
            if (
                not re.search(DATE_RANGE_RE, previous, re.IGNORECASE)
                and len(previous) <= 120
                and not previous.endswith((".", ",", ";"))
            ):
                title_line = previous

        if current is not None:
            detach_title(current, title_line or "")
            entries.append(current)

        header = title_line or remainder
        parts = split_header(header) if header else []
        title = parts[0] if parts else (header or line)
        company = next(
            (p for p in parts[1:] if p.lower() != title.lower()), None
        )
        current = Experience(
            title=title[:160],
            company=company[:160] if company else None,
            start_date=date_match.group(1).strip(),
            end_date=date_match.group(2).strip(),
            description="",
        )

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
    """Parse project blocks, tolerating dates and wrapped bullets."""
    from app.extraction.skill_extractor import SKILL_VOCABULARY, extract_skills_from_text

    def is_bullet(text: str) -> bool:
        return text.strip().startswith(("•", "●", "▪", "-", "*"))

    def is_title(text: str, next_line: str) -> bool:
        text = text.strip()
        if not text or is_bullet(text) or len(text) > 120:
            return False
        if DATE_ONLY_RE.match(text) or text.endswith((".", ",", ";", ":")):
            return False
        next_line = next_line.strip()
        if not next_line:
            return False
        # A title is followed by its date line or directly by bullets.
        return bool(DATE_ONLY_RE.match(next_line)) or is_bullet(next_line)

    stripped = [line.strip() for line in lines]
    blocks: list[list[str]] = []
    index = 0
    while index < len(stripped):
        next_line = stripped[index + 1] if index + 1 < len(stripped) else ""
        if not is_title(stripped[index], next_line):
            index += 1
            continue

        block = [stripped[index]]
        index += 1
        while index < len(stripped):
            following = stripped[index + 1] if index + 1 < len(stripped) else ""
            if is_title(stripped[index], following):
                break
            block.append(stripped[index])
            index += 1
        blocks.append(block)

    # No recognizable titles: fall back to blank-line separated blocks.
    if not blocks:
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

        # Still one block: fall back to one block per bulleted entry.
        if len(blocks) == 1 and len(blocks[0]) > 6:
            bullets = [
                line
                for line in blocks[0]
                if line.strip().startswith(("•", "●", "▪", "-"))
            ]
            if len(bullets) > 1:
                blocks = [[line] for line in blocks[0] if line not in bullets] + [
                    [b] for b in bullets
                ]

    projects: list[Project] = []
    for block in blocks:
        cleaned = _clean_entry_lines(block)
        if not cleaned:
            continue
        body = [line for line in cleaned[1:] if not DATE_ONLY_RE.match(line)]
        description = " ".join(body) or None
        technologies = extract_skills_from_text(" ".join(cleaned), SKILL_VOCABULARY)
        projects.append(
            Project(
                name=cleaned[0][:120],
                description=description,
                technologies=technologies,
            )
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