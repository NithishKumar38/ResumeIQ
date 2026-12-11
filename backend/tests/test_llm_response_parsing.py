"""Tests for parsing LLM responses into structured models."""

import json

import pytest

from app.extraction.structured_extractor import AnalysisResult
from app.llm.structured_output import coerce_llm_text, parse_llm_json


VALID_JSON = '{"matched_skills": [], "missing_skills": [], "related_skills": [], "summary": "ok"}'


def test_coerces_plain_string():
    assert coerce_llm_text("hello") == "hello"


def test_coerces_list_of_strings():
    assert coerce_llm_text(["a", "b"]) == "a\nb"


def test_coerces_list_of_content_blocks():
    blocks = [{"type": "text", "text": "line one"}, {"type": "text", "text": "line two"}]
    assert coerce_llm_text(blocks) == "line one\nline two"


def test_parses_string_with_fences():
    raw = f"```json\n{VALID_JSON}\n```"
    result = parse_llm_json(raw, AnalysisResult)
    assert result.summary == "ok"


def test_parses_list_content_blocks():
    raw = [{"type": "text", "text": VALID_JSON}]
    result = parse_llm_json(raw, AnalysisResult)
    assert result.summary == "ok"


def test_parses_json_wrapped_in_prose():
    raw = f"Here is the analysis:\n{VALID_JSON}\nHope that helps."
    result = parse_llm_json(raw, AnalysisResult)
    assert result.summary == "ok"


def test_raises_on_invalid_json():
    with pytest.raises(json.JSONDecodeError):
        parse_llm_json("not json at all", AnalysisResult)
