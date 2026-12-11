"""Google Gemini LLM integration via LangChain.

The model name is configurable through the GEMINI_MODEL environment variable.
Supports structured JSON output for reliable, typed responses.
"""

from app.config import settings


def get_llm(temperature: float = 0.1, max_tokens: int | None = None):
    """Create and return a configured ChatGoogleGenerativeAI instance.

    The model version is read from settings.GEMINI_MODEL, not hardcoded.
    """
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        temperature=temperature,
        max_output_tokens=max_tokens,
        google_api_key=settings.GEMINI_API_KEY,
    )