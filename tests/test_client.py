"""Unit tests for the Autotouch Python SDK."""

from __future__ import annotations

import io
import json
import os
import unittest
import urllib.error
import urllib.request
from email.message import Message
from typing import Any, Callable, List, Optional, Tuple
from unittest import mock

import autotouch
from autotouch import (
    DEFAULT_BASE_URL,
    AutotouchAPIError,
    AutotouchAuthError,
    AutotouchClient,
    AutotouchError,
)


class _FakeResponse:
    def __init__(self, payload: Any, status: int = 200, headers: Optional[dict[str, str]] = None) -> None:
        if payload is None:
            self._raw = b""
        elif isinstance(payload, (bytes, bytearray)):
            self._raw = bytes(payload)
        elif isinstance(payload, str):
            self._raw = payload.encode("utf-8")
        else:
            self._raw = json.dumps(payload).encode("utf-8")
        self.status = status
        self.headers = headers or {"Content-Type": "application/json"}

    def read(self) -> bytes:
        return self._raw

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *args: Any) -> None:
        return None


class _FakeOpener:
    def __init__(self, handler: Callable[[urllib.request.Request, float], Any]) -> None:
        self._handler = handler
        self.calls: List[Tuple[urllib.request.Request, float]] = []

    def open(self, req: urllib.request.Request, timeout: float = 30.0) -> Any:
        self.calls.append((req, timeout))
        return self._handler(req, timeout)


def _http_error(
    url: str,
    code: int,
    body: Any,
    headers: Optional[dict[str, str]] = None,
) -> urllib.error.HTTPError:
    msg = Message()
    for key, value in (headers or {"Content-Type": "application/json"}).items():
        msg[key] = value
    if isinstance(body, (bytes, bytearray)):
        raw = bytes(body)
    elif isinstance(body, str):
        raw = body.encode("utf-8")
    else:
        raw = json.dumps(body).encode("utf-8")
    return urllib.error.HTTPError(url, code, f"HTTP {code}", msg, io.BytesIO(raw))


def _request_json(req: urllib.request.Request) -> Any:
    if req.data is None:
        return None
    return json.loads(req.data.decode("utf-8"))


