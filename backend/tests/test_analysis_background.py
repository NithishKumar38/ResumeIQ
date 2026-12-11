"""Regression tests for the background analysis task.

The task previously raised ``UnboundLocalError`` because ``ResumeAnalysis``
was imported inside the function body (in the error handler), which made the
name local for the whole function and broke the very first query.
"""

import sys
import types
from uuid import uuid4

import pytest

from app.api.routes import analysis as analysis_routes
from app.database import connection


class _FakeAnalysis:
    def __init__(self):
        self.analysis_data = {"status": "processing"}


class _FakeQuery:
    def __init__(self, result):
        self._result = result

    def filter(self, *args, **kwargs):
        return self

    def order_by(self, *args, **kwargs):
        return self

    def first(self):
        return self._result


class _FakeSession:
    def __init__(self, analysis):
        self.analysis = analysis
        self.commits = 0
        self.rollbacks = 0
        self.closed = False

    def query(self, model):
        return _FakeQuery(self.analysis)

    def add(self, obj):
        pass

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1

    def close(self):
        self.closed = True


@pytest.fixture
def fake_service(monkeypatch):
    module = types.ModuleType("app.services.analysis_service")
    errors = []

    class FakeAnalysisService:
        def __init__(self, db, vector_store=None):
            self.db = db

        def run_analysis(self, user_id, resume_id, job_id):
            if errors:
                raise errors[0]

    module.AnalysisService = FakeAnalysisService
    monkeypatch.setitem(sys.modules, "app.services.analysis_service", module)
    monkeypatch.setattr(analysis_routes, "get_vector_store", lambda: None)
    return errors


def test_background_task_records_queued_stage(monkeypatch, fake_service):
    analysis = _FakeAnalysis()
    session = _FakeSession(analysis)
    monkeypatch.setattr(connection, "SessionLocal", lambda: session)

    analysis_routes.run_analysis_background(
        user_id=uuid4(), resume_id=uuid4(), job_id=uuid4()
    )

    assert analysis.analysis_data["status"] == "processing"
    assert analysis.analysis_data["stage"] == "queued"
    assert session.closed is True


def test_background_task_marks_failed_on_exception(monkeypatch, fake_service):
    analysis = _FakeAnalysis()
    session = _FakeSession(analysis)
    monkeypatch.setattr(connection, "SessionLocal", lambda: session)
    fake_service.append(RuntimeError("quota exhausted"))

    analysis_routes.run_analysis_background(
        user_id=uuid4(), resume_id=uuid4(), job_id=uuid4()
    )

    assert analysis.analysis_data["status"] == "failed"
    assert "quota exhausted" in analysis.analysis_data["error"]
    assert session.closed is True
