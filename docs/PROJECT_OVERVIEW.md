# Project Overview

ResumeIQ is an AI-powered Resume Analyzer and Job Description Matching Platform.

## Core Workflow

1. User opens the ResumeIQ website.
2. User uploads their resume (PDF or DOCX).
3. User uploads or pastes a job description.
4. User clicks Analyze Resume.
5. Backend extracts information from both documents.
6. RAG retrieves relevant resume sections for individual job requirements.
7. LLM analyzes the relationship between resume and job description.
8. Scoring engine calculates compatibility score out of 100.
9. Application identifies matched and missing skills.
10. Application generates personalized improvement suggestions.
11. Results appear on the dashboard.
12. User can download the analysis report.

## Key Design Principles

- **Deterministic scoring:** The final score is computed by a Python scoring engine, not invented by the LLM.
- **RAG-based retrieval:** For every job requirement, the system retrieves the most relevant resume evidence.
- **No fabrication:** The system never invents projects, experience, certifications, or achievements.
- **Explainable:** Every score point is traceable to evidence.
- **Secure:** Row Level Security ensures users access only their own data. Service-role keys are never exposed to the frontend.