"""Shared type aliases for the Autotouch Python SDK."""

from __future__ import annotations

from typing import Any, Dict, List, Literal, Mapping, Sequence, TypedDict, Union

JSONObject = Dict[str, Any]
JSONValue = Union[None, bool, int, float, str, List[Any], Dict[str, Any]]
FilterDescriptor = Mapping[str, Any]
SortSpec = Mapping[str, Any]
SortOrder = Literal["asc", "desc"]
LeadStatus = Literal[
    "new",
    "qualified",
    "contacting",
    "converted",
    "customer",
    "unqualified",
    "bad_data",
    "nurture",
    "do_not_contact",
]


class AuthCheckResponse(TypedDict, total=False):
    """Response returned by ``GET /auth/check``."""

    ok: bool
    auth_type: str
    user_id: str
    email: str
    organization_id: str
    api_key_id: str
    api_key_name: str
    granted_scopes: List[str]
    missing_sales_scopes: List[str]


class LeadQueryResponse(TypedDict, total=False):
    """Response returned by ``POST /leads/query``."""

    leads: List[JSONObject]
    next_cursor: str
    has_more: bool
    total_count: int


class CompanyQueryResponse(TypedDict, total=False):
    """Response returned by ``POST /companies/query``."""

    companies: List[JSONObject]
    next_cursor: str
    has_more: bool
    total_count: int


IdInput = Union[str, Sequence[str]]
