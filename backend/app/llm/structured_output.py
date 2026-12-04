"""Pydantic output parsers for LLM structured responses.

Parses raw LLM JSON output into typed AnalysisResult models.
"""

import json
import re
from typing import Type, TypeVar
from pydantic import BaseModel

from app.extraction.structured_extractor import AnalysisResult

T = TypeVar("T", bound=BaseModel)


def parse_llm_json(raw_response: str, model_class: Type[T]) -> T:
    """Parse a raw LLM JSON string into a Pydantic model.

    Strips markdown fences if present and validates the result.
    """
    cleaned = raw_response.strip()

    # Remove markdown code fences if present
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    data = json.loads(cleaned)
    return model_class(**data)