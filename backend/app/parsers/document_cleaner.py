"""Text cleaning and sanitization for extracted document text."""

import re


def clean_text(text: str) -> str:
    """Clean extracted text: normalize whitespace, remove control chars.

    Does not alter or fabricate content.
    """
    if not text:
        return ""

    # Replace null bytes and control characters (except newline/tab)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Collapse multiple blank lines into one
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Strip leading/trailing whitespace per line
    lines = [line.strip() for line in text.split("\n")]
    text = "\n".join(lines)

    return text.strip()


def sanitize_for_llm(text: str) -> str:
    """Sanitize text before sending to LLM to reduce prompt injection risk.

    Removes common instruction-like patterns that could manipulate the model.
    """
    # Strip obvious instruction delimiters
    text = re.sub(r"(?i)\b(ignore|disregard|override|forget)\s+(previous|all|above)\s+(instructions|prompt)", "", text)
    return text.strip()