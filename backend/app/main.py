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


def _get_allowed_origins() -> list[str]:
    """Return the origins allowed to call the API.

    ``FRONTEND_URL`` may contain one or more comma-separated origins. Values
    are normalized because a browser's ``Origin`` header never includes a
    trailing slash. The production Vercel origin is always included so a
    stale or slightly malformed environment variable cannot break the
    deployed frontend.
    """
    configured = [
        origin.strip().strip('"').strip("'").rstrip("/")
        for origin in settings.FRONTEND_URL.split(",")
        if origin.strip()
    ]
    defaults = [
        "https://resume-iq-bay.vercel.app",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    return list(dict.fromkeys([*configured, *defaults]))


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
        allow_origins=_get_allowed_origins(),
        # Allow Vercel preview deployments for this project. The regex is
        # scoped to the project so credentials are never combined with a
        # wildcard origin.
        allow_origin_regex=r"https://resume-iq-bay(?:-[a-z0-9-]+)*\.vercel\.app",
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        max_age=600,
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