"""Official Python SDK for Autotouch AI."""

from __future__ import annotations

from ._version import __version__
from .client import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, AutotouchClient
from .errors import AutotouchAPIError, AutotouchAuthError, AutotouchError
from .resources import AuthResource, CompaniesResource, LeadsResource

__all__ = [
    "AuthResource",
    "AutotouchAPIError",
    "AutotouchAuthError",
    "AutotouchClient",
    "AutotouchError",
    "CompaniesResource",
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT",
    "LeadsResource",
    "__version__",
]
