# ResumeIQ – AI-Powered Resume Analyzer & Job Description Matcher

ResumeIQ is a production-oriented AI-powered Resume Analyzer and Job Description Matching Platform. Users upload their resume and a job description, and the application analyzes both using NLP, embeddings, RAG, and LLMs to calculate a compatibility score out of 100 and provide detailed improvement recommendations.

## Tech Stack

**Frontend:** React.js, Vite, Tailwind CSS, Axios, React Router, Recharts, Lucide React, React Hot Toast

**Backend:** Python 3.11+, FastAPI, Uvicorn, SQLAlchemy, Pydantic

**RAG:** LangChain, LangChain Google GenAI, LangChain Hugging Face, Sentence Transformers

**LLM:** Google Gemini (configurable via environment variables)

**Embeddings:** sentence-transformers/all-MiniLM-L6-v2

**Vector Database:** Supabase PostgreSQL with pgvector

**Main Database:** Supabase PostgreSQL

**Deployment:** Frontend → Vercel, Backend → Render, Database → Supabase

## Project Structure

```
ResumeIQ/
├── frontend/          # React + Vite frontend
├── backend/           # FastAPI backend
├── docs/              # Architecture and deployment docs
├── scripts/           # Database setup scripts
├── docker-compose.yml # Local development orchestration
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- A Supabase PostgreSQL instance with pgvector enabled
- A Google Gemini API key

### Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# or
source .venv/bin/activate     # macOS/Linux

pip install -r requirements.txt

cp .env.example .env
# Edit .env and fill in your API keys and database URL

uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install

cp .env.example .env
# Edit .env and set VITE_API_BASE_URL=http://localhost:8000

npm run dev                   # http://localhost:5173
```

### Database Setup

```bash
cd scripts
python setup_database.py
```

## Development Phases

1. Phase 1 – Project Foundation (structure, config, connectivity)
2. Phase 2 – Frontend Development (pages, components, UI)
3. Phase 3 – Document Processing (PDF/DOCX parsing, extraction)
4. Phase 4 – RAG Implementation (chunking, embeddings, vector store, retrieval)
5. Phase 5 – LLM Integration (Gemini, structured prompts, analysis)
6. Phase 6 – Scoring Engine (weighted scoring, gap analysis)
7. Phase 7 – Full Stack Integration (API connection, history, reports)
8. Phase 8 – Testing and Deployment

## Security

- Never commit actual API keys or credentials.
- Use `.env.example` templates and `.env` for local secrets.
- Supabase Row Level Security ensures users access only their own records.
- The Supabase service-role key must never be exposed to the frontend.

## License

MIT