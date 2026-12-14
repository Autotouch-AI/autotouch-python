# Autotouch Python SDK

Official Python SDK for [Autotouch AI](https://www.autotouch.ai).

Autotouch is the AI-first sales engagement platform for growing sales teams. AI agents research accounts, find verified emails and mobiles, build sequences and queue parallel-dialer calls. Reps approve every email and message before it goes out, and have the conversations.

- **Zero external runtime dependencies** — built on the Python standard library for fast, conflict-free installs.
- **Typed** — includes PEP 561 `py.typed` metadata and type annotations throughout.
- **Python 3.9+** supported.

## Installation

```bash
pip install autotouch
```

## Authentication

Generate a scoped Developer API Key in Autotouch (**Settings → Developer API Keys**; see the [API quickstart](https://www.autotouch.ai/docs/api/quickstart) for required scopes such as `leads:read`, `leads:write`, `companies:read`, and `companies:write`).

Set `AUTOTOUCH_API_KEY` in your environment, or pass `api_key` directly to `AutotouchClient`:

```bash
export AUTOTOUCH_API_KEY="your-api-key"
```

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    auth = client.auth.check()
    print(auth["email"], auth["granted_scopes"])
```

You can also pass `api_key`, `base_url`, and `timeout` explicitly:

```python
client = AutotouchClient(
    api_key="your-api-key",
    base_url="https://app.autotouch.ai/api",
    timeout=30.0,
)
```

## Quickstart

### Leads

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    # Create a lead
    lead = client.leads.create(
        email="alex@acme.com",
        first_name="Alex",
        last_name="Rivera",
        title="VP of Sales",
        company_name="Acme Corp",
        company_domain="acme.com",
        lead_status="qualified",
    )
    lead_id = lead["id"]

    # Fetch a lead by ID
    fetched = client.leads.get(lead_id)

    # Query leads
    page = client.leads.query(search="acme.com", limit=25)
    for item in page.get("leads", []):
        print(item["id"], item.get("email"))

    # Update a lead
    updated = client.leads.update(lead_id, title="SVP of Sales")

    # Upsert a lead by email (updates if an exact match exists, creates otherwise)
    upserted = client.leads.upsert_by_email(
        "alex@acme.com",
        title="CRO",
        company_name="Acme Corp",
    )

    # Delete one or more leads
    client.leads.delete(lead_id)
    # Or delete in batch:
    # client.leads.delete([lead_id_1, lead_id_2])
```

### Companies

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    # Create a company
    company = client.companies.create(
        name="Acme Corp",
        domain="acme.com",
        industry="Software",
        employee_count=120,
        city="New York",
        country="United States",
    )
    company_id = company["id"]

    # Fetch a company by ID
    fetched = client.companies.get(company_id)

    # Query companies
    page = client.companies.query(search="acme.com", qualified_only=False, limit=25)
    for item in page.get("companies", []):
        print(item["id"], item.get("name"))

    # Update a company
    updated = client.companies.update(company_id, industry="B2B SaaS")

    # Delete one or more companies
    client.companies.delete(company_id)
```

### Error Handling

```python
from autotouch import (
    AutotouchAPIError,
    AutotouchAuthError,
    AutotouchClient,
    AutotouchError,
)

with AutotouchClient() as client:
    try:
        client.auth.check()
    except AutotouchAuthError as exc:
        # HTTP 401 — invalid, expired, or revoked API key
        print(f"Authentication failed ({exc.status_code}): {exc.message}")
    except AutotouchAPIError as exc:
        # Any other HTTP 4xx/5xx API error
        print(f"API error ({exc.status_code}): {exc.message}")
    except AutotouchError as exc:
        # Configuration or network error
        print(f"Client error: {exc}")
```

## API Reference

| Method | HTTP Endpoint | Description |
| --- | --- | --- |
| `client.auth.check()` | `GET /auth/check` | Verify credentials and inspect granted scopes |
| `client.leads.create(...)` | `POST /leads/` | Create a lead |
| `client.leads.get(lead_id)` | `GET /leads/{lead_id}` | Retrieve a lead by ID |
| `client.leads.update(lead_id, ...)` | `PUT /leads/{lead_id}` | Update a lead's fields |
| `client.leads.query(...)` | `POST /leads/query` | Search, filter, and paginate leads |
| `client.leads.upsert_by_email(email, ...)` | `POST /leads/query` + `PUT`/`POST` | Update matching lead by email or create a new lead |
| `client.leads.delete(lead_ids)` | `POST /leads/delete` | Delete one or more leads by ID |
| `client.companies.create(...)` | `POST /companies/` | Create a company |
| `client.companies.get(company_id)` | `GET /companies/{company_id}` | Retrieve a company by ID |
| `client.companies.update(company_id, ...)` | `PATCH /companies/{company_id}` | Update a company's fields |
| `client.companies.query(...)` | `POST /companies/query` | Search, filter, and paginate companies |
| `client.companies.delete(company_ids)` | `POST /companies/delete` | Delete one or more companies by ID |

## Related Resources

- [Autotouch AI](https://www.autotouch.ai)
- [REST API Quickstart](https://www.autotouch.ai/docs/api/quickstart)
- [Autotouch CLI (`pipx install autotouch-cli`)](https://www.autotouch.ai/docs/api/cli)
- [Connect ChatGPT, Claude & MCP Clients](https://www.autotouch.ai/docs/api/connect-chatgpt-claude)
- [Integrations](https://www.autotouch.ai/integrations)

## License

MIT — see [LICENSE](LICENSE).
