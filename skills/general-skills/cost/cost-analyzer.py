#!/usr/bin/env python3
"""
Claude Code usage analyzer v2 — no setup required.
Reads ~/.claude/projects .jsonl session files.

Usage:
  python3 cost-analyzer.py [24h|7d|30d|90d|monthly|session|all] [--no-color]
  python3 cost-analyzer.py --setup   (deprecated — prints notice and exits)
"""

import json, sys, os
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from typing import Optional

PROJECTS_DIR = Path.home() / ".claude" / "projects"

# Anthropic list pricing per million tokens (Sonnet 4, as of 2026-04)
INPUT_COST_PER_M          = 3.0
CACHE_CREATION_COST_PER_M = 3.75
CACHE_READ_COST_PER_M     = 0.30
OUTPUT_COST_PER_M         = 15.0
RATE_LIMIT_DATE           = "2026-04"

# Claude Max subscription message limits per 5-hour rolling window
# Source: Anthropic support docs — verify at anthropic.com/pricing
MAX_5X_MSGS_PER_5H  = 225   # Max $100/mo (5x plan)
MAX_20X_MSGS_PER_5H = 900   # Max $200/mo (20x plan)

GREEN  = '\033[92m'
YELLOW = '\033[93m'
RED    = '\033[91m'
BOLD   = '\033[1m'
DIM    = '\033[2m'
RESET  = '\033[0m'


# ── Pure helpers ───────────────────────────────────────────────────────────────

def api_value(usage: dict) -> float:
    return (
        usage["input_tokens"]   * INPUT_COST_PER_M          / 1_000_000 +
        usage["cache_creation"] * CACHE_CREATION_COST_PER_M / 1_000_000 +
        usage["cache_read"]     * CACHE_READ_COST_PER_M     / 1_000_000 +
        usage["output_tokens"]  * OUTPUT_COST_PER_M         / 1_000_000
    )


def color_for_pct(pct: float, no_color: bool) -> str:
    if no_color:
        return ""
    if pct >= 0.75:
        return RED
    if pct >= 0.50:
        return YELLOW
    return GREEN


def make_bar(pct: float, width: int, no_color: bool) -> str:
    clamped = min(1.0, max(0.0, pct))
    filled = round(clamped * width)
    bar = "█" * filled + "░" * (width - filled)
    if no_color:
        return bar
    c = color_for_pct(pct, no_color=False)
    return f"{c}{bar}{RESET}"


def peak_5h_messages(timestamps: list) -> int:
    if not timestamps:
        return 0
    import bisect
    sorted_ts = sorted(timestamps)
    window = timedelta(hours=5)
    peak = 0
    for i, start in enumerate(sorted_ts):
        j = bisect.bisect_left(sorted_ts, start + window, lo=i)
        peak = max(peak, j - i)
    return peak


def format_cost_context(total_value: float, months: float, no_color: bool) -> str:
    fee_100 = 100.0 * months
    fee_200 = 200.0 * months
    ratio_100 = total_value / fee_100 if fee_100 > 0 else 0
    ratio_200 = total_value / fee_200 if fee_200 > 0 else 0
    b = BOLD  if not no_color else ""
    d = DIM   if not no_color else ""
    r = RESET if not no_color else ""
    return (
        f"  ── Cost context {'─' * 43}\n"
        f"  {b}API / pay-as-you-go{r}     ${total_value:>8.2f}  ← actual charge if on API plan\n"
        f"  {b}Max $100/mo plan{r}         ${total_value:>8.2f}  API-equivalent benchmark (not a charge) · {ratio_100:.1f}x plan cost\n"
        f"  {b}Max $200/mo plan{r}         ${total_value:>8.2f}  API-equivalent benchmark (not a charge) · {ratio_200:.1f}x plan cost\n"
        f"  {d}Priced at Anthropic list rates (Sonnet 4) · approx. as of {RATE_LIMIT_DATE}{r}"
    )


# ── Data layer ─────────────────────────────────────────────────────────────────

