# algolia-scheduler (skill)

Meeting scheduling across three flows: direct internal booking, availability proposals for
external or mixed attendees with optional click-to-book links, and confirmation with strict thread
hygiene. See the root `USAGE.md` and `Project Plan/project-plan.md` for the roadmap this completes
(P1 through P3).

See `SKILL.md` in this directory for the full execution flow, and `project/README.md` for the
internals (the Python source, config schema, and tests this skill runs).

## Purpose

- **Flow A, direct internal scheduling:** resolves the owner and named participants against a
  local team directory, fetches free/busy via `gws calendar freebusy query`, ranks mutual slots
  against working hours and preferences, renders them as an ASCII grid, and books with
  `gws calendar events insert`, adding a Google Meet link and sending invites.
- **Flow B, availability proposal:** for external or mixed attendees, computes internal-side
  mutual slots, gates on explicit owner approval before anything external happens, optionally
  creates auto-hold events while the invitee decides, and composes a day-grouped availability
  email (blue date badges, time pills, one timezone/duration line) through the `algolia-workspace-email`
  pipeline. If click-to-book links are wanted, registers a booking with the booking service first.
- **Flow C, confirmation and thread hygiene:** guarantees the customer thread only ever receives
  two service-authored messages (the availability email, one final confirmation); votes, tallies,
  and finalize nudges stay off that thread.

## Key commands

```bash
gws calendar calendarList list --params '{"maxResults": 1}'   # health check, run first
python3 project/src/resolve_contact.py --owner
python3 project/src/resolve_contact.py "Alice" "Bob"
gws calendar freebusy query --json '{ ... }'
echo '<json>' | python3 project/src/find_slots.py
echo '<json>' | python3 project/src/render_options.py --owner ... --owner-tz ...
gws calendar events insert --params '{"calendarId":"primary", ...}' --json '{ ... }'

# Flow B/C additions
echo '<slots_json>' | python3 project/src/render_email_slots.py --tz America/New_York --tz-label ET --duration 30 [--links-json '{...}'] [--text]
python3 -c "import sys; sys.path.insert(0, 'project/src'); from booking_client import create_booking; ..."
gws calendar events insert --json '{"status": "tentative", "transparency": "opaque", ...}'   # auto-hold
gws calendar events patch  --json '{"status": "confirmed", "attendees": [...], ...}'          # resolve a hold
gws calendar events delete --params '{"calendarId": "primary", "eventId": "<hold_id>"}'       # release a hold
```

Every `python3` invocation resolves `project/` relative to `$CLAUDE_PLUGIN_ROOT/skills/algolia-scheduler/`
when that variable is set, and relative to this `SKILL.md`'s own directory otherwise (local
checkout, or running under Codex).

## Config touchpoints

- `~/.config/algolia-workspace/team.json` (required, mode 600, in a mode 700 directory): identity,
  timezone, and team directory. Copy from `project/config/team.json.example`. Exactly one entry
  must have `"owner": true`.
- `project/config/preferences.json`: preferred hours, avoided hours, slot step size, and result
  count. Bundled with the skill.
- `~/.config/gws/.env`: shared with the `algolia-workspace` skill; required for every `gws` call
  here too.
- `~/.config/algolia-workspace/config.json`: `auto_hold` (bool, default false), `booking_service_url`,
  `booking_service_admin_token` for Flow B/C. Any key can be absent; the flow degrades (no holds,
  no click-to-book links) rather than failing.
- `~/.config/algolia-workspace/scheduler-runs/<run_id>.json`: run log recording each auto-hold's
  calendar event id, so a confirmed slot's hold can be converted and the rest deleted.

## Links

- Root `README.md`, `INSTALL.md`, `USAGE.md`, `SECURITY.md`.
- `project/README.md` for the scheduler's internal source layout and test suite.
- `Project Plan/project-plan.md` for the availability/booking roadmap (P1 through P3).
- `../../../booking-service/` for the FastAPI service Flow B/C wire to.
