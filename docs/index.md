# Autotouch Python SDK

Official Python SDK for [**Autotouch AI**](https://www.autotouch.ai) — the AI-first sales engagement platform for growing sales teams.

AI agents research accounts, find verified emails and mobile numbers, build multi-channel sequences, and queue parallel-dialer calls. Reps review and approve every email and message before it goes out, and focus on live conversations.

For full platform guides, API scopes, and workflow tutorials, visit the [**Autotouch Documentation**](https://www.autotouch.ai/docs).

## Highlights

- **Zero external runtime dependencies** — built exclusively on the Python standard library (`urllib.request`, `json`) for fast, conflict-free installs.
- **Full type annotations (PEP 561)** — ships with `py.typed`, `TypedDict` response models, and literal aliases for IDE autocomplete and static type checking.
- **Resource-oriented API** — ergonomic interfaces for `auth`, `leads`, and `companies` with context manager support.
- **Python 3.9–3.14 supported** — verified across every supported Python release.

## Installation

Install the latest release from [PyPI](https://pypi.org/project/autotouch/):

```bash
pip install autotouch
```

## Quick Example

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    auth = client.auth.check()
    print(auth["email"], auth["granted_scopes"])

    lead = client.leads.upsert_by_email(
        "alex@acme.com",
        first_name="Alex",
        last_name="Rivera",
        title="VP of Sales",
        company_name="Acme Corp",
        company_domain="acme.com",
    )
    print("Upserted lead:", lead["id"])
```

## Next Steps

- Follow the [Quickstart Guide](quickstart.md) to create, query, update, upsert, and delete leads and companies.
- Configure scoped API keys in [Authentication & Configuration](authentication.md).
- Browse every method signature and payload field in the [API Reference](api-reference.md).
- Inspect typed exception handling in [Error Handling](errors.md).
- Explore the full [Autotouch AI Platform](https://www.autotouch.ai) and [Autotouch Docs](https://www.autotouch.ai/docs).
