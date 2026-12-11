"""SQLAlchemy database connection and session management."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db_session():
    """Yield a SQLAlchemy session and always close it after the request.

    FastAPI treats generator dependencies specially: the code after ``yield``
    runs when the request finishes. Returning a session directly (the old
    behaviour) leaked a pooled connection on every request, eventually
    exhausting the pool during analysis-status polling.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()