class ClientConfigTests(unittest.TestCase):
    def test_requires_api_key(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(AutotouchError):
                AutotouchClient()

    def test_reads_api_key_from_env(self) -> None:
        with mock.patch.dict(os.environ, {"AUTOTOUCH_API_KEY": "env-test-key"}, clear=True):
            client = AutotouchClient()
            self.assertEqual(client.base_url, DEFAULT_BASE_URL)
            self.assertNotIn("env-test-key", repr(client))

    def test_explicit_args_override_env(self) -> None:
        with mock.patch.dict(
            os.environ,
            {"AUTOTOUCH_API_KEY": "env-key", "AUTOTOUCH_BASE_URL": "https://env.example/api"},
            clear=True,
        ):
            client = AutotouchClient(
                api_key="explicit-key",
                base_url="https://custom.example/api/",
                timeout=12.5,
            )
            self.assertEqual(client.base_url, "https://custom.example/api")
            self.assertEqual(client.timeout, 12.5)
            self.assertNotIn("explicit-key", repr(client))

    def test_invalid_timeout_rejected(self) -> None:
        with self.assertRaises(ValueError):
            AutotouchClient(api_key="k", timeout=0)
        with self.assertRaises(ValueError):
            AutotouchClient(api_key="k", timeout=-5)
        with self.assertRaises(ValueError):
            AutotouchClient(api_key="k", timeout=True)  # type: ignore[arg-type]

    def test_context_manager_closes_client(self) -> None:
        opener = _FakeOpener(lambda req, timeout: _FakeResponse({"ok": True}))
        with AutotouchClient(api_key="test-key", opener=opener) as client:  # type: ignore[arg-type]
            self.assertEqual(client.auth.check(), {"ok": True})
        with self.assertRaises(AutotouchError):
            client.auth.check()


class AuthAndErrorHandlingTests(unittest.TestCase):
    def test_auth_check_sends_bearer_header_and_user_agent(self) -> None:
        opener = _FakeOpener(
            lambda req, timeout: _FakeResponse(
                {"ok": True, "auth_type": "developer_api_key", "email": "rep@acme.com"}
            )
        )
        client = AutotouchClient(api_key="secret-test-token", timeout=15.0, opener=opener)  # type: ignore[arg-type]
        result = client.auth.check()

        self.assertTrue(result["ok"])
        self.assertEqual(result["email"], "rep@acme.com")
        self.assertEqual(len(opener.calls), 1)

        req, timeout = opener.calls[0]
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.full_url, f"{DEFAULT_BASE_URL}/auth/check")
        self.assertEqual(req.get_header("Authorization"), "Bearer secret-test-token")
        self.assertEqual(req.get_header("Accept"), "application/json")
        self.assertEqual(req.get_header("User-agent"), f"autotouch-python/{autotouch.__version__}")
        self.assertEqual(timeout, 15.0)

    def test_401_raises_auth_error(self) -> None:
        def handler(req: urllib.request.Request, timeout: float) -> Any:
            raise _http_error(req.full_url, 401, {"detail": "Invalid API key"})

        client = AutotouchClient(api_key="bad", opener=_FakeOpener(handler))  # type: ignore[arg-type]
        with self.assertRaises(AutotouchAuthError) as ctx:
            client.auth.check()

        err = ctx.exception
        self.assertIsInstance(err, AutotouchAPIError)
        self.assertIsInstance(err, AutotouchError)
        self.assertEqual(err.status_code, 401)
        self.assertEqual(err.message, "Invalid API key")
        self.assertEqual(err.response_body, {"detail": "Invalid API key"})
        self.assertIn("401", str(err))

    def test_400_structured_detail_dict_formatted(self) -> None:
        def handler(req: urllib.request.Request, timeout: float) -> Any:
            raise _http_error(
                req.full_url,
                400,
                {
                    "detail": {
                        "error": "unknown_or_protected_lead_update_fields",
                        "message": "Generic Lead update only accepts writable standard fields",
                    }
                },
            )

        client = AutotouchClient(api_key="k", opener=_FakeOpener(handler))  # type: ignore[arg-type]
        with self.assertRaises(AutotouchAPIError) as ctx:
            client.leads.update("lead_1", bad_field="x")

        self.assertEqual(ctx.exception.status_code, 400)
        self.assertEqual(
            ctx.exception.message,
            "Generic Lead update only accepts writable standard fields",
        )

    def test_422_validation_detail_list_formatted(self) -> None:
        def handler(req: urllib.request.Request, timeout: float) -> Any:
            raise _http_error(
                req.full_url,
                422,
                {"detail": [{"msg": "field required"}, {"msg": "invalid email"}]},
            )

        client = AutotouchClient(api_key="k", opener=_FakeOpener(handler))  # type: ignore[arg-type]
        with self.assertRaises(AutotouchAPIError) as ctx:
            client.leads.create(email="bad")

        self.assertNotIsInstance(ctx.exception, AutotouchAuthError)
        self.assertEqual(ctx.exception.status_code, 422)
        self.assertEqual(ctx.exception.message, "field required; invalid email")

    def test_500_raises_api_error_with_message_field(self) -> None:
        def handler(req: urllib.request.Request, timeout: float) -> Any:
            raise _http_error(req.full_url, 500, {"message": "Internal failure"})

        client = AutotouchClient(api_key="k", opener=_FakeOpener(handler))  # type: ignore[arg-type]
        with self.assertRaises(AutotouchAPIError) as ctx:
            client.companies.get("comp_1")

        self.assertEqual(ctx.exception.status_code, 500)
        self.assertEqual(ctx.exception.message, "Internal failure")

    def test_network_error_raises_autotouch_error(self) -> None:
        def handler(req: urllib.request.Request, timeout: float) -> Any:
            raise urllib.error.URLError("connection refused")

        client = AutotouchClient(api_key="k", opener=_FakeOpener(handler))  # type: ignore[arg-type]
        with self.assertRaises(AutotouchError) as ctx:
            client.auth.check()
        self.assertIn("Network error", str(ctx.exception))


