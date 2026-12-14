"""Resource namespaces for the Autotouch Python SDK."""

from __future__ import annotations

from .auth import AuthResource
from .companies import CompaniesResource
from .leads import LeadsResource

__all__ = [
    "AuthResource",
    "CompaniesResource",
    "LeadsResource",
]
