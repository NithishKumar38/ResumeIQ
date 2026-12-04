# Deployment Guide

## Frontend (Vercel)

1. Push code to GitHub.
2. Connect the repository to Vercel.
3. Configure build settings:
   - Build command: `npm run build`
   - Output directory: `dist`
   - Install command: `npm install`
4. Add environment variable: `VITE_API_BASE_URL` = production backend URL.
5. Configure SPA routing: rewrite all routes to `index.html` (see `vercel.json`).
6. Deploy.

## Backend (Render)

1. Push code to GitHub.
2. Connect the repository to Render as a Web Service.
3. Configure:
   - Runtime: Python 3.11
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables (from `.env.example`):
   - DATABASE_URL, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, SUPABASE_STORAGE_BUCKET, GEMINI_API_KEY, GEMINI_MODEL, EMBEDDING_MODEL, FRONTEND_URL, SECRET_KEY
5. Enable health check at `/api/health`.
6. Configure CORS with `FRONTEND_URL` pointing to production Vercel domain.
7. Deploy.

## Database (Supabase)

1. Create a new Supabase project.
2. Enable the pgvector extension in SQL Editor: `CREATE EXTENSION IF NOT EXISTS vector;`
3. Run `scripts/setup_database.py` to create tables and apply RLS.
4. Create a storage bucket named `resumeiq-documents` (or set `SUPABASE_STORAGE_BUCKET`).
5. Note the project URL and service-role key for backend env vars.

## Security Checklist

- [ ] Never commit `.env` or actual API keys.
- [ ] Use `.env.example` templates only.
- [ ] Supabase service-role key is backend-only, never in frontend.
- [ ] CORS restricted to production frontend domain.
- [ ] Row Level Security enabled on all tables.
- [ ] HTTPS enforced in production.