class LeadsResourceTests(unittest.TestCase):
    def test_create_get_update_query_delete(self) -> None:
        responses = [
            _FakeResponse({"id": "lead_1", "email": "alex@acme.com", "first_name": "Alex"}),
            _FakeResponse({"id": "lead_1", "email": "alex@acme.com", "first_name": "Alex"}),
            _FakeResponse({"id": "lead_1", "email": "alex@acme.com", "title": "CRO"}),
            _FakeResponse({"leads": [{"id": "lead_1", "email": "alex@acme.com"}], "has_more": False}),
            _FakeResponse({"deleted_count": 1}),
            _FakeResponse({"deleted_count": 2}),
        ]
        opener = _FakeOpener(lambda req, timeout: responses.pop(0))
        client = AutotouchClient(api_key="k", opener=opener)  # type: ignore[arg-type]

        created = client.leads.create(
            email="alex@acme.com",
            first_name="Alex",
            last_name="Rivera",
            title=None,
            lead_status="qualified",
        )
        self.assertEqual(created["id"], "lead_1")

        fetched = client.leads.get("lead_1")
        self.assertEqual(fetched["id"], "lead_1")

        updated = client.leads.update("lead_1", title="CRO")
        self.assertEqual(updated["title"], "CRO")

        queried = client.leads.query(
            search="alex@acme.com",
            limit=10,
            cursor="cur_1",
            include_count=True,
        )
        self.assertEqual(len(queried["leads"]), 1)

        deleted_one = client.leads.delete("lead_1")
        self.assertEqual(deleted_one["deleted_count"], 1)

        deleted_many = client.leads.delete(["lead_1", "lead_2"])
        self.assertEqual(deleted_many["deleted_count"], 2)

        create_req = opener.calls[0][0]
        self.assertEqual(create_req.get_method(), "POST")
        self.assertEqual(create_req.full_url, f"{DEFAULT_BASE_URL}/leads/")
        self.assertEqual(
            _request_json(create_req),
            {
                "email": "alex@acme.com",
                "first_name": "Alex",
                "last_name": "Rivera",
                "lead_status": "qualified",
            },
        )

        get_req = opener.calls[1][0]
        self.assertEqual(get_req.get_method(), "GET")
        self.assertEqual(get_req.full_url, f"{DEFAULT_BASE_URL}/leads/lead_1")

        update_req = opener.calls[2][0]
        self.assertEqual(update_req.get_method(), "PUT")
        self.assertEqual(update_req.full_url, f"{DEFAULT_BASE_URL}/leads/lead_1")
        self.assertEqual(_request_json(update_req), {"title": "CRO"})

        query_req = opener.calls[3][0]
        self.assertEqual(query_req.get_method(), "POST")
        self.assertEqual(query_req.full_url, f"{DEFAULT_BASE_URL}/leads/query")
        self.assertEqual(
            _request_json(query_req),
            {
                "pagination": {"limit": 10, "cursor": "cur_1"},
                "search": "alex@acme.com",
                "include_count": True,
            },
        )

        delete_one_req = opener.calls[4][0]
        self.assertEqual(delete_one_req.get_method(), "POST")
        self.assertEqual(delete_one_req.full_url, f"{DEFAULT_BASE_URL}/leads/delete")
        self.assertEqual(
            _request_json(delete_one_req),
            {"selection": {"mode": "ids", "ids": ["lead_1"]}},
        )

        delete_many_req = opener.calls[5][0]
        self.assertEqual(
            _request_json(delete_many_req),
            {"selection": {"mode": "ids", "ids": ["lead_1", "lead_2"]}},
        )

    def test_upsert_by_email_creates_when_no_exact_match(self) -> None:
        responses = [
            _FakeResponse(
                {
                    "leads": [
                        {"id": "other_1", "email": "alex.other@acme.com"},
                    ]
                }
            ),
            _FakeResponse({"id": "new_1", "email": "alex@acme.com", "title": "VP Sales"}),
        ]
        opener = _FakeOpener(lambda req, timeout: responses.pop(0))
        client = AutotouchClient(api_key="k", opener=opener)  # type: ignore[arg-type]

        result = client.leads.upsert_by_email("alex@acme.com", title="VP Sales")
        self.assertEqual(result["id"], "new_1")
        self.assertEqual(len(opener.calls), 2)
        self.assertEqual(opener.calls[0][0].full_url, f"{DEFAULT_BASE_URL}/leads/query")
        self.assertEqual(opener.calls[1][0].get_method(), "POST")
        self.assertEqual(opener.calls[1][0].full_url, f"{DEFAULT_BASE_URL}/leads/")
        self.assertEqual(
            _request_json(opener.calls[1][0]),
            {"email": "alex@acme.com", "title": "VP Sales"},
        )

    def test_upsert_by_email_updates_existing_without_sending_email_channel(self) -> None:
        responses = [
            _FakeResponse(
                {
                    "leads": [
                        {"id": "lead_existing", "email": "Alex@Acme.com"},
                    ]
                }
            ),
            _FakeResponse({"id": "lead_existing", "title": "CRO"}),
        ]
        opener = _FakeOpener(lambda req, timeout: responses.pop(0))
        client = AutotouchClient(api_key="k", opener=opener)  # type: ignore[arg-type]

        result = client.leads.upsert_by_email("alex@acme.com", title="CRO")
        self.assertEqual(result["id"], "lead_existing")
        self.assertEqual(len(opener.calls), 2)
        self.assertEqual(opener.calls[1][0].get_method(), "PUT")
        self.assertEqual(opener.calls[1][0].full_url, f"{DEFAULT_BASE_URL}/leads/lead_existing")
        self.assertEqual(_request_json(opener.calls[1][0]), {"title": "CRO"})

    def test_upsert_by_email_returns_existing_when_no_update_fields_provided(self) -> None:
        responses = [
            _FakeResponse(
                {
                    "leads": [
                        {"id": "lead_existing", "email": "alex@acme.com", "title": "VP Sales"},
                    ]
                }
            ),
        ]
        opener = _FakeOpener(lambda req, timeout: responses.pop(0))
        client = AutotouchClient(api_key="k", opener=opener)  # type: ignore[arg-type]

        result = client.leads.upsert_by_email("alex@acme.com")
        self.assertEqual(result["id"], "lead_existing")
        self.assertEqual(len(opener.calls), 1)

    def test_upsert_by_email_matches_email_addresses_list(self) -> None:
        responses = [
            _FakeResponse(
                {
                    "leads": [
                        {
                            "id": "lead_secondary",
                            "email": "primary@acme.com",
                            "email_addresses": [{"email": "alias@acme.com"}],
                        },
                    ]
                }
            ),
            _FakeResponse({"id": "lead_secondary", "notes": "updated"}),
        ]
        opener = _FakeOpener(lambda req, timeout: responses.pop(0))
        client = AutotouchClient(api_key="k", opener=opener)  # type: ignore[arg-type]

        result = client.leads.upsert_by_email("ALIAS@ACME.COM", notes="updated")
        self.assertEqual(result["id"], "lead_secondary")
        self.assertEqual(opener.calls[1][0].get_method(), "PUT")
        self.assertEqual(opener.calls[1][0].full_url, f"{DEFAULT_BASE_URL}/leads/lead_secondary")
        self.assertEqual(_request_json(opener.calls[1][0]), {"notes": "updated"})

    def test_validation_errors(self) -> None:
        client = AutotouchClient(api_key="k")
        with self.assertRaises(ValueError):
            client.leads.get("   ")
        with self.assertRaises(ValueError):
            client.leads.delete([])
        with self.assertRaises(ValueError):
            client.leads.query(limit=0)
        with self.assertRaises(ValueError):
            client.leads.upsert_by_email("")


