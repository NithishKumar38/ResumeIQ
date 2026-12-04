"""Requirement-based retrieval strategy.

For every important job requirement, retrieves the most relevant
resume evidence using semantic search + metadata filtering.
"""

from typing import List, Dict
from app.rag.vector_store import VectorStore


class RetrievalEngine:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def retrieve_for_requirements(
        self,
        requirements: List[str],
        document_id,
        top_k_per_requirement: int = 3,
    ) -> Dict[str, List[Dict]]:
        """Retrieve relevant resume chunks for each job requirement.

        Returns a mapping of requirement -> list of matching chunks.
        """
        results = {}
        for req in requirements:
            chunks = self.vector_store.semantic_search(
                query=req,
                document_type="resume",
                document_id=document_id,
                top_k=top_k_per_requirement,
            )
            results[req] = chunks
        return results

    def retrieve_by_section(
        self,
        query: str,
        document_id,
        section_name: str,
        top_k: int = 5,
    ) -> List[Dict]:
        """Retrieve chunks from a specific resume section."""
        return self.vector_store.semantic_search(
            query=query,
            document_type="resume",
            document_id=document_id,
            section_name=section_name,
            top_k=top_k,
        )