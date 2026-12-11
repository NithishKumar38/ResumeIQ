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


def invoke_llm(prompt: str, temperature: float = 0.1, max_tokens: int | None = None):
    """Invoke Gemini, falling back to ``GEMINI_FALLBACK_MODEL`` on failure.

    Primary models can be exhausted (free-tier 429/quota) or temporarily
    unavailable. Because a failed LLM call previously stalled the background
    analysis forever, we retry once with a different model before surfacing
    the error.
    """
    primary_model = settings.GEMINI_MODEL
    llm = get_llm(temperature=temperature, max_tokens=max_tokens, model=primary_model)
    try:
        return llm.invoke(prompt)
    except Exception as exc:
        fallback_model = (settings.GEMINI_FALLBACK_MODEL or "").strip()
        if not fallback_model or fallback_model == primary_model:
            raise
        logger.warning(
            "Primary model %s failed (%s: %s); retrying with fallback model %s",
            primary_model,
            type(exc).__name__,
            str(exc)[:300],
            fallback_model,
        )
        fallback_llm = get_llm(
            temperature=temperature,
            max_tokens=max_tokens,
            model=fallback_model,
        )
        return fallback_llm.invoke(prompt)