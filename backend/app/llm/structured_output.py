"""Pydantic output parsers for LLM structured responses.

Parses raw LLM JSON output into typed AnalysisResult models.
"""

import json
import re
from typing import Any, Type, TypeVar
from pydantic import BaseModel

from app.extraction.structured_extractor import AnalysisResult

T = TypeVar("T", bound=BaseModel)


def coerce_llm_text(raw: Any) -> str:
    """Flatten an LLM message payload into plain text.

    Newer Gemini/LangChain versions may return ``AIMessage.content`` as a list
    of content blocks (strings or ``{"type": "text", "text": ...}`` dicts)
    instead of a single string.
    """
    if isinstance(raw, str):
        return raw
    if isinstance(raw, list):
        parts: list[str] = []
        for item in raw:
            text = coerce_llm_text(item)
            if text:
                parts.append(text)
        return "\n".join(parts)
    if isinstance(raw, dict):
        for key in ("text", "content", "response"):
            value = raw.get(key)
            if isinstance(value, (str, list)):
                return coerce_llm_text(value)
        return ""
    if raw is None:
        return ""
    return str(raw)


def parse_llm_json(raw_response: Any, model_class: Type[T]) -> T:
    """Parse a raw LLM JSON response into a Pydantic model.

    Handles list-style content blocks, markdown fences, and prose wrapped
    around the JSON object.
    """
    cleaned = coerce_llm_text(raw_response).strip()

    # Remove markdown code fences if present
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    # If the model added prose, keep the outermost JSON object.
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]

    data = json.loads(cleaned)
    return model_class(**data)
