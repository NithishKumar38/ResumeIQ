"""Regression tests for Gemini model fallback behaviour."""

import pytest

from app.llm import model as llm_model


class _FakeLLM:
    def __init__(self, name, response=None, error=None):
        self.name = name
        self.response = response
        self.error = error
        self.calls = 0

    def invoke(self, prompt):
        self.calls += 1
        if self.error is not None:
            raise self.error
        return self.response


@pytest.fixture
def settings(monkeypatch):
    monkeypatch.setattr(llm_model.settings, "GEMINI_MODEL", "primary-model")
    monkeypatch.setattr(llm_model.settings, "GEMINI_FALLBACK_MODEL", "fallback-model")
    return llm_model.settings


def test_uses_primary_model_when_it_succeeds(monkeypatch, settings):
    primary = _FakeLLM("primary", response="ok")
    created = []

    def fake_get_llm(temperature=0.1, max_tokens=None, model=None):
        created.append(model)
        return primary

    monkeypatch.setattr(llm_model, "get_llm", fake_get_llm)

    assert llm_model.invoke_llm("prompt") == "ok"
    assert created == ["primary-model"]
    assert primary.calls == 1


def test_falls_back_when_primary_raises(monkeypatch, settings):
    primary = _FakeLLM("primary", error=RuntimeError("429 ResourceExhausted: quota"))
    fallback = _FakeLLM("fallback", response="fallback-ok")
    instances = {"primary-model": primary, "fallback-model": fallback}
    created = []

    def fake_get_llm(temperature=0.1, max_tokens=None, model=None):
        created.append(model)
        return instances[model]

    monkeypatch.setattr(llm_model, "get_llm", fake_get_llm)

    assert llm_model.invoke_llm("prompt") == "fallback-ok"
    assert created == ["primary-model", "fallback-model"]
    assert primary.calls == 1
    assert fallback.calls == 1


def test_reraises_when_no_distinct_fallback(monkeypatch, settings):
    monkeypatch.setattr(llm_model.settings, "GEMINI_FALLBACK_MODEL", "primary-model")
    primary = _FakeLLM("primary", error=RuntimeError("boom"))
    calls = []

    def fake_get_llm(temperature=0.1, max_tokens=None, model=None):
        calls.append(model)
        return primary

    monkeypatch.setattr(llm_model, "get_llm", fake_get_llm)

    with pytest.raises(RuntimeError):
        llm_model.invoke_llm("prompt")
    assert calls == ["primary-model"]
