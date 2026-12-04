"""Custom application exceptions and centralized error handling."""

from typing import Any


class AppException(Exception):
    """Base application exception."""

    def __init__(
        self,
        status_code: int,
        message: str,
        detail: Any = None,
    ):
        self.status_code = status_code
        self.message = message
        self.detail = detail
        super().__init__(message)