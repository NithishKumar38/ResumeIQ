"""ResumeIQ FastAPI Application Entry Point.

Configures the FastAPI app, CORS middleware, exception handlers,
and mounts all API route routers.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.core.exceptions import AppException
from app.api.routes import health, resume, job_description, analysis, history, reports


def create_app() -> FastAPI:
    app = FastAPI(
        title="ResumeIQ",
        description="AI-Powered Resume Analyzer & Job Description Matcher",
        version="1.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.message, "detail": exc.detail},
        )

    # Mount API routers
    app.include_router(health.router, prefix="/api/health", tags=["Health"])
    app.include_router(resume.router, prefix="/api/resume", tags=["Resume"])
    app.include_router(job_description.router, prefix="/api/job-description", tags=["Job Description"])
    app.include_router(analysis.router, prefix="/api/analysis", tags=["Analysis"])
    app.include_router(history.router, prefix="/api/history", tags=["History"])
    app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])

    @app.get("/", include_in_schema=False)
    async def root():
        return {"message": "ResumeIQ API is running", "version": "1.0.0"}

    return app


app = create_app()