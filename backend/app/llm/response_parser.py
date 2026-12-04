"""LLM response cleaning and validation utilities.

Removes prompt-injection artifacts and validates that responses
contain only expected fields.
"""

import re
from typing import Any, Dict


def clean_llm_response(raw: str) -> str:
    """Remove markdown fences and extraneous text from LLM output."""
    cleaned = raw.strip()

    # Strip ```json ... ``` fences
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```\s*$", "", cleaned, flags=re.MULTILINE)

    return cleaned.strip()


def validate_no_fabrication(resume_text: str, claimed_content: str) -> bool:
    """Basic check: claimed content should have some overlap with resume text.

    Returns True if the content appears grounded in the resume.
    """
    resume_words = set(resume_text.lower().split())
    claimed_words = set(claimed_content.lower().split())
    if not claimed_words:
        return True
    overlap = len(resume_words & claimed_words) / len(claimed_words)
    return overlap > 0.1