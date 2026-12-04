"""Optional reranking of retrieval results."""

from typing import List, Dict


def rerank(
    query: str,
    results: List[Dict],
    top_k: int = 5,
) -> List[Dict]:
    """Simple reranking: boost results whose content length is reasonable
    and which contain query terms.

    In production, this could be replaced with a cross-encoder model.
    """
    query_terms = set(query.lower().split())

    for result in results:
        content = result.get("chunk_content", "").lower()
        term_overlap = sum(1 for t in query_terms if t in content)
        result["_rerank_score"] = term_overlap

    results.sort(key=lambda r: r.get("_rerank_score", 0), reverse=True)
    return results[:top_k]