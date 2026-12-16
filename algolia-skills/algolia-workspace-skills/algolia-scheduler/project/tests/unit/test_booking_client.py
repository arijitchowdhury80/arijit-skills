"""
tests/unit/test_booking_client.py: unit tests for the stdlib booking_client.

Runs against a local threading.HTTPServer stub, not the real booking
service, so these tests have zero external dependencies and no network
access. See tests/integration for the real-service proof.
"""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from booking_client import (
    BookingServiceConflict,
    BookingServiceUnauthorized,
    create_booking,
    create_organizer,
)

GOOD_TOKEN = "good-admin-token"


class _StubHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # noqa: D401 - silence stub server logging in test output
        pass

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8")) if raw else {}

    def _respond(self, status: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):  # noqa: N802 - required method name from BaseHTTPRequestHandler
        auth = self.headers.get("Authorization", "")
        if auth != f"Bearer {GOOD_TOKEN}":
            self._respond(401, {"detail": "invalid admin token"})
            return

        body = self._read_json()

        if self.path == "/api/organizers":
            self._respond(200, {"organizer_id": "org-123"})
            return

        if self.path == "/api/bookings":
            if body.get("organizer_id") == "conflict-org":
                self._respond(409, {"detail": "booking already exists for this thread"})
                return
            if body.get("organizer_id") == "missing-org":
                self._respond(404, {"detail": "organizer not found"})
                return
            links = {email: f"https://book.example.com/b/tok-{i}" for i, email in enumerate(body.get("invitees", []))}
            self._respond(200, {"booking_id": "booking-abc", "links": links})
            return

        self._respond(404, {"detail": "not found"})


@pytest.fixture()
def stub_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _StubHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        yield base_url
    finally:
        server.shutdown()
        thread.join(timeout=5)


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_create_organizer_happy_path(stub_server):
    organizer_id = create_organizer(
        stub_server, GOOD_TOKEN,
        email="organizer@example.com",
        refresh_token="rt-abc",
        client_id="client-id",
        client_secret="client-secret",
    )
    assert organizer_id == "org-123"


def test_create_booking_happy_path_returns_booking_id_and_links(stub_server):
    result = create_booking(
        stub_server, GOOD_TOKEN,
        organizer_id="org-123",
        title="Intro call",
        duration_minutes=30,
        mode="one_on_one",
        slots=[{"start_utc": "2026-08-24T13:00:00Z", "end_utc": "2026-08-24T13:30:00Z"}],
        invitees=["alice@example.com"],
    )
    assert result["booking_id"] == "booking-abc"
    assert result["links"]["alice@example.com"].startswith("https://book.example.com/b/")


# ---------------------------------------------------------------------------
# Error mapping
# ---------------------------------------------------------------------------

def test_create_booking_raises_unauthorized_on_bad_admin_token(stub_server):
    with pytest.raises(BookingServiceUnauthorized):
        create_booking(
            stub_server, "wrong-token",
            organizer_id="org-123",
            title="Intro call",
            duration_minutes=30,
            mode="one_on_one",
            slots=[{"start_utc": "2026-08-24T13:00:00Z", "end_utc": "2026-08-24T13:30:00Z"}],
            invitees=["alice@example.com"],
        )


def test_create_organizer_raises_unauthorized_on_bad_admin_token(stub_server):
    with pytest.raises(BookingServiceUnauthorized):
        create_organizer(
            stub_server, "wrong-token",
            email="organizer@example.com",
            refresh_token="rt-abc",
            client_id="client-id",
            client_secret="client-secret",
        )


def test_create_booking_raises_conflict_on_409(stub_server):
    with pytest.raises(BookingServiceConflict):
        create_booking(
            stub_server, GOOD_TOKEN,
            organizer_id="conflict-org",
            title="Intro call",
            duration_minutes=30,
            mode="one_on_one",
            slots=[{"start_utc": "2026-08-24T13:00:00Z", "end_utc": "2026-08-24T13:30:00Z"}],
            invitees=["alice@example.com"],
        )
