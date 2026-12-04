"""Database setup script for ResumeIQ.

Creates tables, enables pgvector extension, and applies Row Level Security.
Run after configuring DATABASE_URL in .env.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import engine, Base
from app.database import models  # noqa: F401  ensure models are registered


def create_tables():
    """Create all SQLAlchemy tables."""
    Base.metadata.create_all(bind=engine)
    print("✓ All tables created successfully")


def enable_pgvector():
    """Enable pgvector extension (requires Supabase/PostgreSQL with pgvector)."""
    from sqlalchemy import text
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.commit()
    print("✓ pgvector extension enabled")


def apply_rls():
    """Apply Row Level Security policies (Supabase-specific)."""
    from sqlalchemy import text
    rls_sql = """
    ALTER TABLE users ENABLE ROW LEVEL SECURITY;
    ALTER TABLE resumes ENABLE ROW LEVEL SECURITY;
    ALTER TABLE job_descriptions ENABLE ROW LEVEL SECURITY;
    ALTER TABLE resume_analysis ENABLE ROW LEVEL SECURITY;
    ALTER TABLE document_chunks ENABLE ROW LEVEL SECURITY;

    CREATE POLICY IF NOT EXISTS users_own_data ON users
        FOR ALL USING (auth.uid()::text = id::text);
    CREATE POLICY IF NOT EXISTS resumes_own_data ON resumes
        FOR ALL USING (auth.uid()::text = user_id::text);
    CREATE POLICY IF NOT EXISTS job_descriptions_own_data ON job_descriptions
        FOR ALL USING (auth.uid()::text = user_id::text);
    CREATE POLICY IF NOT EXISTS analysis_own_data ON resume_analysis
        FOR ALL USING (auth.uid()::text = user_id::text);
    CREATE POLICY IF NOT EXISTS chunks_own_data ON document_chunks
        FOR ALL USING (auth.uid()::text = document_id::text);
    """
    with engine.connect() as conn:
        conn.execute(text(rls_sql))
        conn.commit()
    print("✓ Row Level Security policies applied")


if __name__ == "__main__":
    create_tables()
    try:
        enable_pgvector()
    except Exception as exc:
        print(f"⚠ pgvector setup skipped (may already be enabled): {exc}")
    try:
        apply_rls()
    except Exception as exc:
        print(f"⚠ RLS setup skipped: {exc}")
    print("✓ Database setup complete")