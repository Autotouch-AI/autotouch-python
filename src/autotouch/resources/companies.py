"""Companies resource for the Autotouch Python SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Mapping, Optional, Sequence, Union, cast
from urllib.parse import quote

from ..types import CompanyQueryResponse, FilterDescriptor, IdInput, JSONObject, SortOrder
from .leads import _normalize_id, _normalize_ids, _strip_none

if TYPE_CHECKING:
    from ..client import AutotouchClient


class CompaniesResource:
    """Endpoints for creating, querying, updating, and deleting companies."""

    def __init__(self, client: AutotouchClient) -> None:
        self._client = client

    def create(
        self,
        *,
        name: Optional[str] = None,
        domain: Optional[str] = None,
        industry: Optional[str] = None,
        employee_count: Optional[Union[int, str]] = None,
        phone: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        location: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        zip_code: Optional[str] = None,
        timezone: Optional[str] = None,
        custom_fields: Optional[Mapping[str, Any]] = None,
        **extra: Any,
    ) -> JSONObject:
        """Create a new company via ``POST /companies/``."""
        serialized_employee_count: Optional[str] = None
        if employee_count is not None:
            serialized_employee_count = str(employee_count)

        body: Dict[str, Any] = _strip_none(
            {
                "name": name,
                "domain": domain,
                "industry": industry,
                "employee_count": serialized_employee_count,
                "phone": phone,
                "linkedin_url": linkedin_url,
                "location": location,
                "city": city,
                "state": state,
                "country": country,
                "zip_code": zip_code,
                "timezone": timezone,
                "custom_fields": dict(custom_fields) if custom_fields is not None else None,
            }
        )
        body.update(_strip_none(extra))
        return cast(JSONObject, self._client.request("POST", "/companies/", json_body=body))

    def get(self, company_id: str) -> JSONObject:
        """Fetch a single company by ID via ``GET /companies/{company_id}``."""
        normalized_id = _normalize_id(company_id, "company_id")
        path = f"/companies/{quote(normalized_id, safe='')}"
        return cast(JSONObject, self._client.request("GET", path))

    def update(
        self,
        company_id: str,
        *,
        name: Optional[str] = None,
        industry: Optional[str] = None,
        employee_count: Optional[Union[int, str]] = None,
        phone: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        location: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        zip_code: Optional[str] = None,
        timezone: Optional[str] = None,
        **extra: Any,
    ) -> JSONObject:
        """Update an existing company by ID via ``PATCH /companies/{company_id}``."""
        normalized_id = _normalize_id(company_id, "company_id")
        body: Dict[str, Any] = _strip_none(
            {
                "name": name,
                "industry": industry,
                "employee_count": employee_count,
                "phone": phone,
                "linkedin_url": linkedin_url,
                "location": location,
                "city": city,
                "state": state,
                "country": country,
                "zip_code": zip_code,
                "timezone": timezone,
            }
        )
        body.update(_strip_none(extra))
        path = f"/companies/{quote(normalized_id, safe='')}"
        return cast(JSONObject, self._client.request("PATCH", path, json_body=body))

    def query(
        self,
        *,
        search: Optional[str] = None,
        qualified_only: bool = False,
        filter: Optional[FilterDescriptor] = None,
        sort: Optional[str] = None,
        order: Optional[SortOrder] = None,
        limit: int = 25,
        offset: Optional[int] = None,
        cursor: Optional[str] = None,
        include_memory: Optional[bool] = None,
        columns: Optional[Sequence[str]] = None,
        **extra: Any,
    ) -> CompanyQueryResponse:
        """Query companies via ``POST /companies/query``."""
        if limit < 1:
            raise ValueError("limit must be at least 1.")

        body: Dict[str, Any] = {
            "qualified_only": bool(qualified_only),
            "limit": limit,
        }
        if search is not None:
            body["search"] = search
        if filter is not None:
            body["filter"] = dict(filter)
        if sort is not None:
            body["sort"] = sort
        if order is not None:
            body["order"] = order
        if offset is not None:
            body["offset"] = offset
        if cursor is not None:
            body["cursor"] = cursor
        if include_memory is not None:
            body["include_memory"] = include_memory
        if columns is not None:
            body["columns"] = list(columns)
        body.update(_strip_none(extra))

        return cast(
            CompanyQueryResponse,
            self._client.request("POST", "/companies/query", json_body=body),
        )

    def delete(self, company_ids: IdInput) -> JSONObject:
        """Delete one or more companies by ID via ``POST /companies/delete``."""
        ids = _normalize_ids(company_ids, "company_ids")
        body = {"selection": {"mode": "ids", "ids": ids}}
        return cast(JSONObject, self._client.request("POST", "/companies/delete", json_body=body))
