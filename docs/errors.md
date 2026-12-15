# Error Handling

The [Autotouch AI](https://www.autotouch.ai) Python SDK defines a compact, predictable exception hierarchy rooted at `AutotouchError`.

## Exception Hierarchy

```text
Exception
└── AutotouchError
    └── AutotouchAPIError
        └── AutotouchAuthError
```

- **`AutotouchError`**: Base exception for configuration errors (such as missing API key or using a closed client) and transport/network failures (`URLError`, `TimeoutError`, `OSError`).
- **`AutotouchAPIError`**: Raised on any non-2xx HTTP status returned by the API. Exposes:
  - `exc.status_code` (`int`): HTTP status code (e.g., `400`, `403`, `404`, `422`, `429`, `500`).
  - `exc.message` (`str`): Human-readable message extracted from the API error payload.
  - `exc.response_body` (`Any`): Decoded JSON or raw text response body.
  - `exc.headers` (`Dict[str, str]`): HTTP response headers.
- **`AutotouchAuthError`**: Subclass of `AutotouchAPIError` raised specifically for HTTP `401 Unauthorized` (invalid, expired, or revoked API key).

## Example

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
        # Any other HTTP 4xx/5xx error (403 scope missing, 404 not found, 429 rate limit, etc.)
        print(f"API error ({exc.status_code}): {exc.message}")
        print("Response body:", exc.response_body)
    except AutotouchError as exc:
        # Missing configuration or network failure
        print(f"Client error: {exc}")
```

For full status code and rate-limit guidance, refer to the [Autotouch Docs](https://www.autotouch.ai/docs).
