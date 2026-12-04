"""Optional hybrid search: combines semantic and keyword search."""

from typing import List, Dict
from app.rag.vector_store import VectorStore


class HybridSearch:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def search(
        self,
        query: str,
        keywords: List[str],
        document_id,
        top_k: int = 5,
    ) -> List[Dict]:
        """Combine semantic search with keyword-based filtering.

        First performs semantic search, then boosts results containing
        any of the keywords.
        """
        semantic_results = self.vector_store.semantic_search(
            query=query,
            document_type="resume",
            document_id=document_id,
            top_k=top_k * 2,
        )

        keyword_lower = [k.lower() for k in keywords]
        boosted = []
        for chunk in semantic_results:
            content_lower = chunk.get("chunk_content", "").lower()
            keyword_matches = sum(1 for k in keyword_lower if k in content_lower)
            if keyword_matches > 0:
                chunk["_hybrid_boost"] = keyword_matches
                boosted.append(chunk)

        boosted.sort(key=lambda c: c.get("_hybrid_boost", 0), reverse=True)
        return boosted[:top_k]