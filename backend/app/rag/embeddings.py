"""Embedding generation using Sentence Transformers (Hugging Face).

The model is loaded lazily on first use so that importing this module
during FastAPI startup does not load PyTorch / the full model into RAM.
"""

from app.config import settings


class EmbeddingModel:
    """Wrapper around sentence-transformers for generating embeddings.

    The underlying SentenceTransformer is created on first call to
    embed_query/embed_documents, not at import time.
    """

    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_model(self):
        """Lazily load and cache the sentence-transformer model."""
        import torch

        from sentence_transformers import SentenceTransformer

        if self._model is None:
            torch.set_num_threads(1)
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            self._model.eval()
        return self._model

    def embed_query(self, text: str) -> list[float]:
        """Generate an embedding for a single query string."""
        return self._get_model().encode(text).tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of document strings."""
        return self._get_model().encode(texts).tolist()


# Singleton instance (cheap: no model load at import time)
embedding_model = EmbeddingModel()
