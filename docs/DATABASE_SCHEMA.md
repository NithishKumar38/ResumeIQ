# Database Schema

## Tables

### users
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| name | String(255) | |
| email | String(255) | Unique, indexed |
| created_at | DateTime | Default now |

### resumes
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users.id |
| file_name | String(255) | |
| file_path | String(500) | Temp file path |
| extracted_text | Text | Raw cleaned text |
| structured_data | JSON | Pydantic-validated fields |
| uploaded_at | DateTime | Default now |

### job_descriptions
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users.id |
| job_title | String(255) | |
| company_name | String(255) | |
| description | Text | Raw cleaned text |
| structured_data | JSON | Pydantic-validated fields |
| created_at | DateTime | Default now |

### resume_analysis
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK → users.id |
| resume_id | UUID | FK → resumes.id |
| job_id | UUID | FK → job_descriptions.id |
| total_score | Float | 0-100 |
| category_scores | JSON | Weighted per-category scores |
| matched_skills | JSON | List of matched skills |
| missing_skills | JSON | List of missing skills |
| related_skills | JSON | List of related skills |
| suggestions | JSON | Improvement suggestions |
| analysis_data | JSON | Full analysis payload |
| created_at | DateTime | Default now |

### document_chunks (pgvector)
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| document_id | UUID | Indexed |
| document_type | String(50) | "resume" or "job_description" |
| section_name | String(100) | Section metadata |
| chunk_content | Text | Chunk text |
| embedding | JSON | Vector (pgvector) |
| metadata | JSON | Additional metadata |
| created_at | DateTime | Default now |

## Indexes
- ix_resumes_user_id
- ix_job_descriptions_user_id
- ix_resume_analysis_user_id
- ix_document_chunks_document_id
- ix_document_chunks_document_type

## Row Level Security
All tables have RLS enabled. Policies restrict access to rows where the authenticated user's ID matches the record's user_id or document_id.