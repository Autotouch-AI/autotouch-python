"""Authentication resource for the Autotouch Python SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ..types import AuthCheckResponse

if TYPE_CHECKING:
    from ..client import AutotouchClient


class AuthResource:
    """Endpoints for verifying API credentials and inspecting granted scopes."""

    def __init__(self, client: AutotouchClient) -> None:
        self._client = client

    def check(self) -> AuthCheckResponse:
        """Verify the configured API key via ``GET /auth/check``."""
        response = self._client.request("GET", "/auth/check")
        return cast(AuthCheckResponse, response)
