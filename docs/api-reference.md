# API Reference

Complete reference for the `autotouch` Python package. For underlying HTTP endpoint details and schemas, see the [Autotouch Documentation](https://www.autotouch.ai/docs) and [Autotouch AI](https://www.autotouch.ai).

## Endpoint Overview

| Method | HTTP Endpoint | Description |
| --- | --- | --- |
| `client.auth.check()` | `GET /auth/check` | Verify credentials and inspect granted scopes |
| `client.leads.create(...)` | `POST /leads/` | Create a new lead |
| `client.leads.get(lead_id)` | `GET /leads/{lead_id}` | Retrieve a single lead by ID |
| `client.leads.update(lead_id, ...)` | `PUT /leads/{lead_id}` | Update a lead's standard fields |
| `client.leads.query(...)` | `POST /leads/query` | Search, filter, sort, and paginate leads |
| `client.leads.upsert_by_email(email, ...)` | `POST /leads/query` + `PUT`/`POST` | Update matching lead by email or create a new lead |
| `client.leads.delete(lead_ids)` | `POST /leads/delete` | Delete one or more leads by ID |
| `client.companies.create(...)` | `POST /companies/` | Create a new company |
| `client.companies.get(company_id)` | `GET /companies/{company_id}` | Retrieve a single company by ID |
| `client.companies.update(company_id, ...)` | `PATCH /companies/{company_id}` | Update mutable company fields |
| `client.companies.query(...)` | `POST /companies/query` | Search, filter, sort, and paginate companies |
| `client.companies.delete(company_ids)` | `POST /companies/delete` | Delete one or more companies by ID |

---

## `AutotouchClient`

```python
from autotouch import AutotouchClient, DEFAULT_BASE_URL, DEFAULT_TIMEOUT
```

### `__init__`

```python
AutotouchClient(
    api_key: Optional[str] = None,
    *,
    base_url: Optional[str] = None,
    timeout: float = DEFAULT_TIMEOUT,
    user_agent: Optional[str] = None,
    opener: Optional[urllib.request.OpenerDirector] = None,
)
```

Attributes exposed on an instance:

- `client.auth` (`AuthResource`): Authentication endpoints.
- `client.leads` (`LeadsResource`): Lead management endpoints.
- `client.companies` (`CompaniesResource`): Company management endpoints.
- `client.base_url` (`str`): Resolved API base URL without trailing slash.
- `client.timeout` (`float`): Socket timeout in seconds.
- `client.user_agent` (`str`): `User-Agent` header sent on requests.

### `request`

```python
client.request(
    method: str,
    path: str,
    *,
    json_body: Any = None,
    params: Optional[Mapping[str, Any]] = None,
    headers: Optional[Mapping[str, str]] = None,
) -> Any
```

Low-level helper to send an authenticated request to any [Autotouch REST API](https://www.autotouch.ai/docs/api/quickstart) path. Automatically injects `Authorization: Bearer <api_key>`, `Accept: application/json`, and `User-Agent`.

### `close`

```python
client.close() -> None
```

Marks the client closed. Also invoked automatically on exiting a `with AutotouchClient() as client:` block.

---

## `AuthResource` (`client.auth`)

### `client.auth.check()`

```python
client.auth.check() -> AuthCheckResponse
```

Calls `GET /auth/check` and returns an `AuthCheckResponse` dictionary containing `ok`, `auth_type`, `user_id`, `email`, `organization_id`, `api_key_id`, `api_key_name`, `granted_scopes`, and `missing_sales_scopes`.

---

## `LeadsResource` (`client.leads`)

### `client.leads.create(...)`

```python
client.leads.create(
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
) -> JSONObject
```

Creates a new lead via `POST /leads/`. Any `None` values are omitted from the JSON payload. Additional keyword arguments in `**extra` are forwarded directly.

### `client.leads.get(lead_id)`

```python
client.leads.get(lead_id: str) -> JSONObject
```

Fetches a single lead by ID via `GET /leads/{lead_id}`. Raises `ValueError` if `lead_id` is empty.

### `client.leads.update(lead_id, ...)`

```python
client.leads.update(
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
) -> JSONObject
```

Updates standard fields on an existing lead via `PUT /leads/{lead_id}`.

### `client.leads.query(...)`

```python
client.leads.query(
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
) -> LeadQueryResponse
```

Queries leads via `POST /leads/query`. `limit` must be at least `1`. Returns a `LeadQueryResponse` with `leads`, `next_cursor`, `has_more`, and optional `total_count`.

### `client.leads.upsert_by_email(email, ...)`

```python
client.leads.upsert_by_email(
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
) -> JSONObject
```

Searches for an exact, case-insensitive email match across `email` and `email_addresses`. If a match exists, updates writable standard fields via `PUT /leads/{lead_id}` (or returns the existing lead if no writable fields were passed); otherwise creates a new lead via `POST /leads/`.

### `client.leads.delete(lead_ids)`

```python
client.leads.delete(lead_ids: Union[str, Sequence[str]]) -> JSONObject
```

Deletes one lead ID or a sequence of lead IDs via `POST /leads/delete`.

---

## `CompaniesResource` (`client.companies`)

### `client.companies.create(...)`

```python
client.companies.create(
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
) -> JSONObject
```

Creates a new company via `POST /companies/`. `employee_count` is serialized as a string automatically when provided as an `int`.

### `client.companies.get(company_id)`

```python
client.companies.get(company_id: str) -> JSONObject
```

Retrieves a single company by ID via `GET /companies/{company_id}`.

### `client.companies.update(company_id, ...)`

```python
client.companies.update(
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
) -> JSONObject
```

Updates mutable company fields via `PATCH /companies/{company_id}`.

### `client.companies.query(...)`

```python
client.companies.query(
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
) -> CompanyQueryResponse
```

Queries companies via `POST /companies/query`. `limit` must be at least `1`. Returns a `CompanyQueryResponse` with `companies`, `next_cursor`, `has_more`, and optional `total_count`.

### `client.companies.delete(company_ids)`

```python
client.companies.delete(company_ids: Union[str, Sequence[str]]) -> JSONObject
```

Deletes one company ID or a sequence of company IDs via `POST /companies/delete`.

---

## Type Aliases (`autotouch.types`)

- `JSONObject`: `Dict[str, Any]`
- `JSONValue`: `Union[None, bool, int, float, str, List[Any], Dict[str, Any]]`
- `FilterDescriptor`: `Mapping[str, Any]`
- `SortSpec`: `Mapping[str, Any]`
- `SortOrder`: `Literal["asc", "desc"]`
- `LeadStatus`: `Literal["new", "qualified", "contacting", "converted", "customer", "unqualified", "bad_data", "nurture", "do_not_contact"]`
- `IdInput`: `Union[str, Sequence[str]]`
- `AuthCheckResponse`, `LeadQueryResponse`, `CompanyQueryResponse`: `TypedDict` classes (`total=False`).
