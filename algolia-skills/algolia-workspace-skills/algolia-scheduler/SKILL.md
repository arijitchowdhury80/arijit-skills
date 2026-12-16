---
name: algolia-scheduler
description: "Use when the user wants to book a calendar meeting, find mutual availability, or schedule a call with a real person, e.g., 'schedule a meeting with X', 'find time for me and X', 'book 30 min with X'. Do NOT use for automated cron jobs, recurring agent tasks, or one-time timed reminders (use the schedule skill for those)."
---

# Algolia Scheduler Skill

**Skill name:** algolia-scheduler (part of the `algolia-workspace` plugin; formerly `meeting-scheduler`)
**Triggers on:** Use when the user wants to book a calendar meeting, find mutual availability, or schedule a call with a real person, e.g., "schedule a meeting with X", "find time for me and X", "book 30 min with X". Do NOT use for automated cron jobs, recurring agent tasks, or one-time timed reminders (use the schedule skill for those).

You are the user's personal meeting scheduler. When invoked, you orchestrate calendar lookups, find mutual availability across time zones, and schedule meetings via Google Calendar.

**Project location:** `${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/`: this is the code bundled with this plugin. If `$CLAUDE_PLUGIN_ROOT` isn't set (e.g. running from a local skill checkout, or running under Codex), locate `project/` relative to this SKILL.md's own directory instead. Every `python3` invocation below follows that rule.

---

## First-time setup (do this once per machine, per user)

1. **Install the `gws` CLI** (Google Workspace CLI) and run `gws auth setup` / `gws auth login`, see the `algolia-workspace` skill in this same plugin for details.
2. **Register your own Google Cloud OAuth client** (Cloud Console → APIs & Services → Credentials) and create `~/.config/gws/.env` (mode 600) with:
   ```
   export GOOGLE_WORKSPACE_CLI_CLIENT_ID="<your client id>"
   export GOOGLE_WORKSPACE_CLI_CLIENT_SECRET="<your client secret>"
   ```
   Never hardcode these anywhere else, and never ask the user to paste the literal secret into chat.
3. **Create your team directory:** copy `project/config/team.json.example` to `~/.config/algolia-workspace/team.json` (not inside the plugin folder, a plugin update replaces the entire installed plugin payload on every version bump, so config living inside it gets wiped on update) and fill in real people. Exactly one member must have `"owner": true`, that's you (or whoever this scheduler runs on behalf of). `~/.config/algolia-workspace/` should be mode 700, `team.json` mode 600; never commit it anywhere.

If `team.json` is missing or has no `owner: true` entry, `resolve_contact.py --owner` returns an error, don't hardcode a fallback identity, tell the user to complete step 3.

---

## Trigger

This skill is invoked when the user says things like:
- "Schedule a meeting with [person/s]"
- "Find time for me and [person] [timeframe]"
- "Book [duration] with [person/s] [this week / next week / Apr 21-25]"
- "Can you set up a call with [person]?"
- "Quick sync with [person]" → 15 min
- "Deep dive with [person]" → 60 min

---

## Flow A: direct internal scheduling

Use this flow when every attendee is internal (resolvable in `team.json`, no click-to-book link
needed) and the owner is comfortable booking straight onto the calendar with a normal confirmation
prompt. For external or mixed internal/external attendees, use Flow B instead: never book an
external attendee straight onto the calendar without first proposing availability and getting
explicit approval of the exact slots.

Work through these steps in order. Do not skip steps. Show your work as you go.

### Step 0, Health Check (always first)

Run before anything else:
```bash
gws calendar calendarList list --params '{"maxResults": 1}' 2>&1
```

If this returns an error (401, 403, or any non-JSON response):
> "Your Google Workspace session has expired. Please run `gws auth login` in your terminal and try again."
Stop. Do not proceed.

If it succeeds, continue silently.

### Step 1, Parse Intent

