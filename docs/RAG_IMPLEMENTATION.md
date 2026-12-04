# RAG Implementation

## Document Processing Pipeline

1. **Extract text** from PDF (PyMuPDF) or DOCX (python-docx).
2. **Clean text** — normalize whitespace, remove control characters, sanitize prompt-injection patterns.
3. **Section-aware chunking** — detect section headers (Skills, Experience, Projects, Education, etc.) and split into chunks preserving section metadata.
4. **Generate embeddings** using sentence-transformers/all-MiniLM-L6-v2.
5. **Store in Supabase pgvector** with document_id, document_type, section_name, and metadata.

## Retrieval Strategy

- Semantic similarity search using cosine distance on pgvector.
- Metadata filtering by document_type, section_name, document_id.
- Top-K retrieval per job requirement (default K=3).
- Requirement-based retrieval: for every job requirement, retrieve the most relevant resume evidence.
- Optional hybrid search (semantic + keyword boost).
- Optional reranking (cross-encoder or term-overlap boost).

## Chunking Example

Resume sections detected:
- Technical Skills
- Experience
- Projects
- Education
- Certifications

Job description sections detected:
- Required Qualifications
- Preferred Qualifications
- Responsibilities
- Technical Requirements

Each chunk preserves: document_id, document_type, section_name, chunk_content, embedding, metadata.