"""Regression tests for browser CORS access from the Vercel frontend."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VERCEL_ORIGIN = "https://resume-iq-bay.vercel.app"


def test_health_allows_vercel_origin():
    response = client.get("/api/health", headers={"Origin": VERCEL_ORIGIN})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == VERCEL_ORIGIN
    assert response.headers["access-control-allow-credentials"] == "true"


def test_upload_preflight_allows_vercel_origin():
    response = client.options(
        "/api/resume/upload",
        headers={
            "Origin": VERCEL_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == VERCEL_ORIGIN
    assert "POST" in response.headers["access-control-allow-methods"]
    assert "content-type" in response.headers["access-control-allow-headers"].lower()


def test_vercel_preview_origin_is_allowed():
    preview_origin = "https://resume-iq-bay-git-main-nithish.vercel.app"
    response = client.get("/api/health", headers={"Origin": preview_origin})

    assert response.headers["access-control-allow-origin"] == preview_origin


def test_disallowed_origin_does_not_receive_cors_header():
    response = client.get(
        "/api/health",
        headers={"Origin": "https://not-resumeiq.example.com"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_configured_origin_with_trailing_slash_is_normalized(monkeypatch):
    from app import main

    monkeypatch.setattr(
        main.settings,
        "FRONTEND_URL",
        "https://resume-iq-bay.vercel.app/",
    )

    origins = main._get_allowed_origins()

    assert VERCEL_ORIGIN in origins
    assert all(not origin.endswith("/") for origin in origins)