class CompaniesResourceTests(unittest.TestCase):
    def test_create_get_update_query_delete(self) -> None:
        responses = [
            _FakeResponse({"id": "comp_1", "created": True, "name": "Acme Corp"}),
            _FakeResponse({"id": "comp_1", "name": "Acme Corp", "domain": "acme.com"}),
            _FakeResponse({"id": "comp_1", "name": "Acme Corp", "industry": "B2B SaaS"}),
            _FakeResponse({"companies": [{"id": "comp_1", "name": "Acme Corp"}], "has_more": False}),
            _FakeResponse({"success": True, "status": "queued", "queued_count": 1}),
        ]
        opener = _FakeOpener(lambda req, timeout: responses.pop(0))
        client = AutotouchClient(api_key="k", opener=opener)  # type: ignore[arg-type]

        created = client.companies.create(
            name="Acme Corp",
            domain="acme.com",
            industry="Software",
            employee_count=120,
            city="New York",
        )
        self.assertEqual(created["id"], "comp_1")

        fetched = client.companies.get("comp_1")
        self.assertEqual(fetched["domain"], "acme.com")

        updated = client.companies.update("comp_1", industry="B2B SaaS")
        self.assertEqual(updated["industry"], "B2B SaaS")

        queried = client.companies.query(
            search="acme.com",
            qualified_only=True,
            sort="name",
            order="desc",
            limit=15,
        )
        self.assertEqual(len(queried["companies"]), 1)

        deleted = client.companies.delete("comp_1")
        self.assertTrue(deleted["success"])

        create_req = opener.calls[0][0]
        self.assertEqual(create_req.get_method(), "POST")
        self.assertEqual(create_req.full_url, f"{DEFAULT_BASE_URL}/companies/")
        self.assertEqual(
            _request_json(create_req),
            {
                "name": "Acme Corp",
                "domain": "acme.com",
                "industry": "Software",
                "employee_count": "120",
                "city": "New York",
            },
        )

        get_req = opener.calls[1][0]
        self.assertEqual(get_req.get_method(), "GET")
        self.assertEqual(get_req.full_url, f"{DEFAULT_BASE_URL}/companies/comp_1")

        update_req = opener.calls[2][0]
        self.assertEqual(update_req.get_method(), "PATCH")
        self.assertEqual(update_req.full_url, f"{DEFAULT_BASE_URL}/companies/comp_1")
        self.assertEqual(_request_json(update_req), {"industry": "B2B SaaS"})

        query_req = opener.calls[3][0]
        self.assertEqual(query_req.get_method(), "POST")
        self.assertEqual(query_req.full_url, f"{DEFAULT_BASE_URL}/companies/query")
        self.assertEqual(
            _request_json(query_req),
            {
                "qualified_only": True,
                "limit": 15,
                "search": "acme.com",
                "sort": "name",
                "order": "desc",
            },
        )

        delete_req = opener.calls[4][0]
        self.assertEqual(delete_req.get_method(), "POST")
        self.assertEqual(delete_req.full_url, f"{DEFAULT_BASE_URL}/companies/delete")
        self.assertEqual(
            _request_json(delete_req),
            {"selection": {"mode": "ids", "ids": ["comp_1"]}},
        )

    def test_validation_errors(self) -> None:
        client = AutotouchClient(api_key="k")
        with self.assertRaises(ValueError):
            client.companies.get("")
        with self.assertRaises(ValueError):
            client.companies.delete(["", "  "])
        with self.assertRaises(ValueError):
            client.companies.query(limit=0)


if __name__ == "__main__":
    unittest.main()
