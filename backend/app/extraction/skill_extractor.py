"""Skill extraction and classification utilities.

Classifies skills into direct match, related skill, transferable skill,
or missing skill categories based on resume and job description content.
"""

from typing import List, Dict, Set


def normalize_skill(skill: str) -> str:
    """Normalize a skill string for comparison."""
    return skill.strip().lower()


def extract_skills_from_text(text: str, known_skills: List[str]) -> List[str]:
    """Extract known skills found in text using case-insensitive matching."""
    text_lower = text.lower()
    found = []
    for skill in known_skills:
        if skill.lower() in text_lower:
            found.append(skill)
    return list(dict.fromkeys(found))


def classify_skills(
    resume_skills: List[str],
    job_required_skills: List[str],
    job_preferred_skills: List[str],
    related_skill_map: Dict[str, List[str]] | None = None,
) -> Dict[str, List[str]]:
    """Classify resume skills against job requirements.

    Returns:
        matched: direct skill matches
        related: skills that are related but not exact matches
        missing_required: required skills not found in resume
        missing_preferred: preferred skills not found in resume
    """
    resume_set: Set[str] = {normalize_skill(s) for s in resume_skills}
    required_set: Set[str] = {normalize_skill(s) for s in job_required_skills}
    preferred_set: Set[str] = {normalize_skill(s) for s in job_preferred_skills}

    matched: List[str] = []
    related: List[str] = []
    missing_required: List[str] = []
    missing_preferred: List[str] = []

    related_map = related_skill_map or {}

    for skill in job_required_skills:
        norm = normalize_skill(skill)
        if norm in resume_set:
            matched.append(skill)
        else:
            # Check related skills
            found_related = False
            for rel in related_map.get(skill, []):
                if normalize_skill(rel) in resume_set:
                    related.append(skill)
                    found_related = True
                    break
            if not found_related:
                missing_required.append(skill)

    for skill in job_preferred_skills:
        norm = normalize_skill(skill)
        if norm in resume_set:
            if skill not in matched:
                matched.append(skill)
        else:
            found_related = False
            for rel in related_map.get(skill, []):
                if normalize_skill(rel) in resume_set:
                    if skill not in related:
                        related.append(skill)
                    found_related = True
                    break
            if not found_related:
                missing_preferred.append(skill)

    return {
        "matched": matched,
        "related": related,
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
    }