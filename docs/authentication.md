# Authentication & Configuration

All requests to the [Autotouch AI](https://www.autotouch.ai) REST API authenticate via a scoped Bearer token generated in **Settings → Developer API Keys**. Review the required scopes in the [Autotouch API Quickstart](https://www.autotouch.ai/docs/api/quickstart).

## Recommended Scopes

| Scope | Operations Enabled |
| --- | --- |
| `leads:read` | `client.leads.get(...)`, `client.leads.query(...)` |
| `leads:write` | `client.leads.create(...)`, `client.leads.update(...)`, `client.leads.upsert_by_email(...)`, `client.leads.delete(...)` |
| `companies:read` | `client.companies.get(...)`, `client.companies.query(...)` |
| `companies:write` | `client.companies.create(...)`, `client.companies.update(...)`, `client.companies.delete(...)` |

## Environment Variables

`AutotouchClient` reads two optional environment variables when constructor arguments are omitted:

| Variable | Default | Description |
| --- | --- | --- |
| `AUTOTOUCH_API_KEY` | *(required unless `api_key` passed)* | Scoped Developer API Key sent as `Authorization: Bearer <key>` |
| `AUTOTOUCH_BASE_URL` | `https://app.autotouch.ai/api` | Base URL for all REST API requests |

```bash
export AUTOTOUCH_API_KEY="your-api-key"
export AUTOTOUCH_BASE_URL="https://app.autotouch.ai/api"
```

## Explicit Client Configuration

Pass options directly to `AutotouchClient`:

```python
from autotouch import AutotouchClient

client = AutotouchClient(
    api_key="your-api-key",
    base_url="https://app.autotouch.ai/api",
    timeout=30.0,
    user_agent="my-crm-sync/1.0",
)
```

### Constructor Parameters

- **`api_key`** (`Optional[str]`): Developer API key. Falls back to `AUTOTOUCH_API_KEY`. Raises `AutotouchError` if missing or empty.
- **`base_url`** (`Optional[str]`): API base URL. Falls back to `AUTOTOUCH_BASE_URL`, then `DEFAULT_BASE_URL` (`"https://app.autotouch.ai/api"`).
- **`timeout`** (`float`): Per-request socket timeout in seconds. Defaults to `DEFAULT_TIMEOUT` (`30.0`). Must be a positive number.
- **`user_agent`** (`Optional[str]`): Custom `User-Agent` header. Defaults to `autotouch-python/<version>`.
- **`opener`** (`Optional[urllib.request.OpenerDirector]`): Optional custom `urllib` opener for proxies, TLS customization, or unit testing.

## Verifying Credentials

Call `client.auth.check()` to validate your key and inspect granted scopes:

```python
from autotouch import AutotouchClient

with AutotouchClient() as client:
    info = client.auth.check()
    print(info["ok"], info["email"], info["granted_scopes"])
```

## Context Manager Lifecycle

Use `with AutotouchClient() as client:` or call `client.close()` when finished. Sending requests on a closed client raises `AutotouchError`.

See the full [Autotouch Docs](https://www.autotouch.ai/docs) for API key rotation and workspace permissions.
