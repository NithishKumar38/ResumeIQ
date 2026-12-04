"""Dependency injection for database sessions, Supabase client, LLM, and embeddings."""

from functools import lru_cache

from app.config import settings
from app.database.connection import get_db_session


@lru_cache()
def get_settings():
    return settings


def get_db():
    """Yield a SQLAlchemy database session and close it after use."""
    db = get_db_session()
    try:
        yield db
    finally:
        db.close()