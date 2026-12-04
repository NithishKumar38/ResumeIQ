"""Semantic matching between resume and job description using RAG retrieval."""

from typing import List, Dict
from app.rag.retrieval import RetrievalEngine


class SemanticMatcher:
    def __init__(self, retrieval_engine: RetrievalEngine):
        self.retrieval = retrieval_engine

    def match_requirements_to_resume(
        self,
        requirements: List[Dict],
        document_id,
        top_k_per_requirement: int = 3,
    ) -> List[Dict]:
        """For each requirement, retrieve relevant resume evidence.

        Returns enriched requirements with retrieved_chunks.
        """
        enriched = []
        for req in requirements:
            chunks = self.retrieval.retrieve_for_requirements(
                [req["text"]],
                document_id,
                top_k_per_requirement=top_k_per_requirement,
            )
            evidence = chunks.get(req["text"], [])
            enriched.append({
                **req,
                "retrieved_evidence": evidence,
            })
        return enriched