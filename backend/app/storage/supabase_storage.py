"""Supabase Storage client for document file buckets."""

from supabase import create_client, Client

from app.config import settings


class SupabaseStorage:
    def __init__(self):
        self.client: Client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY,
        )
        self.bucket = settings.SUPABASE_STORAGE_BUCKET

    def upload_file(self, file_path: str, file_bytes: bytes, content_type: str) -> str:
        """Upload a file to Supabase Storage and return the public URL."""
        response = self.client.storage.from_(self.bucket).upload(
            file_path,
            file_bytes,
            {"content-type": content_type},
        )
        if response.get("error"):
            raise Exception(f"Supabase upload error: {response['error']}")
        public_url = self.client.storage.from_(self.bucket).get_public_url(file_path)
        return public_url

    def delete_file(self, file_path: str) -> bool:
        """Delete a file from Supabase Storage."""
        response = self.client.storage.from_(self.bucket).remove([file_path])
        return not response.get("error")