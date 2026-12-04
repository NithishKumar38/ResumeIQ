"""Embedding generation using Sentence Transformers (Hugging Face)."""

from sentence_transformers import SentenceTransformer

from app.config import settings


class EmbeddingModel:
    """Wrapper around sentence-transformers for generating embeddings."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return cls._instance

    def embed_query(self, text: str) -> list[float]:
        """Generate an embedding for a single query string."""
        return self.model.encode(text).tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of document strings."""
        return self.model.encode(texts).tolist()


# Singleton instance
embedding_model = EmbeddingModel()