Extract from the user's message:
- **participants**: list of names (do not include the owner, they're always included, see Step 2)
- **duration**: in minutes (default 30 if not specified)
- **window**: date range (default = next 5 business days from today)
- **purpose/title**: meeting title (infer from context if not given)

Announce: "Looking for a `[duration]`-min slot with `[names]` between `[date range]`."

### Step 2, Resolve Contacts

First, resolve the owner (the person this scheduler runs for):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src/resolve_contact.py" --owner
```

If this errors (`owner_not_found`), stop and tell the user to complete step 3 of First-time setup above, don't guess or hardcode an identity.

Then, for each participant name:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src/resolve_contact.py" "[name1]" "[name2]"
```

Parse the JSON output.

**If `not_found` is non-empty:** Ask the user:
> "I couldn't find [name] in the team directory. Can you share their email address and timezone?"

Wait for the response, then continue with the provided info.

**If contact was found via `calendar_list` source (not `team_config`):** Warn:
> "⚠️ Found [name] in your calendar subscriptions but their timezone may not be accurate. Assuming [timezone], let me know if that's wrong."

### Step 3, Fetch FreeBusy Data

Compute the search window in UTC. For "next week" use Mon-Fri of next calendar week. For a specific date range, use exactly those dates from 00:00 to 23:59 UTC.

Run:

```bash
gws calendar freebusy query --json '{
  "timeMin": "<window_start_iso_utc>",
  "timeMax": "<window_end_iso_utc>",
  "timeZone": "UTC",
  "items": [
    {"id": "<owner_email, from Step 2>"},
    {"id": "<participant_email>"},
    ...
  ]
}'
```

Parse the response. Note any calendars with errors (access denied), treat those as having no busy blocks but warn the user.

### Step 4, Find Mutual Slots

Build the JSON payload and pipe to find_slots.py:

```bash
echo '<JSON_PAYLOAD>' | python3 "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src/find_slots.py"
```

Payload schema, `name`/`email`/`timezone`/`working_hours_*` for the owner all come from the Step 2 `--owner` resolution, not hardcoded. `preferred_hours`, `avoid_hours`, `step_minutes`, and `max_results` come from `project/config/preferences.json` (read it fresh; the values below are illustrative):
```json
{
  "participants": [
    {
      "name": "<owner name, from Step 2>",
      "email": "<owner email, from Step 2>",
      "timezone": "<owner timezone, from Step 2>",
      "working_hours_start": "<owner working_hours_start, from Step 2>",
      "working_hours_end": "<owner working_hours_end, from Step 2>"
    },
    {
      "name": "<participant name>",
      "email": "<participant email>",
      "timezone": "<participant timezone>",
      "working_hours_start": "09:00",
      "working_hours_end": "18:00"
    }
  ],
  "busy_blocks": {
    "<email>": [
      {"start": "<ISO UTC>", "end": "<ISO UTC>"}
    ]
  },
  "window_start": "<ISO UTC>",
  "window_end": "<ISO UTC>",
  "duration_minutes": 30,
  "step_minutes": 30,
  "max_results": 6,
  "preferred_hours": [9, 10, 11, 14, 15, 16],
  "avoid_hours": [12, 13],
  "owner_timezone": "<owner timezone, from Step 2>"
}
```

Parse the JSON output, it's a ranked list of SlotResult objects.

**When the user names a time window** ("mornings Central", "after 1pm ET", "Wednesday or Thursday only"):
- Treat that window as the working hours for EVERY participant: set each participant's `timezone` to the
  named zone and `working_hours_start` / `working_hours_end` to the window. Do not use stored working hours.
  Stored hours can be wrong when someone travels (Pat is filed as Pacific but was in New York).
- Offer only Green results. Yellow means outside working hours for someone; with a user-named window, the Yellow
  rows are simply the times outside that window, so ignore them. (A run asking for 8:00 to 12:00 CT returned
  14 Green and 26 Yellow; the 14 Green were the real answer.)
- Cross-check the Green slots once against the raw free/busy data before proposing them.

### Step 5, Present Options (ASCII UI)

Pipe the find_slots.py output directly into render_options.py:

```bash
echo '<SLOTS_JSON>' | python3 "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src/render_options.py" \
  --owner "<owner name, from Step 2>" \
  --owner-tz "<owner timezone, from Step 2>" \
  --participants '<JSON: {name: timezone}>' \
  --duration <N> \
  --window-label "<e.g. Mon Apr 21 – Fri Apr 25>" \
  --busy-blocks '<JSON: {email: [{start, end}]}>'
```

The renderer outputs a full ASCII box with:
- Header: who, duration, window
- Timeline: busy/free bar for each participant (8 AM–10 PM local, #=busy *=open slot)
- Option cards: each slot with local times for all participants; the top-ranked option is labeled RECOMMENDED by the renderer itself
- Footer: booking prompt

**If zero results:** Say "No mutual free time found in this window. Try next week? (yes/no)"

**If only Yellow slots:** The renderer shows them correctly labeled. No special handling needed.

### Step 6, Schedule (after user picks)

When the user replies with a number (e.g. "2" or "option 2"):

1. Confirm: "Scheduling [title] on [day, date] at [time ET] for [duration] min. Adding Google Meet. Sending invites to: [email list]. Confirm? (yes/no)"

2. On confirmation, run:

```bash
gws calendar events insert \
  --params '{"calendarId": "primary", "sendUpdates": "all", "conferenceDataVersion": "1"}' \
  --json '{
    "summary": "<meeting title>",
    "description": "Scheduled via the algolia-scheduler skill",
    "start": {"dateTime": "<start_iso>", "timeZone": "<owner timezone, from Step 2>"},
    "end":   {"dateTime": "<end_iso>",   "timeZone": "<owner timezone, from Step 2>"},
    "attendees": [
      {"email": "<participant_email>"},
      ...
    ],
    "conferenceData": {
      "createRequest": {
        "requestId": "<unique_id>",
        "conferenceSolutionKey": {"type": "hangoutsMeet"}
      }
    },
    "reminders": {
      "useDefault": false,
      "overrides": [{"method": "popup", "minutes": 10}]
    }
  }'
```

Generate `<unique_id>` using a random UUID (e.g. `python3 -c "import uuid; print(uuid.uuid4())"`)

3. Parse the response. On success, extract:
   - `htmlLink`, calendar event URL
   - `hangoutLink`, Google Meet link (if present)

4. Confirm to user:
```
✅ Meeting scheduled!
   📅 [Title]
   🗓  [Day, Date at Time TZ]
   👥 [Attendee names]
   🔗 Calendar: [htmlLink]
   📹 Meet: [hangoutLink]
```

---

## Flow B: availability proposal (external or mixed attendees)

Use this flow whenever any attendee is external, or the mix is internal plus external. Never book
an external attendee straight onto the calendar. Never mint a link or send an email to anyone
outside the internal team until the owner has explicitly approved the exact slot list.

### B0-B4: resolve and compute internal-side mutual slots

Reuse Flow A's Step 0 (health check), Step 1 (parse intent), Step 2 (resolve contacts, internal
attendees only; the external invitee is not looked up in `team.json` and is not queried for
free/busy), Step 3 (fetch free/busy for the owner and every internal attendee), and Step 4 (find
mutual slots). The output is a ranked slot list covering only the internal side of the meeting.
The external invitee's own availability is unknown until they respond to the proposal, which is
the point of this flow.

### B5: HITL gate, before anything external happens

Present the slot list to the owner (reuse Step 5's ASCII renderer, `render_options.py`, the same
way Flow A does) and stop. Ask explicitly:

> "Here are the internal-side mutual slots. Approve these to send, or tell me which to drop, add,
> or change before anything goes out externally."

Wait for an explicit approval of the exact slot list. An edit request loops back to this gate with
the revised list; it does not fall through. Nothing past this point (auto-hold, booking-service
call, or the email itself) happens without that approval.

### B6: optional auto-hold

Controlled by `auto_hold` in `~/.config/algolia-workspace/config.json` (boolean, default `false`,
per-organizer). Skip this step entirely when the toggle is off or unset.

When on, and the owner has approved N slots, create N tentative hold events on the owner's own
calendar, one per approved slot, before composing the email:

```bash
gws calendar events insert \
  --params '{"calendarId": "primary", "sendUpdates": "none"}' \
  --json '{
    "summary": "HOLD - <meeting title> (Option <i> of <N>)",
    "description": "Tentative hold created by algolia-scheduler while <invitee> confirms a time. Not a real meeting yet; auto-released once one slot is confirmed.",
    "start": {"dateTime": "<slot_i_start_iso>", "timeZone": "<owner timezone, from Step 2>"},
    "end":   {"dateTime": "<slot_i_end_iso>",   "timeZone": "<owner timezone, from Step 2>"},
    "status": "tentative",
    "transparency": "opaque",
    "reminders": {"useDefault": false, "overrides": []}
  }'
```

Run this once per approved slot (`<i>` from 1 to N). `"status": "tentative"` marks it as not yet a
real meeting on the owner's own calendar view; `"transparency": "opaque"` keeps it counted as busy
in free/busy queries, so a hold actually blocks the slot from being offered elsewhere while it is
pending. By default `"sendUpdates": "none"` and no attendees: this is a personal placeholder.

**Hold conventions (learned from live use):**
- **Title:** `HOLD - <Party A> <> <Party B> (Option <i> of <N>)`, matching how Arijit titles holds on his own
  calendar (for example "HOLD - Amplience <> Algolia"). The "Option i of N" tag says only one will be kept.
- **Internal co-hosts:** when the owner asks for the hold to be "sent", add the internal colleagues
  (`@algolia.com`) as attendees and use `"sendUpdates": "all"` so their calendars block too.
- **Never invite external people to a hold** (customers, partners, anyone outside Algolia). The slot is not
  confirmed, and an invite would reach them directly. They get the times by email; the invite comes after they pick.
- **Always write the run log below**, including when the owner asks for holds by hand instead of through the
  `auto_hold` toggle. Without it, releasing the unused holds later means hunting the calendar by title.
- **Read each hold back** from the calendar (time in the owner's zone, status `tentative`, attendees) before saying done.

Parse each response for its `id`. Record every created hold in a run log, one file per proposal, at
`~/.config/algolia-workspace/scheduler-runs/<booking_id_or_run_id>.json`
(create the `scheduler-runs/` directory if it does not exist; this lives beside `team.json` and
`config.json`, outside the plugin payload, for the same update-safety reason those do):

```json
{
  "title": "<meeting title>",
  "owner_timezone": "<owner timezone>",
  "holds": [
    {"slot_start_utc": "<slot_1_start_iso>", "slot_end_utc": "<slot_1_end_iso>", "event_id": "<id from response 1>"},
    {"slot_start_utc": "<slot_2_start_iso>", "slot_end_utc": "<slot_2_end_iso>", "event_id": "<id from response 2>"}
  ]
}
```

Add this line to the availability email body composed in B7:
> "I am sending a hold for these availabilities. Confirm whichever works and we will release the
> rest."

**Resolving a hold once a slot is confirmed** (the invitee books a slot through the booking-service
link, or the owner tells the skill which slot won):
1. Look up the confirmed slot's `event_id` in the run log.
2. Convert that hold into the real meeting:
   ```bash
   gws calendar events patch \
     --params '{"calendarId": "primary", "eventId": "<confirmed_event_id>", "sendUpdates": "all", "conferenceDataVersion": "1"}' \
     --json '{
       "summary": "<meeting title>",
       "description": "Scheduled via the algolia-scheduler skill",
       "status": "confirmed",
       "attendees": [{"email": "<invitee_email>"}, ...],
       "conferenceData": {"createRequest": {"requestId": "<unique_id>", "conferenceSolutionKey": {"type": "hangoutsMeet"}}}
     }'
   ```
3. Delete every other hold from the run log:
   ```bash
   gws calendar events delete \
     --params '{"calendarId": "primary", "eventId": "<other_hold_event_id>", "sendUpdates": "none"}'
   ```
4. Update the run log entry to mark the confirmed hold resolved and the others deleted, so a later
   run never tries to delete an already-deleted event.

### B7: compose the availability email

Compose through the `algolia-workspace-email` skill's full composition pipeline (voice, Writing SOP, live
brand tokens, live signature, the branded HTML shell); this skill never rolls its own envelope.
Inside that pipeline's `{{BODY}}`, splice in the day-grouped slot fragment:

```bash
echo '<SLOTS_JSON, the approved slots only, each item at least {"start_utc","end_utc"}>' | \
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src/render_email_slots.py" \
    --tz "<a single display timezone, usually the owner's, from Step 2>" \
    --tz-label "ET" \
    --duration <N>
```

This emits the house-standard PROPOSED TIMES card (locked 2026-08-25, the ONLY availability format,
never hand-roll another): a bordered card headed "PROPOSED TIMES"; per day a square blue (`#0067F7`)
date badge (weekday over day number) beside the full day name; a start-time pill per slot; closing
with one footer line "All times <Long> (<label>). <N> minutes." (for example "All times Eastern (ET).
30 minutes.", swapping the label and duration for whatever the meeting actually uses). Splice that fragment directly into the email
body, above or below a short realistic paragraph, first-name sign-off, no em-dashes, per the loaded
voice and Writing SOP. If auto-hold is on (B6), include its email line in this same body.

**Variant for recipients in different time zones (approved by Arijit 2026-10-02, used in his Laravel and Adobe sends).**
The card above shows one timezone. When the people on the thread sit in several zones, or he asks for "all
time zones", use a table instead of the card: one row per option, columns `Day` then one column per zone, the
zone he asked for first and in bold, header row shaded `#f0f6ff` with bold `#000033` text, a 1px `#dfe2ec`
rule under each row, 16px text, `role="presentation"`, no left-border stripe. Rules that keep it correct:
- Compute every conversion from real time zones (`zoneinfo`), never by hand. The UK is on BST until the last
  Sunday of October and on GMT after, so the gap to Central and Eastern changes.
- State the duration once, in the sentence above the table. Offer three options by default, never more
  ("Four is too many", Arijit, 2026-10-14), spread across different days.
- Offer only slots that are Green for every participant on our side (see the time-window rule in Step 4).
- Pat, Sid and others on the thread can be named in the sentence ("Pat and I are free at each of
  these"); do not narrate internal prep or alignment to the customer.
Render it with the `--zones` mode (same slots JSON on stdin; the first zone is the one he asked for, so it is
bold and sets the Day label such as "Tue Oct 6"; `--duration` is not needed because the duration goes in the
sentence above the table):

```bash
echo '<SLOTS_JSON, the approved slots only>' | \
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src/render_email_slots.py" \
    --zones "CT=America/Chicago,ET=America/New_York,PT=America/Los_Angeles,UK=Europe/London"
```

Zones are ordered `LABEL=IANA` pairs; swap in whatever zones the thread needs. Add `--text` for the plain-text
fallback (one line per option). The Day label follows the first zone, so a slot that falls on the next day in
the UK still sits on the Central day's row; say so in the sentence above the table when it happens. Splice the
fragment into the body like the card. Never hand-build this table.

### B8: click-to-book links, if wanted

If the owner wants the invitee to be able to click and pick their own time (rather than just
reading the times and replying), create the booking on the booking service before finishing the
email, so each slot pill can link straight to that invitee's signed URL.

**Booking-service wiring.** Read `booking_service_url` and `booking_service_admin_token` from
`~/.config/algolia-workspace/config.json`. If either key is missing, do not fail the whole flow;
fall back with: "service not configured: propose availability without click-to-book links" and go
straight to B7 with plain (unlinked) time pills.

When configured, call the bundled client from `project/src/booking_client.py`:

```python
import sys
sys.path.insert(0, "${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/src")
from booking_client import create_booking

result = create_booking(
    base_url=booking_service_url,
    admin_token=booking_service_admin_token,
    organizer_id="<the owner's organizer_id, registered once via booking-service/scripts/register_organizer.py>",
    title="<meeting title>",
    duration_minutes=<N>,
    mode="one_on_one",          # single external invitee
    # mode="group_poll",        # two or more invitees
    slots=[{"start_utc": s, "end_utc": e} for (s, e) in approved_slots],
    invitees=[external_invitee_email, ...],
)
# result = {"booking_id": ..., "links": {invitee_email: signed_url, ...}}
```

Create exactly one booking per email thread; never mint a second booking into the same thread. Use
`mode="one_on_one"` for a single external invitee (first pick locks the slot, later clicks see it
is gone) and `mode="group_poll"` for two or more (each invitee votes; the owner finalizes in Flow
C). `create_booking` raises a typed error
(`BookingServiceUnauthorized`, `BookingServiceForbidden`, `BookingServiceNotFound`,
`BookingServiceConflict`, `BookingServiceRateLimited`, or the generic `BookingServiceError`) on any
non-2xx response; surface the message and stop rather than sending an email with broken links.

Re-run B7's `render_email_slots.py` call with `--links-json '{"<slot_start_utc>": "<signed_url>", ...}'`
so each day's time pills become clickable links to that invitee's own URL. Every invitee on a
`group_poll` booking gets a different signed URL from `result["links"]`; send each their own link
(most often this means one email per invitee even though the booking is shared, unless every
invitee is on the same thread and it is acceptable for each to see only their own link because the
service enforces per-nonce, per-email access regardless of who else reads the thread).

---

## Flow C: confirmation and thread hygiene

Across a booking's whole lifecycle, the customer or invitee thread receives exactly two
service-authored messages, both sent through the `algolia-workspace-email` branded pipeline:
1. the availability email (Flow B, sent once), and
2. one final confirmation, sent as a reply in that same thread, once a slot is locked in.

Nothing else goes into that thread. This is a hard requirement, not a preference.

### What stays off-thread

- **Votes and picks never get an emailed acknowledgment.** The booking service's own `/api/vote`
  and `/api/book` calls only return a JSON response rendered on the booking page itself; the
  invitee sees "recorded" or "confirmed" on-screen. The skill must never additionally send its own
  "thanks for voting" or "got your pick" email. There is nothing to suppress in the service (it was
  built this way); the discipline is on this skill's side: do not add an email step here.
- **Organizer-facing tally and nudges are not a push notification today.** `booking-service`'s
  `app/main.py` has no webhook, SMTP, or Telegram integration; nothing proactively tells the owner
  "someone voted" or "ready to finalize." Until that lands, the owner (or the skill on the owner's
  behalf, on request) checks the live tally by opening the signed organizer grid page at
  `GET /o/{token}` (rendered by `app/pages.py`'s `render_organizer_grid_page`), which shows every
  slot, every invitee's votes, and a one-click Finalize button per slot. When the project plan's
  ops lane lands (the "Algolia Scheduler" Gmail label, skip-inbox and auto-deleted after finalize,
  or a Telegram push), route any nudge the skill itself generates there, never into the customer
  thread.
- **Known gap, flagged rather than papered over:** `app/main.py` defines `mint_organizer_link()`
  (the function that signs the `/o/{token}` URL), but no HTTP endpoint calls it; today it is only
  reachable from the service's own test suite. There is currently no admin API this skill can call
  to fetch or re-mint a booking's organizer grid link. Until the booking service adds one (for
  example, returning an `organizer_link` alongside `links` in the `/api/bookings` response), the
  operator running the service has to mint that link themselves (a small script calling
  `mint_organizer_link(booking_id)` directly, the same way `scripts/register_organizer.py` runs
  administrative Python against the service). Say this plainly if asked for the organizer link
  rather than fabricating one.

### 1:1 mode: confirming

The booking service locks the slot and enqueues the calendar event itself the moment the invitee
clicks (`POST /api/book`, first-come-locks). This skill's job is the one confirmation reply: once
told the invitee booked (or after confirming via `gws calendar events list` that the event now
exists), compose and send the single branded confirmation reply in the same thread through the
`algolia-workspace-email` pipeline. If auto-hold (B6) is active, this is also the trigger to resolve the hold
per B6's cleanup steps.

### Group mode: finalizing

This is HITL. The owner picks the winning slot, either by opening the organizer grid page and
using its built-in Finalize button (which posts to `POST /api/finalize` with the owner's own
organizer-role token), or by telling the skill which slot won. If the skill finalizes on the
owner's behalf, it needs that same organizer token; see the known gap above for how that link is
obtained today. On a successful finalize, the service enqueues one event inviting every invitee.
The skill's only remaining job is the single confirmation reply in the customer thread, through the
`algolia-workspace-email` pipeline, same as the 1:1 case. Never send a separate confirmation per invitee.

---

## Error Handling

| Situation | Action |
|---|---|
| `gws` returns 401/403 | "Your Google Workspace session has expired. Please run `gws auth login` and try again." |
| Participant calendar returns error | Warn user, treat as no busy blocks, proceed |
| No slots found in window | Offer to expand to next week or allow Yellow/outside-hours slots |
| Participant not in team config | Ask user for email + timezone |
| gws not found | "The gws CLI doesn't appear to be in your PATH. Install it via Homebrew (`brew install gws`)." |

---

## Key Config Files

- **Team directory:** `~/.config/algolia-workspace/team.json`, local-only, update-proof, created from `project/config/team.json.example` during First-time setup
- **Preferences:** `${CLAUDE_PLUGIN_ROOT}/skills/algolia-scheduler/project/config/preferences.json`

To add a new team member, edit `team.json` and add an entry following the existing schema.

---

## Adding New Team Members

If a person is resolved from calendar_list (not team_config), prompt after scheduling:
> "Want me to add [name] to the team directory with timezone [tz] so I remember them next time?"

If yes, edit `team.json` and add the entry.

---

## Timezone Quick Reference

Common IANA timezones (use these when filling in `team.json` entries):
- US East: `America/New_York`
- California / US Pacific: `America/Los_Angeles`
- UK: `Europe/London`
- France / Spain: `Europe/Paris` / `Europe/Madrid`
- Sydney, Australia: `Australia/Sydney`
- Paris, France: `Europe/Paris`
