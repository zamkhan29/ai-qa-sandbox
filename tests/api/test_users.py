import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest


class _UserApiHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        if self.path != "/users":
            self._send_json(404, {"error": "Not found"})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(content_length).decode("utf-8"))

        if not payload.get("name") or not payload.get("email"):
            self._send_json(400, {"error": "name and email are required"})
            return

        expected_token = os.getenv("TEST_API_TOKEN", "test-token")
        if self.headers.get("Authorization") != f"Bearer {expected_token}":
            self._send_json(401, {"error": "Unauthorized"})
            return

        self._send_json(
            201,
            {
                "id": 101,
                "name": payload["name"],
                "email": payload["email"],
                "createdAt": "2026-12-01T23:31:28Z",
            },
        )

    def do_GET(self) -> None:
        self._send_json(404, {"error": "Not found"})

    def log_message(self, format: str, *args: object) -> None:
        pass

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@pytest.fixture
def api_base_url():
    configured_url = os.getenv("API_BASE_URL")
    if configured_url:
        yield configured_url.rstrip("/")
        return

    server = ThreadingHTTPServer(("127.0.0.1", 0), _UserApiHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    thread.join()
    server.server_close()


def _post_json(url: str, payload: dict, token: str | None = None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )

    try:
        with urlopen(request) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        return error.code, json.loads(error.read().decode("utf-8"))


def test_create_user(api_base_url: str) -> None:
    token = os.getenv("TEST_API_TOKEN", "test-token")
    status, body = _post_json(
        f"{api_base_url}/users",
        {"name": "Ada Lovelace", "email": "ada@example.com"},
        token,
    )

    assert status == 201
    assert set(body) >= {"id", "name", "email"}
    assert isinstance(body["id"], int)
    assert isinstance(body["name"], str)
    assert isinstance(body["email"], str)


@pytest.mark.parametrize(
    ("payload", "expected_status"),
    [
        ({"email": "missing-name@example.com"}, 400),
        ({"name": "Unauthorized", "email": "unauthorized@example.com"}, 401),
    ],
)
def test_create_user_rejects_invalid_requests(
    api_base_url: str,
    payload: dict,
    expected_status: int,
) -> None:
    token = "invalid-token" if payload["name"] == "Unauthorized" else None
    status, body = _post_json(f"{api_base_url}/users", payload, token)

    assert status == expected_status
    assert isinstance(body, dict)
    assert isinstance(body.get("error"), str)


def test_get_missing_user_returns_not_found(api_base_url: str) -> None:
    request = Request(f"{api_base_url}/users/999999", method="GET")

    try:
        with urlopen(request) as response:
            status, body = response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        status, body = error.code, json.loads(error.read().decode("utf-8"))

    assert status == 404
    assert isinstance(body, dict)
    assert isinstance(body.get("error"), str)
