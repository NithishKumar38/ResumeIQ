"""Decompose a job description into individual requirements for retrieval."""

from typing import List, Dict
from app.extraction.job_extractor import JobDescriptionStructured


def extract_requirements(jd_structured: JobDescriptionStructured) -> List[Dict]:
    """Break down a structured job description into individual requirements.

    Each requirement has: text, type (required/preferred), category.
    """
    requirements = []

    for skill in jd_structured.required_skills:
        requirements.append({
            "text": skill,
            "type": "required",
            "category": "skill",
        })

    for skill in jd_structured.preferred_skills:
        requirements.append({
            "text": skill,
            "type": "preferred",
            "category": "skill",
        })

    for resp in jd_structured.responsibilities:
        requirements.append({
            "text": resp,
            "type": "required",
            "category": "responsibility",
        })

    for edu in jd_structured.educational_qualifications:
        requirements.append({
            "text": edu,
            "type": "required",
            "category": "education",
        })

    if jd_structured.required_experience:
        requirements.append({
            "text": jd_structured.required_experience,
            "type": "required",
            "category": "experience",
        })

    return requirements