"""Initialize and validate the Supabase pgvector store connection."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import settings
from supabase import create_client


def initialize():
    client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)

    # Verify the document_chunks table is accessible
    result = client.table("document_chunks").select("id", count="exact").limit(1).execute()
    print(f"✓ Vector store connected. document_chunks table accessible.")

    # Verify storage bucket
    try:
        buckets = client.storage.list_buckets()
        bucket_names = [b.name for b in buckets]
        if settings.SUPABASE_STORAGE_BUCKET not in bucket_names:
            print(f"⚠ Storage bucket '{settings.SUPABASE_STORAGE_BUCKET}' not found. Create it in Supabase.")
        else:
            print(f"✓ Storage bucket '{settings.SUPABASE_STORAGE_BUCKET}' exists.")
    except Exception as exc:
        print(f"⚠ Could not list storage buckets: {exc}")

    print("✓ Vector store initialization complete")


if __name__ == "__main__":
    initialize()