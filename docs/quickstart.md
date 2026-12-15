# Quickstart

Get started with the official [Autotouch AI](https://www.autotouch.ai) Python SDK in minutes. See also the [REST API Quickstart](https://www.autotouch.ai/docs/api/quickstart) in the [Autotouch Docs](https://www.autotouch.ai/docs).

## 1. Install the Package

```bash
pip install autotouch
```

## 2. Export Your API Key

Generate a scoped Developer API Key in Autotouch (**Settings → Developer API Keys**):

```bash
export AUTOTOUCH_API_KEY="your-api-key"
```

Verify your credentials and granted scopes:

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    auth = client.auth.check()
    print("Authenticated as:", auth.get("email"))
    print("Granted scopes:", auth.get("granted_scopes"))
```

## 3. Work with Leads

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

    # Retrieve a lead by ID
    fetched = client.leads.get(lead_id)

    # Search and paginate leads
    page = client.leads.query(
        search="acme.com",
        limit=25,
        include_count=True,
    )
    for item in page.get("leads", []):
        print(item["id"], item.get("email"))

    # Update lead fields
    updated = client.leads.update(
        lead_id,
        title="SVP of Sales",
        notes="Met at SaaStr",
    )

    # Upsert a lead by exact email match (updates if found, creates otherwise)
    upserted = client.leads.upsert_by_email(
        "alex@acme.com",
        title="CRO",
        company_name="Acme Corp",
    )

    # Delete a single lead or a batch of lead IDs
    client.leads.delete(lead_id)
```

## 4. Work with Companies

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

    # Retrieve a company by ID
    fetched = client.companies.get(company_id)

    # Query companies
    page = client.companies.query(
        search="acme.com",
        qualified_only=False,
        limit=25,
    )
    for item in page.get("companies", []):
        print(item["id"], item.get("name"))

    # Update mutable company fields
    updated = client.companies.update(
        company_id,
        industry="B2B SaaS",
    )

    # Delete one or more companies
    client.companies.delete(company_id)
```

## 5. Cursor Pagination

Both `client.leads.query(...)` and `client.companies.query(...)` return cursor metadata (`next_cursor` and `has_more`):

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    cursor = None
    while True:
        page = client.leads.query(search="acme.com", limit=50, cursor=cursor)
        for lead in page.get("leads", []):
            print(lead["id"], lead.get("email"))
        if not page.get("has_more"):
            break
        cursor = page.get("next_cursor")
```

For additional platform guides and integrations, see [https://www.autotouch.ai/docs](https://www.autotouch.ai/docs).
