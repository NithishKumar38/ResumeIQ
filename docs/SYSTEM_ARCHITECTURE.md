# System Architecture

## High-Level Diagram

```
Frontend (React/Vite)  <---->  Backend (FastAPI)  <---->  Supabase PostgreSQL + pgvector
                                                      ^
                                                      |
                                              Google Gemini API
                                                      ^
                                              Sentence Transformers
```

## Component Layers

### Frontend
- React.js + Vite + Tailwind CSS
- Pages: Home, AnalyzeResume, AnalysisDashboard, AnalysisHistory, Settings
- Components: Upload, Dashboard charts, Skills comparison, Reports
- State: React Context (AnalysisContext), custom hooks

### Backend
- FastAPI with modular route structure
- Layers: API routes → Services → Extraction → RAG → LLM → Analysis → Database
- LLM: Google Gemini via LangChain (configurable model)
- Embeddings: Sentence Transformers (all-MiniLM-L6-v2)
- Vector store: Supabase pgvector with semantic search

### Database
- Supabase PostgreSQL with pgvector extension
- Tables: users, resumes, job_descriptions, resume_analysis, document_chunks
- Row Level Security for multi-tenant data isolation

## Data Flow

1. File upload → validation → temp storage → text extraction (PyMuPDF/python-docx)
2. Text cleaning → section-aware chunking → embedding generation → pgvector storage
3. Job description → requirement decomposition → RAG retrieval for each requirement
4. LLM analysis (structured JSON) → deterministic scoring engine → gap analysis → suggestions
5. Results persisted to database → frontend dashboard → PDF report download