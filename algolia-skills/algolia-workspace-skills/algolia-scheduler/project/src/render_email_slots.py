"""
render_email_slots.py: the PROPOSED TIMES availability card (house standard).

Reads a slots JSON array (the shape find_slots.py already emits; at minimum
each item needs "start_utc" and "end_utc", ISO 8601 UTC) from stdin, and emits
either:

  - an HTML fragment for splicing into a branded email's {{BODY}} (default), or
  - a plain-text fallback list (--text).

The HTML is the confirmed house format (locked 2026-08-25): a bordered
"PROPOSED TIMES" card; per day a square blue date badge (weekday over day
number) beside the full day name; start-time pills below; and a single footer
"All times <Long> (<label>). <duration> minutes." This is the ONLY availability
format; do not hand-roll another. Day grouping and every displayed time are
computed in one display timezone (--tz), because the email states one timezone
for the whole message (per-participant local times are render_options.py's job).

A second mode, --zones, renders the multi-timezone TABLE for recipients in
different time zones (scheduler SKILL.md B7, "Variant for recipients in
different time zones"): one row per option, columns "Day" then one per zone.
The first zone is the one the user asked for: it is bold and it sets the Day
label. Every conversion goes through zoneinfo, so the UK is BST until the last
Sunday of October and GMT after, with no manual offsets. The duration is stated
once in the sentence above the table, so --duration is not needed in this mode.

No em-dashes or en-dashes anywhere in the output.

Usage:
    echo '<slots_json>' | python3 render_email_slots.py \
        --tz America/New_York --tz-label ET --duration 30 \
        [--links-json '{"2026-08-24T13:00:00Z": "https://book.example.com/b/tok1"}'] \
        [--text]

    echo '<slots_json>' | python3 render_email_slots.py \
        --zones "CT=America/Chicago,ET=America/New_York,PT=America/Los_Angeles,UK=Europe/London" \
        [--text]
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import sys
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

FONT_STACK = "'Sora', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
BADGE_BLUE = "#0067F7"
PILL_BORDER = "#D3DEF8"
PILL_BG = "#F4F7FF"
CARD_BORDER = "#E6E8F0"
CARD_BG = "#FBFCFE"
LABEL = "#8A8FA3"
DAYNAME = "#1A2138"
MUTED = "#5D6494"
ZONES_HEADER_BG = "#f0f6ff"
ZONES_HEADER_TEXT = "#000033"
ZONES_RULE = "#dfe2ec"

EM_DASH = "\u2014"  # forbidden in output; escape sequence so this source file has no em-dash glyph itself
EN_DASH = "\u2013"  # likewise forbidden in the --zones output

# tz-label -> long name shown in the footer ("All times Eastern (ET). ...").
TZ_LONG = {"ET": "Eastern", "PT": "Pacific", "CT": "Central", "MT": "Mountain",
           "GMT": "GMT", "BST": "British", "CET": "Central European", "IST": "India"}


@dataclass
class PillSlot:
    start_utc: str
    end_utc: str
    local_start: datetime
    local_end: datetime
    label: str
    link: str | None


def _parse_utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _format_pill_label(local_start: datetime, local_end: datetime) -> str:
    # Start time only. Duration is stated once in the footer.
    return local_start.strftime("%-I:%M %p")


def _format_day_label(local_start: datetime) -> str:
    # Short label used for grouping keys and the plain-text fallback.
    return local_start.strftime("%a, %b %-d")


def group_slots_by_day(
    slots: list[dict],
    tz_name: str,
    links: dict[str, str] | None = None,
) -> list[tuple[str, list[PillSlot]]]:
    """Group slots into (day_label, [PillSlot, ...]) tuples, in local-day order."""
    links = links or {}
    tz = ZoneInfo(tz_name)

    enriched: list[PillSlot] = []
    for slot in slots:
        start_utc = slot["start_utc"]
        end_utc = slot["end_utc"]
        local_start = _parse_utc(start_utc).astimezone(tz)
        local_end = _parse_utc(end_utc).astimezone(tz)
        enriched.append(
            PillSlot(
                start_utc=start_utc,
                end_utc=end_utc,
                local_start=local_start,
                local_end=local_end,
                label=_format_pill_label(local_start, local_end),
                link=links.get(start_utc),
            )
        )

    enriched.sort(key=lambda p: p.local_start)

    groups: list[tuple[str, list[PillSlot]]] = []
    current_key: str | None = None
    for pill in enriched:
        day_key = pill.local_start.strftime("%Y-%m-%d")
        if day_key != current_key:
            groups.append((_format_day_label(pill.local_start), []))
            current_key = day_key
        groups[-1][1].append(pill)

    return groups


def _footer_text(tz_label: str, duration_minutes: int) -> str:
    long = TZ_LONG.get(tz_label, tz_label)
    return f"All times {long} ({tz_label}). {duration_minutes} minutes."


def render_html(
    slots: list[dict],
    tz_name: str,
    tz_label: str,
    duration_minutes: int,
    links: dict[str, str] | None = None,
) -> str:
    groups = group_slots_by_day(slots, tz_name, links)

    day_rows: list[str] = []
    for i, (_short_label, pills) in enumerate(groups):
        ls = pills[0].local_start
        weekday = ls.strftime("%a").upper()
        daynum = ls.strftime("%-d")
        full_day = ls.strftime("%A, %B %-d")

        badge = (
            f'<div style="width:40px;height:40px;background-color:{BADGE_BLUE};border-radius:8px;'
            f'text-align:center;color:#ffffff;font-family:{FONT_STACK};">'
            f'<div style="font-size:9px;font-weight:600;letter-spacing:1px;line-height:1;padding-top:6px;">{weekday}</div>'
            f'<div style="font-size:17px;font-weight:700;line-height:1.2;">{daynum}</div>'
            f"</div>"
        )

        pill_tags: list[str] = []
        for pill in pills:
            pill_style = (
                f"display:inline-block;margin:0 6px 6px 0;padding:5px 11px;border-radius:8px;"
                f"border:1px solid {PILL_BORDER};background-color:{PILL_BG};color:{BADGE_BLUE};"
                f"text-decoration:none;font-size:13px;font-weight:600;font-family:{FONT_STACK};"
            )
            if pill.link:
                pill_tags.append(f'<a href="{pill.link}" style="{pill_style}">{pill.label}</a>')
            else:
                pill_tags.append(f'<span style="{pill_style}">{pill.label}</span>')

        top_border = f"border-top:1px solid #EEF0F5;" if i > 0 else ""
        day_rows.append(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="{top_border}">'
            "<tr>"
            f'<td width="52" valign="top" style="padding:9px 0;">{badge}</td>'
            f'<td valign="top" style="padding:9px 0 9px 12px;font-family:{FONT_STACK};">'
            f'<div style="font-size:14px;font-weight:700;color:{DAYNAME};margin:0 0 6px 0;">{full_day}</div>'
            f'<div>{"".join(pill_tags)}</div>'
            "</td></tr></table>"
        )

    return (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        f'style="max-width:560px;width:100%;border:1px solid {CARD_BORDER};border-radius:12px;background-color:{CARD_BG};">'
        f'<tr><td style="padding:12px 16px;font-family:{FONT_STACK};">'
        f'<div style="font-size:11px;font-weight:600;letter-spacing:1px;color:{LABEL};margin:0 0 2px 0;">PROPOSED TIMES</div>'
        f'{"".join(day_rows)}'
        f'<div style="font-size:12px;color:{MUTED};margin:8px 0 0 0;">{_footer_text(tz_label, duration_minutes)}</div>'
        f"</td></tr></table>"
    )


def render_text(
    slots: list[dict],
    tz_name: str,
    tz_label: str,
    duration_minutes: int,
    links: dict[str, str] | None = None,
) -> str:
    groups = group_slots_by_day(slots, tz_name, links)

    lines: list[str] = ["PROPOSED TIMES", ""]
    for day_label, pills in groups:
        lines.append(day_label)
        for pill in pills:
            if pill.link:
                lines.append(f"  - {pill.label} ({pill.link})")
            else:
                lines.append(f"  - {pill.label}")
        lines.append("")

    lines.append(_footer_text(tz_label, duration_minutes))
    return "\n".join(lines)


def parse_zones(spec: str) -> list[tuple[str, str]]:
    """Parse "CT=America/Chicago,ET=America/New_York" into ordered (label, iana) pairs.

    Raises ValueError on an empty spec, a missing label or zone name, a repeated
    label, or a zone name zoneinfo does not know.
    """
    pairs: list[tuple[str, str]] = []
    seen: set[str] = set()
    for part in spec.split(","):
        label, sep, tz_name = part.partition("=")
        label, tz_name = label.strip(), tz_name.strip()
        if not sep or not label or not tz_name:
            raise ValueError(f'bad --zones entry {part!r}: expected LABEL=Area/City')
        if label in seen:
            raise ValueError(f"duplicate --zones label {label!r}")
        try:
            ZoneInfo(tz_name)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError(f"unknown time zone {tz_name!r} for {label!r}") from exc
        seen.add(label)
        pairs.append((label, tz_name))
    return pairs


def _zone_rows(slots: list[dict], zones: list[tuple[str, str]]) -> list[tuple[str, list[str]]]:
    """One (day_label, [time per zone]) row per slot, in chronological order.

    The day label comes from the first zone. Times are start times only.
    """
    tzs = [ZoneInfo(tz_name) for _label, tz_name in zones]
    ordered = sorted(_parse_utc(slot["start_utc"]) for slot in slots)
    rows: list[tuple[str, list[str]]] = []
    for start in ordered:
        local = [start.astimezone(tz) for tz in tzs]
        rows.append((local[0].strftime("%a %b %-d"), [t.strftime("%-I:%M %p") for t in local]))
    return rows


def render_zones_html(slots: list[dict], zones: list[tuple[str, str]]) -> str:
    cell = f"padding:10px 8px;border-bottom:1px solid {ZONES_RULE};text-align:left;font-family:{FONT_STACK};"
    head_cell = f"{cell}background-color:{ZONES_HEADER_BG};color:{ZONES_HEADER_TEXT};font-weight:700;"
    body_cell = f"{cell}color:{DAYNAME};"
    bold = "font-weight:700;"

    header = "".join(
        f'<td style="{head_cell}">{html_lib.escape(name)}</td>'
        for name in ["Day", *[label for label, _tz in zones]]
    )
    body: list[str] = []
    for day, times in _zone_rows(slots, zones):
        tds = [f'<td style="{body_cell}">{html_lib.escape(day)}</td>']
        for i, time_text in enumerate(times):
            weight = bold if i == 0 else ""
            tds.append(f'<td style="{body_cell}{weight}">{html_lib.escape(time_text)}</td>')
        body.append(f"<tr>{''.join(tds)}</tr>")

    return (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
        f'style="width:100%;border-collapse:collapse;font-size:16px;font-family:{FONT_STACK};">'
        f"<tr>{header}</tr>{''.join(body)}</table>"
    )


def render_zones_text(slots: list[dict], zones: list[tuple[str, str]]) -> str:
    labels = [label for label, _tz in zones]
    lines = [
        f"{day}: " + " / ".join(f"{t} {label}" for t, label in zip(times, labels))
        for day, times in _zone_rows(slots, zones)
    ]
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tz", default="America/New_York", help="IANA timezone used for day grouping and pill times")
    parser.add_argument("--tz-label", default="ET", help='Short label shown in the footer, e.g. "ET"')
    parser.add_argument("--duration", type=int, default=None,
                        help="Meeting duration in minutes (required unless --zones)")
    parser.add_argument("--links-json", default=None, help="Optional JSON {start_utc: url} for click-to-book pills")
    parser.add_argument("--text", action="store_true", help="Emit the plain-text fallback instead of HTML")
    parser.add_argument(
        "--zones",
        default=None,
        help='Multi-timezone table: ordered "LABEL=IANA" pairs, e.g. '
             '"CT=America/Chicago,ET=America/New_York,UK=Europe/London". '
             "The first zone is bold and sets the Day label.",
    )
    args = parser.parse_args(argv)
    if args.zones is None and args.duration is None:
        parser.error("--duration is required unless --zones is given")
    return args


def main() -> int:
    args = parse_args(sys.argv[1:])

    try:
        slots = json.load(sys.stdin)
    except json.JSONDecodeError as exc:
        print(json.dumps({"error": f"invalid JSON on stdin: {exc}"}))
        return 1

    if args.zones is not None:
        if args.links_json:
            print(json.dumps({"error": "--links-json is not supported with --zones"}))
            return 1
        try:
            zones = parse_zones(args.zones)
        except ValueError as exc:
            print(json.dumps({"error": str(exc)}))
            return 1
        if args.text:
            output = render_zones_text(slots, zones)
        else:
            output = render_zones_html(slots, zones)
        if EM_DASH in output or EN_DASH in output:
            print(json.dumps({"error": "em-dash or en-dash detected in rendered output"}))
            return 1
        print(output)
        return 0

    links: dict[str, str] | None = None
    if args.links_json:
        links = json.loads(args.links_json)

    if args.text:
        output = render_text(slots, args.tz, args.tz_label, args.duration, links)
    else:
        output = render_html(slots, args.tz, args.tz_label, args.duration, links)

    if EM_DASH in output:
        print(json.dumps({"error": "em-dash detected in rendered output"}))
        return 1

    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
