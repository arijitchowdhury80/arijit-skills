"""Build evidence-only draft statements from existing caption and OCR tracks."""
from collections import Counter
import re

import video


# Recognize an explicit chart-header interval. Axis labels carry no interval.
CHART_HEADER = re.compile(
    r"^(?P<instrument>.+?)\s*[•·.-]\s*(?P<interval>\d+(?:[smhDWM])?|[DWM])"
    r"\s*[•·.-]\s*(?P<venue>CME|CBOT|COMEX|NYMEX|NASDAQ|NYSE)(?!\w)", re.I
)
PRICE = r"(?:\d{1,3}(?:,\d{3})+|\d+)\.\d{2}"
ORDER = re.compile(rf"(?:Buy|Sell)\s+\d+\s+at\s+{PRICE}", re.I)
MARKER = re.compile(rf"\d+\s*@\s*{PRICE}")
ANNOTATION = re.compile(r"(?=.*[A-Za-z]{2})[A-Za-z0-9][A-Za-z0-9 ,.:&()/%'-]{3,90}")
CHROME = {"indicators", "alert", "replay", "publish", "trade", "closed", "market open"}
CLOCK = r"(?<!\d)(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*([ap])\.?m\.?"
ZONE = r"(?:\s+(?:ET|Eastern(?: Time)?))?"
TIME_RANGE = re.compile(CLOCK + ZONE + r"\s*(?:and|to|[–-])\s*" + CLOCK + ZONE, re.I)


def time_ranges(text):
    for match in TIME_RANGE.finditer(text):
        a, b, ampm_a, c, d, ampm_c = match.groups()
        yield tuple((int(h) % 12 + (12 if phase.lower() == "p" else 0), int(m or 0))
                    for h, m, phase in ((a, b, ampm_a), (c, d, ampm_c)))


def session_alignments(captions, screen):
    alignments = []
    for row in screen:
        label = row["detail"]
        if not (re.search(r"\bpre[ -]?market session\b", label, re.I)
                and re.search(r"\b(?:ET|Eastern Time)\b", label, re.I)):
            continue
        ranges = set(time_ranges(label))
        if len(ranges) != 1:
            continue
        stamp = row["start"]
        nearby = [cue for cue in captions if cue["track"] == "primary"
                  and stamp - 45 <= cue["start"] <= stamp + 6 and cue["end"] <= stamp + 15]
        for index, part in enumerate(nearby):
            if set(time_ranges(part["detail"])) != ranges:
                continue
            text = " ".join(cue["detail"].casefold() for cue in nearby[index:])
            range_end = list(TIME_RANGE.finditer(text))[0].end()
            instruction = text[range_end:]
            if not all(phrase in instruction for phrase in
                       ("two vertical lines", "highest high", "lowest low", "highlight", "screenshots")):
                continue
            if set(time_ranges(text)) != ranges:
                continue
            (start, end), = ranges
            alignments.append({
                "kind": "premarket-range",
                "range": f"{start[0]:02d}:{start[1]:02d}–{end[0]:02d}:{end[1]:02d} ET",
                "detail": "The annotated window matches the spoken endpoints for the high, low and screenshot instruction.",
                "frame_evidence": row["evidence"],
                "caption_evidence": list(dict.fromkeys(key for cue in nearby[index:] for key in cue["evidence"])),
            })
            break
    return alignments



def clean_words(text):
    return re.sub(r"[^\w']", "", text.casefold())


def caption_claims(speech, track):
    claims = []
    words = []
    for cue in speech:
        incoming = cue["text"].split()
        if not incoming:
            continue
        end = cue.get("end") or cue["start"]
        if (not claims or cue["start"] > claims[-1]["end"] + 1.5
                or cue["start"] - claims[-1]["start"] >= 25):
            words = list(incoming)
            claims.append({"kind": "caption", "track": track, "detail": " ".join(words), "start": cue["start"],
                           "end": end, "evidence": [cue["id"]]})
            continue
        # YouTube's rolling captions repeat a previous line at the start of the next cue.
        left = [clean_words(word) for word in words]
        right = [clean_words(word) for word in incoming]
        overlap = next((n for n in range(min(len(left), len(right)), 0, -1)
                        if left[-n:] == right[:n]), 0)
        words.extend(incoming[overlap:])
        claims[-1]["detail"] = " ".join(words)
        claims[-1]["end"] = max(claims[-1]["end"], end)
        claims[-1]["evidence"].append(cue["id"])
    return claims


