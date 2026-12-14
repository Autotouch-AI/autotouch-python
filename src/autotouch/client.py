"""HTTP client for the Autotouch AI REST API."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from types import TracebackType
from typing import Any, Dict, Mapping, Optional, Type

from ._version import __version__
from .errors import (
    AutotouchAPIError,
    AutotouchAuthError,
    AutotouchError,
    extract_error_message,
)
from .resources import AuthResource, CompaniesResource, LeadsResource

DEFAULT_BASE_URL = "https://app.autotouch.ai/api"
DEFAULT_TIMEOUT = 30.0


def _decode_body(raw: bytes) -> Any:
    if not raw:
        return None
    text = raw.decode("utf-8", errors="replace").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


class AutotouchClient:
    """Official Python client for the Autotouch AI REST API.

    Args:
        api_key: Developer API key. Falls back to the ``AUTOTOUCH_API_KEY``
            environment variable when omitted.
        base_url: API base URL. Defaults to ``https://app.autotouch.ai/api``
            (or the ``AUTOTOUCH_BASE_URL`` environment variable if set).
        timeout: Request timeout in seconds. Defaults to ``30.0``.
        user_agent: Optional custom ``User-Agent`` header value.
        opener: Optional ``urllib.request.OpenerDirector`` for custom transport
            configuration or testing.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        user_agent: Optional[str] = None,
        opener: Optional[urllib.request.OpenerDirector] = None,
    ) -> None:
        resolved_key = (api_key if api_key is not None else os.environ.get("AUTOTOUCH_API_KEY", "")).strip()
        if not resolved_key:
            raise AutotouchError(
                "Missing Autotouch API key. Pass api_key=... or set the AUTOTOUCH_API_KEY environment variable."
            )

        if isinstance(timeout, bool) or timeout <= 0:
            raise ValueError("timeout must be a positive number of seconds.")

        resolved_base_url = (
            base_url
            if base_url is not None
            else os.environ.get("AUTOTOUCH_BASE_URL", DEFAULT_BASE_URL)
        ).strip().rstrip("/")
        if not resolved_base_url:
            raise ValueError("base_url must be a non-empty URL.")

        self._api_key = resolved_key
        self.base_url = resolved_base_url
        self.timeout = float(timeout)
        self.user_agent = user_agent or f"autotouch-python/{__version__}"
        self._opener = opener
        self._closed = False

        self.auth = AuthResource(self)
        self.leads = LeadsResource(self)
        self.companies = CompaniesResource(self)

    def __repr__(self) -> str:
        return f"AutotouchClient(base_url={self.base_url!r}, timeout={self.timeout!r})"

    def __enter__(self) -> AutotouchClient:
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        self.close()

    def close(self) -> None:
        """Close the client."""
        self._closed = True

    def _build_url(self, path: str, params: Optional[Mapping[str, Any]] = None) -> str:
        normalized_path = path if path.startswith("/") else f"/{path}"
        url = f"{self.base_url}{normalized_path}"
        if params:
            filtered = {k: v for k, v in params.items() if v is not None}
            if filtered:
                query = urllib.parse.urlencode(filtered, doseq=True)
                separator = "&" if "?" in url else "?"
                url = f"{url}{separator}{query}"
        return url

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = None,
        params: Optional[Mapping[str, Any]] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Any:
        """Send an authenticated HTTP request to the Autotouch API."""
        if self._closed:
            raise AutotouchError("Cannot send requests on a closed AutotouchClient.")

        url = self._build_url(path, params=params)
        request_headers: Dict[str, str] = {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
            "User-Agent": self.user_agent,
        }
        if headers:
            request_headers.update(headers)

        data: Optional[bytes] = None
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            request_headers.setdefault("Content-Type", "application/json")

        req = urllib.request.Request(
            url=url,
            data=data,
            headers=request_headers,
            method=method.upper(),
        )

        try:
            open_fn = self._opener.open if self._opener is not None else urllib.request.urlopen
            with open_fn(req, timeout=self.timeout) as resp:
                raw_body = resp.read()
                return _decode_body(raw_body)
        except urllib.error.HTTPError as exc:
            raw_error_body = b""
            try:
                raw_error_body = exc.read()
            finally:
                try:
                    exc.close()
                except Exception:
                    pass

            parsed_body = _decode_body(raw_error_body)
            response_headers = dict(exc.headers.items()) if exc.headers is not None else {}
            message = extract_error_message(exc.code, parsed_body)

            if exc.code == 401:
                raise AutotouchAuthError(
                    message,
                    status_code=exc.code,
                    response_body=parsed_body,
                    headers=response_headers,
                ) from exc

            raise AutotouchAPIError(
                message,
                status_code=exc.code,
                response_body=parsed_body,
                headers=response_headers,
            ) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise AutotouchError(f"Network error calling {method.upper()} {path}: {exc}") from exc
