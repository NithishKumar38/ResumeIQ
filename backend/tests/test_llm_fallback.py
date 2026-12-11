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


def test_chain_puts_primary_first_then_configured_then_defaults(monkeypatch, settings):
    chain = llm_model._model_chain()
    assert chain[0] == "primary-model"
    assert chain[1] == "fallback-model"
    assert "gemini-2.5-flash" in chain
    assert "gemini-flash-latest" in chain
    # No duplicates even when a default is also configured.
    assert len(chain) == len(set(chain))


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
        return instances.get(model, fallback)

    monkeypatch.setattr(llm_model, "get_llm", fake_get_llm)

    assert llm_model.invoke_llm("prompt") == "fallback-ok"
    assert created == ["primary-model", "fallback-model"]
    assert primary.calls == 1
    assert fallback.calls == 1


def test_multi_model_chain_skips_failing_models(monkeypatch, settings):
    monkeypatch.setattr(llm_model.settings, "GEMINI_FALLBACK_MODEL", "m1,m2")
    monkeypatch.setattr(llm_model, "DEFAULT_FALLBACK_MODELS", ())
    calls = []

    def fake_get_llm(temperature=0.1, max_tokens=None, model=None):
        calls.append(model)
        if model in ("primary-model", "m1"):
            raise RuntimeError(f"{model} quota")
        return _FakeLLM(model, response=f"ok-{model}")

    monkeypatch.setattr(llm_model, "get_llm", fake_get_llm)

    assert llm_model.invoke_llm("prompt") == "ok-m2"
    assert calls == ["primary-model", "m1", "m2"]


def test_reraises_last_error_when_everything_fails(monkeypatch, settings):
    monkeypatch.setattr(llm_model.settings, "GEMINI_FALLBACK_MODEL", "")
    monkeypatch.setattr(llm_model, "DEFAULT_FALLBACK_MODELS", ())
    calls = []

    def fake_get_llm(temperature=0.1, max_tokens=None, model=None):
        calls.append(model)
        return _FakeLLM(model, error=RuntimeError(f"boom-{model}"))

    monkeypatch.setattr(llm_model, "get_llm", fake_get_llm)

    with pytest.raises(RuntimeError, match="boom-primary-model"):
        llm_model.invoke_llm("prompt")
    assert calls == ["primary-model"]