def find_session_files(cutoff: Optional[datetime] = None) -> list:
    files = []
    if not PROJECTS_DIR.exists():
        return files
    for project_dir in PROJECTS_DIR.iterdir():
        if not project_dir.is_dir():
            continue
        for f in project_dir.glob("*.jsonl"):
            if cutoff is not None:
                mtime = datetime.fromtimestamp(os.path.getmtime(f), tz=timezone.utc)
                if mtime < cutoff:
                    continue
            files.append(f)
    return sorted(files, key=lambda f: os.path.getmtime(f))


def _parse_ts(raw: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except Exception:
        return None


def analyze_session_file(filepath: Path) -> tuple:
    usage = {"input_tokens": 0, "output_tokens": 0,
             "cache_creation": 0, "cache_read": 0, "messages": 0}
    first_ts: Optional[datetime] = None
    try:
        with open(filepath) as f:
            for line in f:
                try:
                    data = json.loads(line)
                    if first_ts is None and "timestamp" in data:
                        first_ts = _parse_ts(data["timestamp"])
                    if data.get("type") == "assistant" and "message" in data:
                        usage["messages"] += 1
                        mu = data["message"].get("usage", {})
                        usage["input_tokens"]   += mu.get("input_tokens", 0)
                        usage["output_tokens"]  += mu.get("output_tokens", 0)
                        usage["cache_creation"] += mu.get("cache_creation_input_tokens", 0)
                        usage["cache_read"]     += mu.get("cache_read_input_tokens", 0)
                except Exception:
                    pass
    except Exception:
        pass
    if first_ts is None:
        first_ts = datetime.fromtimestamp(os.path.getmtime(filepath), tz=timezone.utc)
    return usage, first_ts


def collect_message_timestamps(filepath: Path) -> list:
    """Returns a datetime for every assistant message in the file."""
    timestamps = []
    try:
        with open(filepath) as f:
            for line in f:
                try:
                    data = json.loads(line)
                    if data.get("type") == "assistant" and "timestamp" in data:
                        ts = _parse_ts(data["timestamp"])
                        if ts:
                            timestamps.append(ts)
                except Exception:
                    pass
    except Exception:
        pass
    return timestamps


def project_label(filepath: Path) -> str:
    parts = filepath.parent.name.lstrip("-").split("-")
    if len(parts) > 2:
        return "/".join(parts[2:][-3:])
    return filepath.parent.name[-20:]


def parse_window(arg: str) -> tuple:
    now = datetime.now(timezone.utc)
    a = arg.lower().strip()
    if a in ("all", "all-time", "alltime", "total"):
        return None, "All time"
    if a in ("24h", "today", "last 24 hours"):
        return now - timedelta(hours=24), "Last 24 hours"
    if a in ("7d", "7 days", "last 7 days", "week"):
        return now - timedelta(days=7), "Last 7 days"
    if a in ("30d", "30 days", "last 30 days", "month"):
        return now - timedelta(days=30), "Last 30 days"
    if a in ("90d", "90 days", "last 90 days", "quarter"):
        return now - timedelta(days=90), "Last 90 days"
    if a in ("monthly", "by month", "month breakdown"):
        return "monthly", "Monthly breakdown"
    return now - timedelta(hours=24), "Last 24 hours"


# ── Display helpers ────────────────────────────────────────────────────────────

def compute_peak_messages(files: list, cutoff: Optional[datetime]) -> int:
    all_ts = []
    for fp in files:
        msg_ts = collect_message_timestamps(fp)
        if cutoff:
            msg_ts = [ts for ts in msg_ts if ts >= cutoff]
        all_ts.extend(msg_ts)
    return peak_5h_messages(all_ts)


def _rate_bar(limit: int, peak: int, no_color: bool) -> str:
    """Bar fill = limit/peak (how far the limit reaches toward your usage).
    Color = red if over limit, yellow if within 25%, green if comfortable."""
    reach = limit / peak if peak > 0 else 1.0
    if peak > limit:
        c = RED if not no_color else ""
    elif reach < 0.75:
        c = YELLOW if not no_color else ""
    else:
        c = GREEN if not no_color else ""
    r = RESET if not no_color else ""
    filled = min(20, round(reach * 20))
    bar = "█" * filled + "░" * (20 - filled)
    return f"{c}{bar}{r}" if not no_color else bar


def _coverage_label(limit: int, peak: int, no_color: bool) -> str:
    if peak > limit:
        ratio = peak / limit
        c = RED if not no_color else ""
        r = RESET if not no_color else ""
        return f"{c}{ratio:.1f}× over limit{r}"
    pct = peak / limit * 100
    c = GREEN if not no_color else ""
    r = RESET if not no_color else ""
    return f"{c}{pct:.0f}% of limit  ✓{r}"


def format_rate_pressure(peak_msgs: int, no_color: bool) -> str:
    bar_5x  = _rate_bar(MAX_5X_MSGS_PER_5H,  peak_msgs, no_color)
    bar_20x = _rate_bar(MAX_20X_MSGS_PER_5H, peak_msgs, no_color)
    lbl_5x  = _coverage_label(MAX_5X_MSGS_PER_5H,  peak_msgs, no_color)
    lbl_20x = _coverage_label(MAX_20X_MSGS_PER_5H, peak_msgs, no_color)
    d  = DIM   if not no_color else ""
    r0 = RESET if not no_color else ""
    return (
        f"  ── Rate limit pressure (5-hr rolling window) ─────────────────────\n"
        f"  Peak burst:  {peak_msgs:,} msgs   Bar = how far each plan's limit reaches your peak\n\n"
        f"  Max $100/mo  [{bar_5x}]  limit {MAX_5X_MSGS_PER_5H}/5hr   {lbl_5x}\n"
        f"  Max $200/mo  [{bar_20x}]  limit {MAX_20X_MSGS_PER_5H}/5hr   {lbl_20x}\n"
        f"  {d}Published limits are for claude.ai web — Claude Code limits differ{r0}"
    )


# ── Run modes ──────────────────────────────────────────────────────────────────

def run_session(no_color: bool) -> None:
    files = find_session_files()
    if not files:
        print("\n  No session files found.\n")
        return
    fp = files[-1]
    usage, ts = analyze_session_file(fp)
    val = api_value(usage)
    b = BOLD  if not no_color else ""
    r = RESET if not no_color else ""
    W = 72
    print(f"\n{'═' * W}")
    print(f"  {b}CLAUDE CODE — CURRENT SESSION{r}")
    print(f"{'═' * W}")
    print(f"\n  Project:   {project_label(fp)}")
    print(f"  Session:   {fp.stem[:8]}…")
    print(f"  Started:   {ts.strftime('%Y-%m-%d %H:%M UTC') if ts else '?'}")
    print(f"\n  Messages:        {usage['messages']:,}")
    print(f"  Input tokens:    {usage['input_tokens']:,}")
    print(f"  Output tokens:   {usage['output_tokens']:,}")
    print(f"  Cache write:     {usage['cache_creation']:,}")
    print(f"  Cache read:      {usage['cache_read']:,}  {DIM if not no_color else ''}(cheap: $0.30/M){r}")
    print(f"\n  {b}API-equivalent value:  ${val:.4f}{r}\n")
    print(format_cost_context(val, months=1 / 30, no_color=no_color))
    print(f"\n{'═' * W}\n")


def run_window(cutoff: Optional[datetime], label: str, no_color: bool) -> None:
    files = find_session_files(cutoff)
    totals = {"input_tokens": 0, "output_tokens": 0,
              "cache_creation": 0, "cache_read": 0, "messages": 0}
    daily: dict = defaultdict(lambda: {"sessions": 0, "msgs": 0, "output": 0, "val": 0.0})

    for fp in files:
        usage, ts = analyze_session_file(fp)
        if usage["messages"] == 0:
            continue
        val = api_value(usage)
        for k in totals:
            totals[k] += usage[k]
        dk = ts.strftime("%m-%d") if ts else "??"
        daily[dk]["sessions"] += 1
        daily[dk]["msgs"]     += usage["messages"]
        daily[dk]["output"]   += usage["output_tokens"]
        daily[dk]["val"]      += val

    if not daily:
        print(f"\n  No sessions found for: {label}\n")
        return

    max_val = max(d["val"] for d in daily.values()) or 1.0
    b  = BOLD  if not no_color else ""
    r0 = RESET if not no_color else ""
    W  = 72
    print(f"\n{'═' * W}")
    print(f"  {b}CLAUDE CODE USAGE — {label.upper()}{r0}")
    print(f"{'═' * W}")
    print(f"\n  {'Date':<8} {'Sess':>5} {'Msgs':>7} {'Output':>12}  {'API Value':>9}  {'':10}")
    print(f"  {'─' * 68}")
    for dk in sorted(daily.keys()):
        d = daily[dk]
        bar = make_bar(d["val"] / max_val, 10, no_color)
        print(f"  {dk:<8} {d['sessions']:>5} {d['msgs']:>7,} {d['output']:>12,}  ${d['val']:>8.2f}  [{bar}]")

    total_val = api_value(totals)
    print(f"  {'─' * 82}")
    total_sessions = sum(d["sessions"] for d in daily.values())
    print(f"\n  Sessions: {total_sessions}   Messages: {totals['messages']:,}   Output: {totals['output_tokens']:,} tokens")
    print(f"\n  {b}API-equivalent value: ${total_val:.2f}{r0}\n")

    if cutoff:
        hours = (datetime.now(timezone.utc) - cutoff).total_seconds() / 3600
        months = hours / (24 * 30)
    else:
        months = 1.0

    print(format_cost_context(total_val, months, no_color))
    peak = compute_peak_messages(files, cutoff)
    print(f"\n{format_rate_pressure(peak, no_color)}")
    print(f"\n{'═' * W}\n")


def run_monthly(no_color: bool) -> None:
    files = find_session_files(cutoff=None)
    monthly: dict = defaultdict(lambda: {
        "input_tokens": 0, "output_tokens": 0, "cache_creation": 0,
        "cache_read": 0, "messages": 0, "sessions": 0,
    })
    for fp in files:
        usage, ts = analyze_session_file(fp)
        if usage["messages"] == 0:
            continue
        mk = ts.strftime("%Y-%m") if ts else "unknown"
        for k in ("input_tokens", "output_tokens", "cache_creation", "cache_read", "messages"):
            monthly[mk][k] += usage[k]
        monthly[mk]["sessions"] += 1

    b  = BOLD  if not no_color else ""
    d  = DIM   if not no_color else ""
    r0 = RESET if not no_color else ""
    W  = 76
    print(f"\n{'═' * W}")
    print(f"  {b}CLAUDE CODE USAGE — MONTHLY BREAKDOWN{r0}")
    print(f"{'═' * W}\n")
    print(f"  {'Month':<10} {'Sessions':>8} {'Messages':>10} {'API Value':>12}  {'vs $100':>8}  {'vs $200':>8}")
    print(f"  {'─' * 72}")

    grand = 0.0
    for month in sorted(monthly.keys()):
        m = monthly[month]
        val = api_value(m)
        grand += val
        r100 = val / 100
        r200 = val / 200
        bar = make_bar(min(r100, 1.0), 8, no_color)
        c100 = color_for_pct(r100, no_color)
        c200 = color_for_pct(r200, no_color)
        rst  = RESET if not no_color else ""
        print(f"  {month:<10} {m['sessions']:>8} {m['messages']:>10,}  ${val:>10.2f}"
              f"  [{bar}] {c100}{r100:.1f}x{rst}  {c200}{r200:.1f}x{rst}")

    print(f"  {'─' * 72}")
    print(f"\n  {b}Grand total: ${grand:.2f}{r0}\n")
    print(format_cost_context(grand, max(len(monthly), 1), no_color))
    peak = compute_peak_messages(files, cutoff=None)
    print(f"\n{format_rate_pressure(peak, no_color)}")
    print(f"\n{'═' * W}\n")


# ── Entry point ────────────────────────────────────────────────────────────────

def main() -> None:
    no_color = "--no-color" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--no-color"]

    if args and args[0] == "--setup":
        print("\n  --setup is no longer required. /cost works without configuration.")
        print("  Just run: /cost [24h|7d|30d|monthly|session|all]\n")
        return

    if args and args[0] == "session":
        run_session(no_color)
        return

    window_arg = " ".join(args) if args else "24h"
    cutoff, label = parse_window(window_arg)

    if cutoff == "monthly":
        run_monthly(no_color)
    else:
        run_window(cutoff, label, no_color)


if __name__ == "__main__":
    main()
