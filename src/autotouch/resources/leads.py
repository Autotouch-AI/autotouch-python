"""Leads resource for the Autotouch Python SDK."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, Mapping, Optional, Sequence, cast
from urllib.parse import quote

from ..types import FilterDescriptor, IdInput, JSONObject, LeadQueryResponse, SortSpec

if TYPE_CHECKING:
    from ..client import AutotouchClient


def _normalize_id(value: str, label: str) -> str:
    cleaned = str(value).strip() if value is not None else ""
    if not cleaned:
        raise ValueError(f"{label} must be a non-empty string.")
    return cleaned


def _normalize_ids(values: IdInput, label: str) -> List[str]:
    if isinstance(values, str):
        raw_ids: Sequence[str] = [values]
    else:
        raw_ids = list(values)

    ids = [str(item).strip() for item in raw_ids if item is not None and str(item).strip()]
    if not ids:
        raise ValueError(f"{label} must contain at least one non-empty ID.")
    return ids


def _strip_none(payload: Mapping[str, Any]) -> JSONObject:
    return {key: value for key, value in payload.items() if value is not None}


def _lead_matches_email(lead: Mapping[str, Any], target_email_lower: str) -> bool:
    primary = lead.get("email")
    if isinstance(primary, str) and primary.strip().lower() == target_email_lower:
        return True

    email_addresses = lead.get("email_addresses")
    if isinstance(email_addresses, list):
        for entry in email_addresses:
            if isinstance(entry, str):
                if entry.strip().lower() == target_email_lower:
                    return True
            elif isinstance(entry, Mapping):
                for field in ("email", "address", "value"):
                    candidate = entry.get(field)
                    if isinstance(candidate, str) and candidate.strip().lower() == target_email_lower:
                        return True
    return False


class LeadsResource:
    """Endpoints for creating, querying, updating, upserting, and deleting leads."""

    def __init__(self, client: AutotouchClient) -> None:
        self._client = client

    def create(
        self,
        *,
        email: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        title: Optional[str] = None,
        company_name: Optional[str] = None,
        company_domain: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        phone_number: Optional[str] = None,
        primary_phone: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        location: Optional[str] = None,
        lead_status: Optional[str] = None,
        notes: Optional[str] = None,
        custom_fields: Optional[Mapping[str, Any]] = None,
        **extra: Any,
    ) -> JSONObject:
        """Create a new lead via ``POST /leads/``."""
        body: Dict[str, Any] = _strip_none(
            {
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "title": title,
                "company_name": company_name,
                "company_domain": company_domain,
                "linkedin_url": linkedin_url,
                "phone_number": phone_number,
                "primary_phone": primary_phone,
                "city": city,
                "state": state,
                "country": country,
                "location": location,
                "lead_status": lead_status,
                "notes": notes,
                "custom_fields": dict(custom_fields) if custom_fields is not None else None,
            }
        )
        body.update(_strip_none(extra))
        return cast(JSONObject, self._client.request("POST", "/leads/", json_body=body))

    def get(self, lead_id: str) -> JSONObject:
        """Fetch a single lead by ID via ``GET /leads/{lead_id}``."""
        normalized_id = _normalize_id(lead_id, "lead_id")
        path = f"/leads/{quote(normalized_id, safe='')}"
        return cast(JSONObject, self._client.request("GET", path))

    def update(
        self,
        lead_id: str,
        *,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        title: Optional[str] = None,
        company_name: Optional[str] = None,
        company_domain: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        location: Optional[str] = None,
        lead_status: Optional[str] = None,
        notes: Optional[str] = None,
        **extra: Any,
    ) -> JSONObject:
        """Update an existing lead's standard fields by ID via ``PUT /leads/{lead_id}``."""
        normalized_id = _normalize_id(lead_id, "lead_id")
        body: Dict[str, Any] = _strip_none(
            {
                "first_name": first_name,
                "last_name": last_name,
                "title": title,
                "company_name": company_name,
                "company_domain": company_domain,
                "linkedin_url": linkedin_url,
                "city": city,
                "state": state,
                "country": country,
                "location": location,
                "lead_status": lead_status,
                "notes": notes,
            }
        )
        body.update(_strip_none(extra))
        path = f"/leads/{quote(normalized_id, safe='')}"
        return cast(JSONObject, self._client.request("PUT", path, json_body=body))

    def query(
        self,
        *,
        search: Optional[str] = None,
        filter: Optional[FilterDescriptor] = None,
        sort: Optional[Sequence[SortSpec]] = None,
        limit: int = 25,
        cursor: Optional[str] = None,
        include_count: Optional[bool] = None,
        include_research_data: Optional[bool] = None,
        visible_columns: Optional[Sequence[str]] = None,
        **extra: Any,
    ) -> LeadQueryResponse:
        """Query leads via ``POST /leads/query``."""
        if limit < 1:
            raise ValueError("limit must be at least 1.")

        pagination: Dict[str, Any] = {"limit": limit}
        if cursor is not None:
            pagination["cursor"] = cursor

        body: Dict[str, Any] = {"pagination": pagination}
        if search is not None:
            body["search"] = search
        if filter is not None:
            body["filter"] = dict(filter)
        if sort is not None:
            body["sort"] = [dict(spec) for spec in sort]
        if include_count is not None:
            body["include_count"] = include_count
        if include_research_data is not None:
            body["include_research_data"] = include_research_data
        if visible_columns is not None:
            body["visible_columns"] = list(visible_columns)
        body.update(_strip_none(extra))

        return cast(LeadQueryResponse, self._client.request("POST", "/leads/query", json_body=body))

    def upsert_by_email(
        self,
        email: str,
        *,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        title: Optional[str] = None,
        company_name: Optional[str] = None,
        company_domain: Optional[str] = None,
        linkedin_url: Optional[str] = None,
        phone_number: Optional[str] = None,
        primary_phone: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        country: Optional[str] = None,
        location: Optional[str] = None,
        lead_status: Optional[str] = None,
        notes: Optional[str] = None,
        custom_fields: Optional[Mapping[str, Any]] = None,
        **extra: Any,
    ) -> JSONObject:
        """Find a lead by exact email match and update it, or create a new lead.

        Matching is case-insensitive against the lead's primary ``email`` and
        ``email_addresses`` fields. When an existing lead is matched, writable
        standard fields are updated via ``PUT /leads/{lead_id}``.
        """
        normalized_email = _normalize_id(email, "email")
        target_lower = normalized_email.lower()

        result = self.query(search=normalized_email, limit=25)
        leads = result.get("leads") if isinstance(result, Mapping) else None

        existing_lead: Optional[JSONObject] = None
        existing_id: Optional[str] = None
        if isinstance(leads, list):
            for lead in leads:
                if isinstance(lead, Mapping) and _lead_matches_email(lead, target_lower):
                    raw_id = lead.get("id") or lead.get("_id")
                    if raw_id:
                        existing_lead = dict(lead)
                        existing_id = str(raw_id)
                        break

        if existing_id is not None:
            update_fields: Dict[str, Any] = _strip_none(
                {
                    "first_name": first_name,
                    "last_name": last_name,
                    "title": title,
                    "company_name": company_name,
                    "company_domain": company_domain,
                    "linkedin_url": linkedin_url,
                    "city": city,
                    "state": state,
                    "country": country,
                    "location": location,
                    "lead_status": lead_status,
                    "notes": notes,
                }
            )
            update_fields.update(_strip_none(extra))
            if update_fields:
                return self.update(existing_id, **update_fields)
            return existing_lead if existing_lead is not None else self.get(existing_id)

        return self.create(
            email=normalized_email,
            first_name=first_name,
            last_name=last_name,
            title=title,
            company_name=company_name,
            company_domain=company_domain,
            linkedin_url=linkedin_url,
            phone_number=phone_number,
            primary_phone=primary_phone,
            city=city,
            state=state,
            country=country,
            location=location,
            lead_status=lead_status,
            notes=notes,
            custom_fields=custom_fields,
            **extra,
        )

    def delete(self, lead_ids: IdInput) -> JSONObject:
        """Delete one or more leads by ID via ``POST /leads/delete``."""
        ids = _normalize_ids(lead_ids, "lead_ids")
        body = {"selection": {"mode": "ids", "ids": ids}}
        return cast(JSONObject, self._client.request("POST", "/leads/delete", json_body=body))
