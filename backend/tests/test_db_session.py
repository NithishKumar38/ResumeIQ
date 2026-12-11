"""Regression test for database session lifecycle."""

import pytest

from app.database import connection


def test_get_db_session_closes_session(monkeypatch):
    """The session must be closed when the dependency generator finishes."""

    class FakeSession:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()
    monkeypatch.setattr(connection, "SessionLocal", lambda: fake_session)

    dependency = connection.get_db_session()

    assert next(dependency) is fake_session
    assert fake_session.closed is False

    with pytest.raises(StopIteration):
        next(dependency)

    assert fake_session.closed is True
