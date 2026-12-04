"""Text processing utilities."""

import re


def truncate_text(text: str, max_length: int = 4000) -> str:
    """Truncate text to fit within LLM context limits."""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def extract_keywords(text: str) -> list[str]:
    """Extract simple keywords from text."""
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    stop_words = {"the", "and", "for", "with", "this", "that", "have", "has", "had", "are", "was", "were"}
    return [w for w in words if w not in stop_words]