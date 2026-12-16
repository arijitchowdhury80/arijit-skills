"""
booking_client.py: stdlib-only HTTP client for the booking service.

Wraps the two admin endpoints the booking service actually exposes today
(see booking-service/app/main.py):

  POST /api/organizers: register an organizer's encrypted OAuth credentials
  POST /api/bookings: create a booking, mint per-invitee signed links

No third-party dependencies (the scheduler project has none today). Uses
only `urllib.request` / `urllib.error` from the standard library so this
module works anywhere Python 3.10+ runs, with no extra install step.

The service does not expose a JSON grid/tally endpoint; the organizer-facing
tally lives at GET /o/{token} as a rendered HTML page (see main.py's
organizer_grid route). This client does not wrap that route because it is
not a JSON API; the scheduler skill fetches or links to it directly.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Literal, Optional


class BookingClientError(Exception):
    """Base class for every error this client raises."""


class BookingServiceUnauthorized(BookingClientError):
    """401: the admin token was missing or wrong."""


class BookingServiceForbidden(BookingClientError):
    """403: the request was rejected on authorization grounds."""


class BookingServiceConflict(BookingClientError):
    """409: the request conflicts with existing server state."""


class BookingServiceNotFound(BookingClientError):
    """404: the referenced resource (e.g. organizer_id) does not exist."""


class BookingServiceRateLimited(BookingClientError):
    """429: caller hit the per-IP or per-organizer rate limit. Retry later."""


class BookingServiceError(BookingClientError):
    """Any other non-2xx response, or a transport-level failure."""


@dataclass
class Slot:
    start_utc: str
    end_utc: str


def _post(url: str, admin_token: str, body: dict, timeout: float = 15.0) -> dict:
    data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {admin_token}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = _read_error_detail(exc)
        message = f"{url} -> HTTP {exc.code}: {detail}"
        if exc.code == 401:
            raise BookingServiceUnauthorized(message) from exc
        if exc.code == 403:
            raise BookingServiceForbidden(message) from exc
        if exc.code == 404:
            raise BookingServiceNotFound(message) from exc
        if exc.code == 409:
            raise BookingServiceConflict(message) from exc
        if exc.code == 429:
            raise BookingServiceRateLimited(message) from exc
        raise BookingServiceError(message) from exc
    except urllib.error.URLError as exc:
        raise BookingServiceError(f"{url} -> connection failed: {exc}") from exc


def _read_error_detail(exc: urllib.error.HTTPError) -> str:
    try:
        body = exc.read().decode("utf-8")
    except Exception:  # noqa: BLE001 - error detail extraction must never raise
        return "<no body>"
    try:
        parsed = json.loads(body)
        return str(parsed.get("detail", body))
    except json.JSONDecodeError:
        return body


def create_organizer(
    base_url: str,
    admin_token: str,
    email: str,
    refresh_token: str,
    client_id: str,
    client_secret: str,
) -> str:
    """Register an organizer's OAuth credentials. Returns the organizer_id.

    Mirrors booking-service/scripts/register_organizer.py's POST body. The
    refresh token is only ever held in memory for the duration of this call.
    """
    result = _post(
        f"{base_url.rstrip('/')}/api/organizers",
        admin_token,
        {
            "email": email,
            "refresh_token": refresh_token,
            "client_id": client_id,
            "client_secret": client_secret,
        },
    )
    return result["organizer_id"]


def create_booking(
    base_url: str,
    admin_token: str,
    organizer_id: str,
    title: str,
    duration_minutes: int,
    mode: Literal["one_on_one", "group_poll"],
    slots: list[Slot] | list[dict],
    invitees: list[str],
    description: Optional[str] = None,
) -> dict:
    """Create a booking and mint one signed link per invitee.

    `slots` accepts either `Slot` dataclass instances or plain
    {"start_utc": ..., "end_utc": ...} dicts (the shape find_slots.py already
    emits, minus its extra fields, once trimmed down by the caller).

    Returns {"booking_id": str, "links": {invitee_email: url}}.

    mode:
      "one_on_one": single external invitee, first pick locks the slot.
      "group_poll": multiple invitees vote; organizer finalizes later.
    """
    slot_payload = [
        {"start_utc": s.start_utc, "end_utc": s.end_utc} if isinstance(s, Slot) else
        {"start_utc": s["start_utc"], "end_utc": s["end_utc"]}
        for s in slots
    ]
    body = {
        "organizer_id": organizer_id,
        "title": title,
        "duration_minutes": duration_minutes,
        "mode": mode,
        "slots": slot_payload,
        "invitees": invitees,
    }
    if description is not None:
        body["description"] = description
    return _post(f"{base_url.rstrip('/')}/api/bookings", admin_token, body)
