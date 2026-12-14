"""Exception hierarchy for the Autotouch Python SDK."""

from __future__ import annotations

from typing import Any, Mapping, Optional


class AutotouchError(Exception):
    """Base exception for all errors raised by the Autotouch SDK."""


class AutotouchAPIError(AutotouchError):
    """Raised when the Autotouch API returns an HTTP 4xx or 5xx error response."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int,
        response_body: Any = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_body = response_body
        self.headers = dict(headers) if headers is not None else {}

    def __str__(self) -> str:
        return f"HTTP {self.status_code}: {self.message}"


class AutotouchAuthError(AutotouchAPIError):
    """Raised when authentication with the Autotouch API fails (HTTP 401)."""


def extract_error_message(status_code: int, response_body: Any) -> str:
    """Extract a human-readable error message from an Autotouch API error body."""
    if isinstance(response_body, Mapping):
        detail = response_body.get("detail")
        if isinstance(detail, list):
            messages = [
                str(item["msg"])
                for item in detail
                if isinstance(item, Mapping) and item.get("msg")
            ]
            if messages:
                return "; ".join(messages)
        elif isinstance(detail, Mapping):
            for key in ("message", "error", "detail"):
                value = detail.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
        elif isinstance(detail, str) and detail.strip():
            return detail.strip()

        for key in ("message", "error"):
            value = response_body.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
    elif isinstance(response_body, str) and response_body.strip():
        return response_body.strip()

    return f"Request failed with status {status_code}"
