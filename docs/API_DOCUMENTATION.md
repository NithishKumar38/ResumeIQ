# API Documentation

Base URL: `http://localhost:8000` (dev) or Render production URL

## Health

### GET /api/health
Returns backend and service health information.

**Response:**
```json
{ "status": "healthy", "service": "resumeiq-backend", "version": "1.0.0" }
```

## Resume

### POST /api/resume/upload
Upload a PDF or DOCX resume. Multipart form with `file` and `user_id`.

### GET /api/resume/{resume_id}
Retrieve resume details including extracted text and structured data.

### DELETE /api/resume/{resume_id}
Delete a resume and its associated chunks.

## Job Description

### POST /api/job-description/upload
Upload a PDF or DOCX job description.

### POST /api/job-description/text
Submit a pasted job description. Form fields: `job_title`, `description`, `user_id`, `company_name` (optional).

### GET /api/job-description/{job_id}
Retrieve job description details.

## Analysis

### POST /api/analysis/create
Start resume-job analysis. Query params: `resume_id`, `job_id`, `user_id`.

### GET /api/analysis/{analysis_id}
Retrieve analysis results including score, skills, and suggestions.

### GET /api/history
Retrieve previous analyses for a user. Query param: `user_id`.

### DELETE /api/analysis/{analysis_id}
Delete an analysis.

## Reports

### GET /api/reports/{analysis_id}/pdf
Generate and download a PDF analysis report.

## Error Handling
All errors return JSON with `error` and `detail` fields and appropriate HTTP status codes (400, 404, 500).