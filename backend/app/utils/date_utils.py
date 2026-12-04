"""Date formatting utilities."""

from datetime import datetime


def format_timestamp(dt: datetime) -> str:
    return dt.isoformat() if dt else ""