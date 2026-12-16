"""
tests/unit/test_render_email_slots.py: unit tests for the PROPOSED TIMES
availability renderer (house-standard card, locked 2026-08-25).

Tests are pure: no I/O, no network, no gws calls.
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

import re

import pytest

from render_email_slots import (
    EM_DASH,
    group_slots_by_day,
    parse_zones,
    render_html,
    render_text,
    render_zones_html,
    render_zones_text,
)

SCRIPT = Path(__file__).parent.parent.parent / "src" / "render_email_slots.py"
EN_DASH = "\u2013"
ZONES_SPEC = "CT=America/Chicago,ET=America/New_York,PT=America/Los_Angeles,UK=Europe/London"
ZONES = parse_zones(ZONES_SPEC)


def _slot(start_utc: str, end_utc: str) -> dict:
    return {"start_utc": start_utc, "end_utc": end_utc}


# ---------------------------------------------------------------------------
# Day grouping, including across a timezone/UTC-day boundary
# ---------------------------------------------------------------------------

def test_groups_slots_on_the_same_local_day_together():
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),  # 9:00 AM ET
        _slot("2026-08-24T14:00:00Z", "2026-08-24T14:30:00Z"),  # 10:00 AM ET
    ]
    groups = group_slots_by_day(slots, "America/New_York")
    assert len(groups) == 1
    day_label, pills = groups[0]
    assert day_label == "Mon, Aug 24"
    assert len(pills) == 2


def test_groups_separate_calendar_days_into_separate_groups():
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
        _slot("2026-08-25T13:00:00Z", "2026-08-25T13:30:00Z"),
    ]
    groups = group_slots_by_day(slots, "America/New_York")
    assert len(groups) == 2
    assert groups[0][0] == "Mon, Aug 24"
    assert groups[1][0] == "Tue, Aug 25"


def test_utc_late_night_slot_lands_in_next_local_day_for_a_west_of_utc_timezone():
    slots = [_slot("2026-08-24T02:00:00Z", "2026-08-24T02:30:00Z")]
    groups = group_slots_by_day(slots, "America/New_York")
    assert len(groups) == 1
    assert groups[0][0] == "Sun, Aug 23"


def test_utc_early_slot_crosses_into_next_local_day_for_an_east_of_utc_timezone():
    slots = [_slot("2026-08-24T22:00:00Z", "2026-08-24T22:30:00Z")]
    groups = group_slots_by_day(slots, "Australia/Sydney")
    assert len(groups) == 1
    assert groups[0][0] == "Tue, Aug 25"


def test_groups_are_sorted_chronologically_even_if_input_is_out_of_order():
    slots = [
        _slot("2026-08-25T13:00:00Z", "2026-08-25T13:30:00Z"),
        _slot("2026-08-24T14:00:00Z", "2026-08-24T14:30:00Z"),
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
    ]
    groups = group_slots_by_day(slots, "America/New_York")
    assert [label for label, _ in groups] == ["Mon, Aug 24", "Tue, Aug 25"]
    _, day_one_pills = groups[0]
    # Pill labels are start-time only in the house format.
    assert day_one_pills[0].label == "9:00 AM"
    assert day_one_pills[1].label == "10:00 AM"


# ---------------------------------------------------------------------------
# HTML structure: PROPOSED TIMES card, square date badge, start-time pills
# ---------------------------------------------------------------------------

def test_html_is_a_proposed_times_card():
    slots = [_slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z")]
    html = render_html(slots, "America/New_York", "ET", 30)
    assert "PROPOSED TIMES" in html
    assert "#E6E8F0" in html  # card border


def test_html_contains_a_square_blue_date_badge_per_day():
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
        _slot("2026-08-25T13:00:00Z", "2026-08-25T13:30:00Z"),
    ]
    html = render_html(slots, "America/New_York", "ET", 30)
    assert html.count("width:40px;height:40px") == 2  # one square badge per day
    assert html.count("#0067F7") >= 2
    # Full day names, and the badge weekday/day-number.
    assert "Monday, August 24" in html
    assert "Tuesday, August 25" in html
    assert ">MON<" in html and ">24<" in html


def test_html_contains_a_start_time_pill_per_slot():
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
        _slot("2026-08-24T14:00:00Z", "2026-08-24T14:30:00Z"),
    ]
    html = render_html(slots, "America/New_York", "ET", 30)
    assert html.count("#D3DEF8") == 2  # one pill border per slot
    assert "9:00 AM" in html
    assert "10:00 AM" in html


def test_pill_is_start_time_only_not_a_range():
    slots = [_slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z")]
    html = render_html(slots, "America/New_York", "ET", 30)
    assert "9:00 AM" in html
    assert "9:00 AM \u2013 9:30 AM" not in html  # no en-dash range in the pill (escape keeps this file glyph-free)
    assert EM_DASH not in html


def test_html_footer_carries_single_long_tz_and_duration_line():
    slots = [_slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z")]
    html = render_html(slots, "America/New_York", "ET", 45)
    assert "All times Eastern (ET). 45 minutes." in html
    assert html.count("All times Eastern (ET). 45 minutes.") == 1


# ---------------------------------------------------------------------------
# Links: wrapped when provided, plain pill when not
# ---------------------------------------------------------------------------

def test_slot_with_a_matching_link_renders_as_an_anchor():
    slots = [_slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z")]
    links = {"2026-08-24T13:00:00Z": "https://book.example.com/b/tok123"}
    html = render_html(slots, "America/New_York", "ET", 30, links)
    assert '<a href="https://book.example.com/b/tok123"' in html


def test_slot_without_a_matching_link_renders_as_a_plain_span():
    slots = [_slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z")]
    html = render_html(slots, "America/New_York", "ET", 30, links=None)
    assert "<a href=" not in html
    assert "<span" in html  # the pill is a span when there is no link


def test_only_slots_with_links_get_wrapped_others_stay_plain():
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
        _slot("2026-08-24T14:00:00Z", "2026-08-24T14:30:00Z"),
    ]
    links = {"2026-08-24T13:00:00Z": "https://book.example.com/b/tok123"}
    html = render_html(slots, "America/New_York", "ET", 30, links)
    assert html.count("<a href=") == 1
    # The remaining pill stays a plain <span> (pills carry the #D3DEF8 border).
    pill_spans = re.findall(r"<span[^>]*#D3DEF8[^>]*>", html)
    assert len(pill_spans) == 1


# ---------------------------------------------------------------------------
# No em-dashes, ever
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("render_fn", [render_html, render_text])
def test_no_em_dash_in_output(render_fn):
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
        _slot("2026-08-25T14:00:00Z", "2026-08-25T14:30:00Z"),
    ]
    links = {"2026-08-24T13:00:00Z": "https://book.example.com/b/tok123"}
    output = render_fn(slots, "America/New_York", "ET", 30, links)
    assert EM_DASH not in output


# ---------------------------------------------------------------------------
# Plain-text fallback
# ---------------------------------------------------------------------------

def test_text_mode_lists_days_and_pills_with_optional_links():
    slots = [
        _slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z"),
        _slot("2026-08-25T14:00:00Z", "2026-08-25T14:30:00Z"),
    ]
    links = {"2026-08-24T13:00:00Z": "https://book.example.com/b/tok123"}
    text = render_text(slots, "America/New_York", "ET", 30, links)
    assert "PROPOSED TIMES" in text
    assert "Mon, Aug 24" in text
    assert "Tue, Aug 25" in text
    assert "https://book.example.com/b/tok123" in text
    assert "All times Eastern (ET). 30 minutes." in text
    assert "<" not in text  # no stray HTML in the text fallback


def test_no_html_tags_leak_into_text_mode():
    slots = [_slot("2026-08-24T13:00:00Z", "2026-08-24T13:30:00Z")]
    text = render_text(slots, "America/New_York", "ET", 30)
    assert not re.search(r"<[a-zA-Z]", text)


# ---------------------------------------------------------------------------
# --zones: multi-timezone proposed-times table (scheduler SKILL.md B7 variant)
# ---------------------------------------------------------------------------

def _strip_tags(fragment: str) -> str:
    return re.sub(r"<[^>]+>", "", fragment).strip()


def _rows(html: str) -> list[list[tuple[str, str]]]:
    """Return one list per <tr>: [(raw <td ...> open tag, text), ...]."""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
        cells = re.findall(r"(<td[^>]*>)(.*?)</td>", tr, flags=re.S)
        rows.append([(open_tag, _strip_tags(inner)) for open_tag, inner in cells])
    return rows


def _texts(row: list[tuple[str, str]]) -> list[str]:
    return [text for _tag, text in row]


def test_parse_zones_keeps_order_and_pairs_label_with_iana_name():
    assert ZONES == [
        ("CT", "America/Chicago"),
        ("ET", "America/New_York"),
        ("PT", "America/Los_Angeles"),
        ("UK", "Europe/London"),
    ]


@pytest.mark.parametrize(
    "bad",
    ["", "CT", "CT=", "=America/Chicago", "CT=Not/AZone", "CT=America/Chicago,CT=America/New_York"],
)
def test_parse_zones_rejects_malformed_specs(bad):
    with pytest.raises(ValueError):
        parse_zones(bad)


def test_zones_table_structure_and_style():
    slots = [_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")]
    html = render_zones_html(slots, ZONES)
    assert html.startswith("<table")
    assert 'role="presentation"' in html
    assert 'width="100%"' in html
    assert "font-size:16px" in html
    assert "border-left" not in html
    rows = _rows(html)
    assert len(rows) == 2  # header + one option
    header, body = rows
    assert _texts(header) == ["Day", "CT", "ET", "PT", "UK"]
    for tag, _ in header:
        assert "#f0f6ff" in tag.lower()
        assert "#000033" in tag.lower()
        assert "font-weight:700" in tag
    for tag, _ in header + body:
        assert "padding:10px 8px" in tag
        assert "border-bottom:1px solid #dfe2ec" in tag.lower()


def test_zones_table_converts_each_zone_and_day_label_uses_first_zone():
    # 2026-10-06 14:00 UTC: CDT 9:00 AM, EDT 10:00 AM, PDT 7:00 AM, BST 3:00 PM.
    slots = [_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")]
    body = _rows(render_zones_html(slots, ZONES))[1]
    assert _texts(body) == ["Tue Oct 6", "9:00 AM", "10:00 AM", "7:00 AM", "3:00 PM"]


def test_zones_first_zone_cells_are_bold_and_others_are_not():
    slots = [_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")]
    body = _rows(render_zones_html(slots, ZONES))[1]
    day, first, *others = body
    assert "font-weight:700" in first[0]
    assert "font-weight:700" not in day[0]
    for tag, _text in others:
        assert "font-weight:700" not in tag


def test_zones_rows_are_in_chronological_order_one_per_option():
    slots = [
        _slot("2026-10-07T15:00:00Z", "2026-10-07T15:30:00Z"),
        _slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z"),
    ]
    rows = _rows(render_zones_html(slots, ZONES))
    assert [r[0][1] for r in rows[1:]] == ["Tue Oct 6", "Wed Oct 7"]


def test_zones_uk_moves_from_bst_to_gmt_on_last_sunday_of_october():
    # Same UTC clock time on either side of the 2026-10-25 UK change.
    # US is still on daylight time until 2026-11-01, so CT stays at 9:00 AM
    # while the UK drops from 3:00 PM (BST, UTC+1) to 2:00 PM (GMT, UTC+0).
    slots = [
        _slot("2026-10-23T14:00:00Z", "2026-10-23T14:30:00Z"),  # Fri, before the change
        _slot("2026-10-27T14:00:00Z", "2026-10-27T14:30:00Z"),  # Tue, after the change
    ]
    before, after = _rows(render_zones_html(slots, ZONES))[1:]
    assert _texts(before) == ["Fri Oct 23", "9:00 AM", "10:00 AM", "7:00 AM", "3:00 PM"]
    assert _texts(after) == ["Tue Oct 27", "9:00 AM", "10:00 AM", "7:00 AM", "2:00 PM"]


def test_zones_slot_on_a_different_calendar_day_in_uk_than_in_ct():
    # 2026-10-06 00:30 UTC is Mon Oct 5 7:30 PM CDT but Tue Oct 6 1:30 AM BST.
    slots = [_slot("2026-10-06T00:30:00Z", "2026-10-06T01:00:00Z")]
    html = render_zones_html(slots, ZONES)
    body = _rows(html)[1]
    assert _texts(body) == ["Mon Oct 5", "7:30 PM", "8:30 PM", "5:30 PM", "1:30 AM"]
    assert "Tue Oct 6" not in html  # the Day label follows the first zone only


def test_zones_first_zone_choice_drives_the_day_label():
    zones = parse_zones("UK=Europe/London,CT=America/Chicago")
    slots = [_slot("2026-10-06T00:30:00Z", "2026-10-06T01:00:00Z")]
    body = _rows(render_zones_html(slots, zones))[1]
    assert _texts(body) == ["Tue Oct 6", "1:30 AM", "7:30 PM"]


def test_zones_html_has_no_em_or_en_dash():
    slots = [
        _slot("2026-10-23T14:00:00Z", "2026-10-23T14:30:00Z"),
        _slot("2026-10-27T14:00:00Z", "2026-10-27T14:30:00Z"),
    ]
    html = render_zones_html(slots, ZONES)
    assert EM_DASH not in html
    assert EN_DASH not in html


def test_zones_text_fallback_one_line_per_option_with_labels():
    slots = [
        _slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z"),
        _slot("2026-10-27T14:00:00Z", "2026-10-27T14:30:00Z"),
    ]
    text = render_zones_text(slots, ZONES)
    assert text.splitlines() == [
        "Tue Oct 6: 9:00 AM CT / 10:00 AM ET / 7:00 AM PT / 3:00 PM UK",
        "Tue Oct 27: 9:00 AM CT / 10:00 AM ET / 7:00 AM PT / 2:00 PM UK",
    ]
    assert not re.search(r"<[a-zA-Z]", text)
    assert EM_DASH not in text and EN_DASH not in text


def _run_cli(args: list[str], stdin: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], input=stdin, capture_output=True, text=True
    )


def test_cli_zones_html_does_not_require_duration():
    slots = json.dumps([_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")])
    proc = _run_cli(["--zones", ZONES_SPEC], slots)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.startswith("<table")
    assert "Tue Oct 6" in proc.stdout


def test_cli_zones_text_mode():
    slots = json.dumps([_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")])
    proc = _run_cli(["--zones", ZONES_SPEC, "--text"], slots)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "Tue Oct 6: 9:00 AM CT / 10:00 AM ET / 7:00 AM PT / 3:00 PM UK"


def test_cli_zones_bad_timezone_reports_json_error_and_exits_1():
    slots = json.dumps([_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")])
    proc = _run_cli(["--zones", "CT=Not/AZone"], slots)
    assert proc.returncode == 1
    assert "error" in json.loads(proc.stdout)


def test_cli_zones_rejects_links_json_instead_of_silently_ignoring_it():
    slots = json.dumps([_slot("2026-10-06T14:00:00Z", "2026-10-06T14:30:00Z")])
    proc = _run_cli(["--zones", ZONES_SPEC, "--links-json", "{}"], slots)
    assert proc.returncode == 1
    assert "links-json" in json.loads(proc.stdout)["error"]


def test_cli_card_mode_still_requires_duration():
    proc = _run_cli(["--tz", "America/New_York"], "[]")
    assert proc.returncode != 0
