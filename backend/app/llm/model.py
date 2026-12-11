"""Google Gemini LLM integration via LangChain.

The model name is configurable through the GEMINI_MODEL environment variable.
Supports structured JSON output for reliable, typed responses.
"""

import logging

from app.config import settings

logger = logging.getLogger("resumeiq")


def get_llm(
    temperature: float = 0.1,
    max_tokens: int | None = None,
    model: str | None = None,
):
    """Create and return a configured ChatGoogleGenerativeAI instance.

    The model version is read from settings.GEMINI_MODEL unless an explicit
    override is supplied (used for the fallback model).
    """
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=model or settings.GEMINI_MODEL,
        temperature=temperature,
        max_output_tokens=max_tokens,
        google_api_key=settings.GEMINI_API_KEY,
        # Fail quickly on quota/rate-limit errors instead of retrying in the
        # background for several minutes.
        max_retries=0,
        timeout=settings.GEMINI_TIMEOUT_SECONDS,
    )


DEFAULT_FALLBACK_MODELS = ("gemini-2.5-flash", "gemini-flash-latest")


def _model_chain() -> list[str]:
    """Return the models to try in order.

    Order: the configured primary, then comma-separated ``GEMINI_FALLBACK_MODEL``
    entries, then built-in defaults. The built-ins guarantee recovery even if
    the deployment's environment still points at an exhausted model.
    """
    primary = settings.GEMINI_MODEL
    chain = [primary]
    for model in (settings.GEMINI_FALLBACK_MODEL or "").split(","):
        model = model.strip()
        if model and model not in chain:
            chain.append(model)
    for model in DEFAULT_FALLBACK_MODELS:
        if model not in chain:
            chain.append(model)
    return chain


def invoke_llm(prompt: str, temperature: float = 0.1, max_tokens: int | None = None):
    """Invoke Gemini, trying the primary model and then fallbacks in order.

    Primary models can be exhausted (free-tier 429/quota) or temporarily
    unavailable. Because a failed LLM call previously stalled the background
    analysis forever, we fail fast on each model and move to the next one
    before surfacing the last error.
    """
    chain = _model_chain()
    last_error: Exception | None = None

    for model in chain:
        try:
            llm = get_llm(temperature=temperature, max_tokens=max_tokens, model=model)
            return llm.invoke(prompt)
        except Exception as exc:
            last_error = exc
            logger.warning(
                "Model %s failed (%s: %s)",
                model,
                type(exc).__name__,
                str(exc)[:300],
            )

    assert last_error is not None
    raise last_error