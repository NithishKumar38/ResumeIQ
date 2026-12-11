"""Supabase pgvector vector store operations.

Stores document embeddings with metadata and supports semantic
similarity search with metadata filtering.
"""

import json
from typing import List, Dict, Optional
from uuid import UUID
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from supabase import Client

from app.config import settings
from app.rag.embeddings import embedding_model


class VectorStore:
    def __init__(self, supabase_client: "Client"):
        self.client = supabase_client

    def store_chunks(
        self,
        chunks: list[Dict],
        document_id: UUID,
    ) -> None:
        """Store document chunks with embeddings in Supabase pgvector.

        Each chunk dict should have: chunk_content, section_name,
        document_type, metadata.
        """
        if not chunks:
            return

        texts = [c["chunk_content"] for c in chunks]
        embeddings = embedding_model.embed_documents(texts)

        rows = []
        for chunk, embedding in zip(chunks, embeddings):
            rows.append({
                "document_id": str(document_id),
                "document_type": chunk["document_type"],
                "section_name": chunk.get("section_name"),
                "chunk_content": chunk["chunk_content"],
                "embedding": embedding,
                "chunk_metadata": chunk.get("metadata", {}),
            })

        self.client.table("document_chunks").insert(rows).execute()

    def semantic_search(
        self,
        query: str,
        document_type: Optional[str] = None,
        section_name: Optional[str] = None,
        document_id: Optional[UUID] = None,
        top_k: int = 5,
        similarity_threshold: float = 0.3,
    ) -> list[Dict]:
        """Perform semantic similarity search using pgvector.

        Supports filtering by document_type, section_name, and document_id.
        """
        query_embedding = embedding_model.embed_query(query)

        # Use Supabase RPC for pgvector similarity search
        # Assumes a match_documents function exists in the database
        rpc_params = {
            "query_embedding": json.dumps(query_embedding),
            "match_threshold": similarity_threshold,
            "match_count": top_k,
        }

        if document_type:
            rpc_params["filter_document_type"] = document_type
        if section_name:
            rpc_params["filter_section_name"] = section_name
        if document_id:
            rpc_params["filter_document_id"] = str(document_id)

        result = self.client.rpc("match_documents", rpc_params).execute()

        return result.data or []

    def delete_chunks_for_document(self, document_id: UUID) -> None:
        """Delete all chunks associated with a document when it is deleted."""
        self.client.table("document_chunks").delete().eq(
            "document_id", str(document_id)
        ).execute()