def screen_claim(row):
    text = " ".join(row["text"].split())
    match = CHART_HEADER.match(text)
    if match:
        return {"kind": "chart-context", "detail": match.group(), **match.groupdict()}
    if ORDER.fullmatch(text):
        return {"kind": "order-text", "detail": text}
    if MARKER.fullmatch(text):
        return {"kind": "marker-text", "detail": text}
    if (ANNOTATION.fullmatch(text) and text.casefold() not in CHROME
            and (" " in text or text.isupper())
            and not re.fullmatch(r"\d{1,2}:\d{2}\s+[AP]M", text, re.I)):
        return {"kind": "screen-text", "detail": text}
    return None


def order_notices(rows):
    headings = [row for row in rows if row["text"].strip().casefold() == "market order executed on"
                and all(isinstance(row.get(key), (float, int)) for key in ("x", "y", "height"))]
    orders = [row for row in rows if ORDER.fullmatch(" ".join(row["text"].split()))
              and all(isinstance(row.get(key), (float, int)) for key in ("x", "y"))]
    linked = {}
    for order in orders:
        neighbors = [heading for heading in headings if abs(heading["x"] - order["x"]) <= .012
                     and 0 < heading["y"] - order["y"] <= 4 * heading["height"]]
        if len(neighbors) == 1:
            linked[id(order)] = neighbors[0]
    uses = Counter(map(id, linked.values()))
    return {key: " ".join(heading["text"].split()) for key, heading in linked.items()
            if uses[id(heading)] == 1}


def build_claims(speech, frames, *, speech_check=()):
    items = caption_claims(speech, "primary") + caption_claims(speech_check, "cross-check")
    screen = {}
    for frame in frames:
        rows = [row for row in (frame.get("ocr") or {}).get("observations", [])
                if row.get("confidence", 0) >= .55]
        notices = order_notices(rows)
        for row in rows:
            claim = screen_claim(row)
            if claim is None:
                continue
            if id(row) in notices:
                claim["notice_heading"] = notices[id(row)]
            key = (claim["kind"], claim["detail"].casefold(), claim.get("notice_heading"))
            stamp = frame["source_seconds"]
            if key not in screen:
                screen[key] = {**claim, "start": stamp, "end": stamp, "evidence": [frame["id"]]}
    held = []
    if any(row["kind"] in {"order-text", "marker-text"} for row in screen.values()):
        held.append("Execution time, account mode, and fill status require direct evidence. "
                    "A chart axis or marker cannot supply those facts.")
    if not screen:
        held.append("No readable screen text retained from the selected frames.")
    if not items:
        held.append("No caption or transcript cues in the selected range.")
    alignments = session_alignments(items, screen.values())
    if items and screen:
        if alignments:
            held.append("Review how the marked range maps to exact candles, prices, or actions beyond the matched label.")
        else:
            held.append("Caption and screen records share a source range. Any relationship between them requires review.")
    return {"state": "evidence-draft", "relationship": "unverified", "items": items + list(screen.values()),
            "alignments": alignments, "held": held}


def render_claims(result, source, frame_files):
    title = source.get("title") or "Media"
    lines = [f"# {title} · Evidence draft", "", "Caption and OCR text require source review.", ""]
    for section, keep in (
        ("Caption excerpts", lambda row: row["kind"] == "caption"),
        ("Screen observations", lambda row: row["kind"] != "caption"),
    ):
        lines += [f"## {section}", ""]
        for item in result["items"]:
            if not keep(item):
                continue
            links = []
            if source.get("kind") == "youtube" and source.get("url"):
                links.append(f"[{video.fmt(item['start'])}]({source['url']}&t={int(item['start'])}s)")
            for key in item["evidence"][:1] if item["kind"] == "caption" else item["evidence"]:
                if key in frame_files:
                    links.append(f"[{key}]({frame_files[key]})")
            detail = re.sub(r"([\\\x60*_{}\[\]<>])", r"\\\1", item["detail"])
            if item.get("track") == "cross-check":
                detail = f"Cross-check caption · {detail}"
            if "notice_heading" in item:
                detail = f"{item['notice_heading']} · {detail}"
            lines.append(f"- {detail} ({' · '.join(links) or video.fmt(item['start'])}).")
        lines.append("")
    if result.get("alignments"):
        lines += ["## Matched caption and chart evidence", ""]
        for match in result["alignments"]:
            keys = [match["caption_evidence"][0], *match["frame_evidence"]]
            links = [f"[{key}]({frame_files[key]})" for key in keys if key in frame_files]
            lines.append(f"- {match['range']} · {match['detail']} {' · '.join(links)}")
        lines.append("")
    lines += ["## Held for review", "", *(f"- {reason}" for reason in result["held"]), ""]
    return "\n".join(lines)
