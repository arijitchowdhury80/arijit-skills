#!/usr/bin/env python3
"""Shared competitive intelligence engine for the Algolia CI skill.

The daily and weekly runners should stay thin. This module owns the source
registry, SQLite ledger, public-source fetching, signal normalization, scoring,
and report rendering so fixture runs can test output quality without live
collection or model calls.
"""

import difflib
import hashlib
import html
import json
import os
import re
import sqlite3
import subprocess
import textwrap
import time
from datetime import datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

import yaml


SKILL_DIR = Path(__file__).resolve().parent.parent
LOCAL_KNOWLEDGE_ROOT = Path("/Volumes/Data/Dropbox/AI-Development/Personal/Obsidian-Vault/MyOS/Projects/Competitive Intelligence/artifacts/competitive-research")
DEFAULT_RUNTIME_KNOWLEDGE_ROOT = Path("/opt/data/knowledge/obsidian/MyOS/Projects/Competitive Intelligence/artifacts/competitive-research")
DEFAULT_KNOWLEDGE_ROOT = DEFAULT_RUNTIME_KNOWLEDGE_ROOT if DEFAULT_RUNTIME_KNOWLEDGE_ROOT.exists() else LOCAL_KNOWLEDGE_ROOT
KNOWLEDGE_ROOT = Path(os.environ.get("COMPETITIVE_RESEARCH_OUTPUT_ROOT", str(DEFAULT_KNOWLEDGE_ROOT)))
SOURCES_FILE = SKILL_DIR / "references" / "sources.yaml"
RAW_DIR = KNOWLEDGE_ROOT / "raw"
BRIEFS_DIR = KNOWLEDGE_ROOT / "briefs"
REPORTS_DIR = KNOWLEDGE_ROOT / "reports"
DB_PATH = Path(os.environ.get("COMPETITIVE_RESEARCH_DB", str(KNOWLEDGE_ROOT / "ci.sqlite")))
ALGOLIA_DESIGN_SYSTEM_PATH = Path(os.environ.get(
    "ALGOLIA_DESIGN_SYSTEM_PATH",
    "/Volumes/Data/Dropbox/AI-Projects/Algolia-Design-System",
))
ALGOLIA_DESIGN_SYSTEM_FALLBACKS = [
    ALGOLIA_DESIGN_SYSTEM_PATH,
    Path("/Volumes/Data/Dropbox/AI-Development/Algolia-Design-System"),
]
HERMES_BIN = os.environ.get("HERMES_BIN", "/opt/hermes/.venv/bin/hermes")
SYNTHESIS_MODEL = os.environ.get("COMPETITIVE_RESEARCH_MODEL", "anthropic/claude-sonnet-4.6")

ACTION_OWNERS = [
    "Product",
    "Product Marketing",
    "Sales Enablement",
    "Partner Enablement",
    "Competitive Intelligence",
    "Executive Review",
]

SIGNAL_CATEGORIES = [
    "product_release",
    "changelog_docs_change",
    "pricing_packaging",
    "positioning_messaging",
    "customer_proof",
    "partnership_marketplace",
    "hiring_org_signal",
    "analyst_review_signal",
    "customer_community_voice",
    "seo_content_movement",
    "ai_visibility",
    "sales_relevant_objection",
    "algolia_baseline_comparison",
]

ALGOLIA_BASELINE = [
    {
        "competitor": "Algolia",
        "category": "algolia_baseline_comparison",
        "title": "Algolia MCP baseline",
        "summary": "Algolia has MCP offerings, including Productivity MCP and Public MCP.",
        "source_url": "https://www.algolia.com/doc/guides/model-context-protocol",
        "evidence": "Official Algolia MCP documentation describes Productivity MCP and Public MCP.",
        "action_owner": "Product Marketing",
        "confidence": 0.95,
        "impact": 0.65,
        "novelty": 0.2,
    },
    {
        "competitor": "Algolia",
        "category": "algolia_baseline_comparison",
        "title": "Algolia Public MCP server baseline",
        "summary": "Algolia documents a remote MCP server endpoint at mcp.algolia.com.",
        "source_url": "https://www.algolia.com/doc/guides/model-context-protocol/public-mcp",
        "evidence": "Official Algolia docs list the Public MCP server endpoint.",
        "action_owner": "Product Marketing",
        "confidence": 0.95,
        "impact": 0.6,
        "novelty": 0.2,
    },
]


class TextExtractor(HTMLParser):
    """Small HTML-to-text extractor that avoids adding heavy dependencies."""

    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self.parts: List[str] = []

    def handle_starttag(self, tag: str, attrs: Sequence[Tuple[str, Optional[str]]]) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self._skip += 1
        if tag in {"p", "li", "h1", "h2", "h3", "h4", "tr", "br", "section", "article"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg"} and self._skip:
            self._skip -= 1
        if tag in {"p", "li", "h1", "h2", "h3", "h4", "tr", "section", "article"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)

    def text(self) -> str:
        return normalize_text(" ".join(self.parts))


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def date_today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def ensure_dirs() -> None:
    for path in [RAW_DIR, BRIEFS_DIR, REPORTS_DIR, DB_PATH.parent]:
        path.mkdir(parents=True, exist_ok=True)


def normalize_text(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return clean_generated_text(text).strip()


def clean_generated_text(text: str) -> str:
    return (
        (text or "")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2192", "->")
        .replace("\u00a0", " ")
    )


def clean_synthesis_markdown(text: str) -> str:
    text = clean_generated_text(text)
    for marker in ["**Weekly competitive synthesis", "**Competitive pulse", "**Bottom line**"]:
        idx = text.find(marker)
        if idx > 0:
            return text[idx:].strip()
    return text.strip()


def content_hash(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def connect_db(db_path: Path = DB_PATH) -> sqlite3.Connection:
    ensure_dirs()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        create table if not exists sources (
          id integer primary key autoincrement,
          competitor text not null,
          tier integer,
          url text not null unique,
          source_type text,
          signal_type text,
          cadence text,
          priority integer default 3,
          enabled integer default 1,
          notes text,
          created_at text default current_timestamp,
          updated_at text default current_timestamp
        );

        create table if not exists snapshots (
          id integer primary key autoincrement,
          source_url text not null,
          fetched_at text not null,
          status text not null,
          http_status integer,
          content_hash text,
          content_text text,
          error text,
          foreign key(source_url) references sources(url)
        );

        create table if not exists signals (
          id integer primary key autoincrement,
          competitor text not null,
          category text not null,
          source_url text not null,
          source_type text,
          event_date text,
          detected_date text not null,
          title text not null,
          evidence_snippet text,
          summary text,
          confidence real default 0.6,
          novelty real default 0.5,
          impact real default 0.5,
          score real default 0.5,
          action_owner text default 'Competitive Intelligence',
          status text default 'new',
          raw_json text,
          created_at text default current_timestamp
        );

        create table if not exists synthesis_runs (
          id integer primary key autoincrement,
          cadence text not null,
          date_start text,
          date_end text,
          input_signal_ids text,
          markdown_path text,
          html_path text,
          quality_score real,
          created_at text default current_timestamp
        );

        create index if not exists idx_snapshots_url_time on snapshots(source_url, fetched_at);
        create index if not exists idx_signals_detected on signals(detected_date);
        create index if not exists idx_signals_competitor on signals(competitor);
        create index if not exists idx_signals_score on signals(score);
        """
    )
    conn.commit()


def load_sources(path: Path = SOURCES_FILE) -> Dict[str, Any]:
    with open(path) as f:
        return yaml.safe_load(f.read())


def source_type_to_signal(source_type: str, url: str = "") -> str:
    st = (source_type or "").lower()
    target = f"{st} {url.lower()}"
    if any(k in target for k in ["changelog", "release", "updates", "docs", "help", "github.com"]):
        return "changelog_docs_change"
    if "pricing" in target or "package" in target:
        return "pricing_packaging"
    if any(k in target for k in ["case", "customer", "story"]):
        return "customer_proof"
    if any(k in target for k in ["partner", "marketplace", "integration"]):
        return "partnership_marketplace"
    if any(k in target for k in ["press", "news-release", "prnewswire", "ir."]):
        return "product_release"
    if any(k in target for k in ["reddit", "hacker", "forum", "community"]):
        return "customer_community_voice"
    if any(k in target for k in ["analyst", "gartner", "forrester"]):
        return "analyst_review_signal"
    if any(k in target for k in ["blog", "content"]):
        return "seo_content_movement"
    if any(k in target for k in ["ai", "mcp", "agent", "chatgpt", "perplexity"]):
        return "ai_visibility"
    return "positioning_messaging"


def flatten_sources(config: Dict[str, Any]) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    for key, value in (config.get("sources") or {}).items():
        if key in {"industry", "community"}:
            for item in value or []:
                url = item.get("url")
                if not url:
                    continue
                competitor = item.get("name") or key.title()
                source_type = item.get("type", key)
                records.append({
                    "competitor": competitor,
                    "tier": 5 if key == "community" else 4,
                    "url": canonical_url(url),
                    "source_type": source_type,
                    "signal_type": item.get("signal_type") or source_type_to_signal(source_type, url),
                    "cadence": item.get("cadence", "weekly"),
                    "priority": int(item.get("priority", 4)),
                    "enabled": int(item.get("enabled", True)),
                    "notes": item.get("notes", ""),
                })
            continue

        if not isinstance(value, dict):
            continue
        competitor = value.get("company", key)
        tier = int(value.get("tier", 5))
        for item in value.get("urls", []) or []:
            url = item.get("url")
            if not url:
                continue
            source_type = item.get("type", "unknown")
            records.append({
                "competitor": competitor,
                "tier": tier,
                "url": canonical_url(url),
                "source_type": source_type,
                "signal_type": item.get("signal_type") or source_type_to_signal(source_type, url),
                "cadence": item.get("cadence", "weekly"),
                "priority": int(item.get("priority", 3)),
                "enabled": int(item.get("enabled", True)),
                "notes": item.get("notes", ""),
            })
    return records


def canonical_url(url: str) -> str:
    url = (url or "").strip()
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url.rstrip("/")


def upsert_sources(conn: sqlite3.Connection, records: Sequence[Dict[str, Any]]) -> None:
    active_urls = [record["url"] for record in records]
    for record in records:
        conn.execute(
            """
            insert into sources (competitor, tier, url, source_type, signal_type, cadence, priority, enabled, notes)
            values (:competitor, :tier, :url, :source_type, :signal_type, :cadence, :priority, :enabled, :notes)
            on conflict(url) do update set
              competitor=excluded.competitor,
              tier=excluded.tier,
              source_type=excluded.source_type,
              signal_type=excluded.signal_type,
              cadence=excluded.cadence,
              priority=excluded.priority,
              enabled=excluded.enabled,
              notes=excluded.notes,
              updated_at=current_timestamp
            """,
            record,
        )
    if active_urls:
        placeholders = ",".join("?" for _ in active_urls)
        conn.execute("update sources set enabled = 0, updated_at = current_timestamp where url not in (%s)" % placeholders, active_urls)
    conn.commit()


def get_sources(conn: sqlite3.Connection, limit: Optional[int] = None, types: Optional[Sequence[str]] = None) -> List[sqlite3.Row]:
    clauses = ["enabled = 1"]
    params: List[Any] = []
    if types:
        clauses.append("source_type in (%s)" % ",".join("?" for _ in types))
        params.extend(types)
    sql = "select * from sources where %s order by priority asc, tier asc, competitor asc" % " and ".join(clauses)
    if limit:
        sql += " limit ?"
        params.append(limit)
    return list(conn.execute(sql, params))


def fetch_url(url: str, timeout: int = 25) -> Dict[str, Any]:
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; CompetitiveResearch/2.0)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,*/*;q=0.7",
        },
    )
    try:
        with urlopen(req, timeout=timeout) as response:
            raw = response.read(1_500_000)
            charset = response.headers.get_content_charset() or "utf-8"
            body = raw.decode(charset, errors="replace")
            if "<html" in body[:1000].lower() or "<body" in body[:5000].lower():
                parser = TextExtractor()
                parser.feed(body)
                text = parser.text()
            else:
                text = normalize_text(body)
            return {
                "status": "ok",
                "http_status": getattr(response, "status", 200),
                "text": text[:120000],
                "error": None,
            }
    except Exception as exc:
        return {"status": "error", "http_status": None, "text": "", "error": str(exc)[:500]}


def latest_snapshot(conn: sqlite3.Connection, url: str) -> Optional[sqlite3.Row]:
    return conn.execute(
        "select * from snapshots where source_url = ? order by fetched_at desc, id desc limit 1",
        (url,),
    ).fetchone()


def save_snapshot(conn: sqlite3.Connection, source_url: str, fetch: Dict[str, Any]) -> int:
    text = fetch.get("text") or ""
    cur = conn.execute(
        """
        insert into snapshots (source_url, fetched_at, status, http_status, content_hash, content_text, error)
        values (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            source_url,
            now_iso(),
            fetch.get("status", "unknown"),
            fetch.get("http_status"),
            content_hash(text) if text else None,
            text,
            fetch.get("error"),
        ),
    )
    conn.commit()
    return int(cur.lastrowid)


def diff_summary(old_text: str, new_text: str, max_lines: int = 14) -> str:
    old_lines = split_signal_lines(old_text)
    new_lines = split_signal_lines(new_text)
    diff = []
    for line in difflib.unified_diff(old_lines, new_lines, n=1, lineterm=""):
        if line.startswith("+") and not line.startswith("+++"):
            cleaned = line[1:].strip()
            if is_boilerplate_diff(cleaned):
                continue
            if cleaned and len(cleaned) > 20:
                diff.append(cleaned)
        if len(diff) >= max_lines:
            break
    return " | ".join(diff)[:1200]


def is_boilerplate_diff(text: str) -> bool:
    lower = normalize_text(text).lower()
    if not lower:
        return True
    nav_markers = [
        "contact us login",
        "login apac eu us uk canada",
        "partners rfp/rfi company",
        "facebook instagram linkedin",
        "privacy at",
        "schedule a demo",
        "product tours",
        "toggle navigation",
        "sign in appearance settings",
    ]
    marker_count = sum(1 for marker in nav_markers if marker in lower)
    if marker_count >= 2:
        return True
    if re.search(r"\bcareers?\s+\d+\b", lower) and marker_count >= 1:
        return True
    if len(lower) > 500 and marker_count >= 1:
        return True
    return False


def is_relevant_community_signal(text: str) -> bool:
    lower = normalize_text(text).lower()
    keywords = [
        "algolia", "coveo", "bloomreach", "constructor", "vertex ai search",
        "elastic enterprise search", "meilisearch", "typesense", "lucidworks",
        "perplexity", "chatgpt search", "site search", "ecommerce search",
        "product discovery", "search relevance", "mcp", "agentic search",
    ]
    return any(keyword in lower for keyword in keywords)


def split_signal_lines(text: str) -> List[str]:
    chunks = re.split(r"(?<=[.!?])\s+|\s{2,}", normalize_text(text))
    return [c.strip() for c in chunks if len(c.strip()) > 20][:800]


def build_signal(
    competitor: str,
    category: str,
    source_url: str,
    source_type: str,
    title: str,
    evidence: str,
    summary: str,
    detected_date: str,
    event_date: Optional[str] = None,
    novelty: float = 0.5,
    confidence: float = 0.65,
    impact: float = 0.5,
    raw: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    category = category if category in SIGNAL_CATEGORIES else source_type_to_signal(category, source_url)
    action_owner = infer_action_owner(category, title + " " + summary)
    score = round((confidence * 0.25) + (novelty * 0.3) + (impact * 0.45), 3)
    return {
        "competitor": competitor or infer_competitor_from_url(source_url),
        "category": category,
        "source_url": canonical_url(source_url),
        "source_type": source_type,
        "event_date": event_date,
        "detected_date": detected_date,
        "title": clean_title(title),
        "evidence_snippet": normalize_text(evidence)[:900],
        "summary": normalize_text(summary)[:900],
        "confidence": round(float(confidence), 3),
        "novelty": round(float(novelty), 3),
        "impact": round(float(impact), 3),
        "score": score,
        "action_owner": action_owner,
        "status": "new",
        "raw_json": json.dumps(raw or {}, default=str)[:8000],
    }


def clean_title(title: str) -> str:
    title = normalize_text(title)
    if not title:
        return "Untitled competitive signal"
    return title[:180]


def infer_competitor_from_url(url: str) -> str:
    host = urlparse(url).netloc.lower().replace("www.", "")
    labels = {
        "coveo": "Coveo",
        "bloomreach": "Bloomreach",
        "constructor": "Constructor",
        "google": "Google Vertex AI Search",
        "elastic": "Elastic",
        "meilisearch": "Meilisearch",
        "typesense": "Typesense",
        "perplexity": "Perplexity AI",
        "openai": "OpenAI / ChatGPT",
        "algolia": "Algolia",
    }
    for key, label in labels.items():
        if key in host:
            return label
    return host or "Unknown"


def infer_category(text: str, source_type: str = "", url: str = "") -> str:
    target = f"{text} {source_type} {url}".lower()
    if any(k in target for k in ["review", "best alternative", "alternatives", " vs "]) and "pricing" not in url.lower():
        return "seo_content_movement"
    if any(k in target for k in ["pricing", "package", "tier", "cost", "quote"]):
        return "pricing_packaging"
    if any(k in target for k in ["mcp", "agent", "chatgpt", "claude", "perplexity", "gemini", "ai search"]):
        return "ai_visibility"
    if any(k in target for k in ["partner", "marketplace", "co-sell", "integration", "salesforce", "adobe", "aws", "azure"]):
        return "partnership_marketplace"
    if any(k in target for k in ["case study", "customer", "selected", "chooses", "win", "logo"]):
        return "customer_proof"
    if any(k in target for k in ["release", "launch", "announced", "generally available", "feature", "product"]):
        return "product_release"
    if any(k in target for k in ["docs", "documentation", "changelog", "github", "release notes"]):
        return "changelog_docs_change"
    if any(k in target for k in ["reddit", "hacker news", "forum", "complaint", "review"]):
        return "customer_community_voice"
    if any(k in target for k in ["gartner", "forrester", "analyst", "peer insights", "g2", "trustradius"]):
        return "analyst_review_signal"
    if any(k in target for k in ["seo", "keyword", "content", "blog", "rank"]):
        return "seo_content_movement"
    return source_type_to_signal(source_type, url)


def infer_action_owner(category: str, text: str) -> str:
    target = f"{category} {text}".lower()
    if category in {"product_release", "changelog_docs_change"}:
        return "Product"
    if category in {"positioning_messaging", "seo_content_movement", "ai_visibility", "algolia_baseline_comparison"}:
        return "Product Marketing"
    if category in {"pricing_packaging", "sales_relevant_objection", "customer_proof", "analyst_review_signal"}:
        return "Sales Enablement"
    if category == "partnership_marketplace":
        return "Partner Enablement"
    if any(k in target for k in ["funding", "acquired", "market share", "category", "gartner"]):
        return "Executive Review"
    return "Competitive Intelligence"


def infer_event_date(item: Dict[str, Any], fallback: str) -> str:
    for key in ["date", "published_date", "published", "event_date"]:
        val = item.get(key)
        if val:
            return str(val)[:10]
    text = json.dumps(item, default=str)
    match = re.search(r"(20\d{2}-\d{2}-\d{2})", text)
    if match:
        return match.group(1)
    match = re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},\s+20\d{2}", text)
    if match:
        return match.group(0)
    return fallback


def score_impact(category: str, source_type: str, priority: int, title: str) -> float:
    base = 0.45
    if priority <= 1:
        base += 0.18
    elif priority == 2:
        base += 0.1
    if category in {"pricing_packaging", "customer_proof", "partnership_marketplace", "ai_visibility"}:
        base += 0.15
    if source_type in {"press", "changelog", "product", "pricing", "case_study"}:
        base += 0.08
    if any(k in title.lower() for k in ["launch", "selected", "announces", "generally available", "pricing", "mcp"]):
        base += 0.08
    if any(k in title.lower() for k in ["review", "best alternative", "alternatives", " vs "]):
        base -= 0.16
    return min(base, 0.95)


def competitor_priority_boost(competitor: str) -> float:
    if competitor in {"Coveo", "Bloomreach", "Constructor", "Google Vertex AI Search"}:
        return 0.09
    if competitor in {"Elastic", "Lucidworks", "Yext", "Algonomy"}:
        return 0.04
    if competitor in {"Meilisearch", "Typesense"}:
        return -0.02
    if competitor == "Algolia":
        return -0.08
    return 0.0


def source_authority_boost(url: str) -> float:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    if "ir.coveo.com" in host or "prnewswire.com" in host:
        return 0.1
    if any(k in path for k in ["/news", "/press", "/releases", "/customers", "/case"]):
        return 0.07
    if "github.com" in host and "releases" in path:
        return 0.05
    if "/blog" in path and any(k in path for k in ["review", "alternative", "vs"]):
        return -0.14
    return 0.0


def insert_signal(conn: sqlite3.Connection, signal: Dict[str, Any]) -> int:
    cur = conn.execute(
        """
        insert into signals (
          competitor, category, source_url, source_type, event_date, detected_date,
          title, evidence_snippet, summary, confidence, novelty, impact, score,
          action_owner, status, raw_json
        ) values (
          :competitor, :category, :source_url, :source_type, :event_date, :detected_date,
          :title, :evidence_snippet, :summary, :confidence, :novelty, :impact, :score,
          :action_owner, :status, :raw_json
        )
        """,
        signal,
    )
    conn.commit()
    return int(cur.lastrowid)


def insert_signals(conn: sqlite3.Connection, signals: Sequence[Dict[str, Any]]) -> List[int]:
    ids = []
    for signal in signals:
        ids.append(insert_signal(conn, signal))
    return ids


def collect_direct_sources(conn: sqlite3.Connection, limit: Optional[int] = None) -> Dict[str, Any]:
    rows = get_sources(conn, limit=limit)
    created_signals = []
    errors = []
    snapshots = 0
    for row in rows:
        url = row["url"]
        previous = latest_snapshot(conn, url)
        fetch = fetch_url(url)
        save_snapshot(conn, url, fetch)
        snapshots += 1
        if fetch["status"] != "ok":
            errors.append({"url": url, "error": fetch.get("error")})
            continue
        new_text = fetch.get("text", "")
        old_text = previous["content_text"] if previous and previous["status"] == "ok" else ""
        new_hash = content_hash(new_text)
        old_hash = previous["content_hash"] if previous else None
        if previous and old_hash == new_hash:
            continue
        evidence = diff_summary(old_text, new_text) if old_text else first_evidence(new_text)
        if not evidence:
            continue
        if old_text and row["source_type"] == "forum" and not is_relevant_community_signal(evidence):
            continue
        category = row["signal_type"] or source_type_to_signal(row["source_type"], url)
        novelty = 0.85 if old_text else 0.35
        title = "%s %s %s" % (
            row["competitor"],
            "changed" if old_text else "baseline captured",
            row["source_type"] or "source",
        )
        summary = "%s public %s source %s." % (
            row["competitor"],
            row["source_type"] or "owned",
            "changed since the previous snapshot" if old_text else "was captured as a baseline for future diffs",
        )
        signal = build_signal(
            competitor=row["competitor"],
            category=category,
            source_url=url,
            source_type=row["source_type"],
            title=title,
            evidence=evidence,
            summary=summary,
            detected_date=date_today(),
            event_date=date_today(),
            novelty=novelty,
            confidence=0.72,
            impact=score_impact(category, row["source_type"], row["priority"], title),
            raw={"collector": "direct_fetch", "source": dict(row), "baseline": not bool(old_text)},
        )
        created_signals.append(signal)
    ids = insert_signals(conn, created_signals)
    return {"snapshots": snapshots, "signals": len(ids), "errors": errors, "signal_ids": ids}


def first_evidence(text: str) -> str:
    lines = split_signal_lines(text)
    return " | ".join(lines[:4])[:1200]


def run_parallel_search(query: str, max_results: int = 5, timeout: int = 60) -> List[Dict[str, Any]]:
    try:
        result = subprocess.run(
            [
                "parallel-cli", "search", query,
                "--json", "--max-results", str(max_results),
                "--mode", "one-shot",
            ],
            capture_output=True, text=True, timeout=timeout,
        )
        if result.returncode != 0:
            return []
        data = json.loads(result.stdout)
        return data.get("results", []) if isinstance(data, dict) else []
    except Exception:
        return []


def check_parallel_cli() -> bool:
    try:
        result = subprocess.run(["parallel-cli", "auth"], capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except Exception:
        return False


def check_monitors() -> List[Dict[str, Any]]:
    try:
        result = subprocess.run(["parallel-cli", "monitor", "list", "--json"], capture_output=True, text=True, timeout=15)
        if result.returncode != 0:
            return []
        monitors = json.loads(result.stdout)
        alerts: List[Dict[str, Any]] = []
        for monitor in monitors if isinstance(monitors, list) else monitors.get("monitors", []):
            monitor_id = monitor.get("id") or monitor.get("monitor_id")
            if not monitor_id:
                continue
            events_result = subprocess.run(
                ["parallel-cli", "monitor", "events", monitor_id, "--json"],
                capture_output=True, text=True, timeout=15,
            )
            if events_result.returncode != 0:
                continue
            events = json.loads(events_result.stdout)
            if isinstance(events, list):
                alerts.extend(events)
            elif isinstance(events, dict):
                alerts.extend(events.get("events", []))
        return alerts
    except Exception:
        return []


def fixture_to_signals(fixture_path: Path, detected_date: Optional[str] = None) -> List[Dict[str, Any]]:
    data = json.loads(Path(fixture_path).read_text())
    detected = detected_date or data.get("date") or date_today()
    signals: List[Dict[str, Any]] = []
    for key, source_type in [
        ("competitor_moves", "search_competitor_move"),
        ("industry_signals", "search_industry_signal"),
        ("ai_threats", "search_ai_threat"),
    ]:
        for item in data.get(key, []) or []:
            url = canonical_url(item.get("url") or item.get("link") or "")
            if not url:
                continue
            title = item.get("title") or url
            excerpts = item.get("excerpts") or []
            evidence = excerpts[0] if excerpts else item.get("snippet", "")
            query = item.get("query", "")
            category = infer_category(f"{title} {evidence} {query}", source_type, url)
            competitor = infer_competitor_from_url(url)
            impact = score_impact(category, source_type, 2 if key == "competitor_moves" else 3, title)
            impact = max(0.1, min(0.95, impact + competitor_priority_boost(competitor) + source_authority_boost(url)))
            signals.append(build_signal(
                competitor=competitor,
                category=category,
                source_url=url,
                source_type=source_type,
                title=title,
                evidence=evidence,
                summary=summarize_search_item(title, evidence, query),
                detected_date=detected,
                event_date=infer_event_date(item, detected),
                novelty=0.7 if key == "competitor_moves" else 0.55,
                confidence=0.68 if url else 0.4,
                impact=impact,
                raw={"collector": "fixture_replay", "query": query, "item": item},
            ))
    for baseline in ALGOLIA_BASELINE:
        signals.append(build_signal(
            competitor=baseline["competitor"],
            category=baseline["category"],
            source_url=baseline["source_url"],
            source_type="official_algolia_baseline",
            title=baseline["title"],
            evidence=baseline["evidence"],
            summary=baseline["summary"],
            detected_date=detected,
            event_date=detected,
            novelty=baseline["novelty"],
            confidence=baseline["confidence"],
            impact=baseline["impact"],
            raw={"collector": "algolia_baseline"},
        ))
    return signals


def summarize_search_item(title: str, evidence: str, query: str) -> str:
    evidence = clean_evidence(evidence)
    if evidence:
        return "Search query '%s' surfaced this source: %s" % (query, evidence[:260])
    return "%s surfaced from query '%s'." % (clean_title(title), query)


def clean_evidence(text: str) -> str:
    text = normalize_text(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1", text)
    text = re.sub(r"^.*?(Coveo Announces Hosted MCP Server)", r"\1", text, flags=re.I)
    text = re.sub(r"Press Releases Banner.*?Email Alerts\s*", "", text, flags=re.I)
    text = re.sub(r"Home\s+-\s+[^-]+-\s+", "", text, flags=re.I)
    text = re.sub(r"Download as PDF\s*", "", text, flags=re.I)
    text = re.sub(r"\s[#*_`\\]+", " ", text)
    text = re.sub(r"#+\s*", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+", text)
    clean_parts = [p for p in parts if len(p) > 30 and not p.lower().startswith(("home ", "overview ", "news & events"))]
    return " ".join(clean_parts[:2])[:420] if clean_parts else text[:420]


def collect_parallel_searches(conn: sqlite3.Connection, config: Dict[str, Any], max_results: int = 5) -> Dict[str, Any]:
    created = []
    errors = []
    for group, queries in (config.get("daily_queries") or {}).items():
        for query in queries or []:
            results = run_parallel_search(query, max_results=max_results)
            if not results:
                errors.append({"query": query, "error": "no_results_or_parallel_failure"})
                continue
            fixture_like = {"date": date_today(), group: results}
            temp_path = RAW_DIR / ("parallel_%s_%s.json" % (group, int(time.time() * 1000)))
            temp_path.write_text(json.dumps(fixture_like, indent=2, default=str))
            signals = fixture_to_signals(temp_path, detected_date=date_today())
            temp_path.unlink(missing_ok=True)
            for signal in signals:
                if signal["source_type"] == "official_algolia_baseline":
                    continue
                signal["raw_json"] = json.dumps({"collector": "parallel_search", "query": query, "group": group}, default=str)
                created.append(signal)
    ids = insert_signals(conn, created)
    return {"signals": len(ids), "errors": errors, "signal_ids": ids}


def monitor_events_to_signals(conn: sqlite3.Connection, events: Sequence[Dict[str, Any]], detected_date: Optional[str] = None) -> Dict[str, Any]:
    detected = detected_date or date_today()
    signals = []
    for event in events:
        url = canonical_url(event.get("url") or event.get("source_url") or event.get("link") or "")
        if not url:
            continue
        title = event.get("title") or event.get("name") or "Monitor alert"
        text = normalize_text(event.get("summary") or event.get("content") or json.dumps(event, default=str))
        category = infer_category(f"{title} {text}", "monitor_alert", url)
        signals.append(build_signal(
            competitor=infer_competitor_from_url(url),
            category=category,
            source_url=url,
            source_type="monitor_alert",
            title=title,
            evidence=text[:900],
            summary="Monitor alert detected a public source change.",
            detected_date=detected,
            event_date=detected,
            novelty=0.9,
            confidence=0.62,
            impact=score_impact(category, "monitor_alert", 2, title),
            raw={"collector": "parallel_monitor", "event": event},
        ))
    ids = insert_signals(conn, signals)
    return {"signals": len(ids), "signal_ids": ids}


def get_signals(
    conn: sqlite3.Connection,
    date_start: Optional[str] = None,
    date_end: Optional[str] = None,
    limit: int = 40,
    min_score: float = 0.0,
) -> List[sqlite3.Row]:
    clauses = ["score >= ?", "coalesce(status, 'new') != 'ignored'"]
    params: List[Any] = [min_score]
    if date_start:
        clauses.append("detected_date >= ?")
        params.append(date_start)
    if date_end:
        clauses.append("detected_date <= ?")
        params.append(date_end)
    sql = """
        select * from signals
        where %s
        order by score desc, novelty desc, impact desc, id desc
        limit ?
    """ % " and ".join(clauses)
    params.append(limit)
    return list(conn.execute(sql, params))


def get_signal_counts(conn: sqlite3.Connection, date_start: Optional[str], date_end: Optional[str]) -> Dict[str, Any]:
    where = ["coalesce(status, 'new') != 'ignored'"]
    params: List[Any] = []
    if date_start:
        where.append("detected_date >= ?")
        params.append(date_start)
    if date_end:
        where.append("detected_date <= ?")
        params.append(date_end)
    suffix = "where " + " and ".join(where) if where else ""
    rows = conn.execute(
        "select action_owner, count(*) c from signals %s group by action_owner order by c desc" % suffix,
        params,
    ).fetchall()
    category_rows = conn.execute(
        "select category, count(*) c from signals %s group by category order by c desc" % suffix,
        params,
    ).fetchall()
    total = conn.execute("select count(*) c from signals %s" % suffix, params).fetchone()["c"]
    return {
        "total": total,
        "by_owner": {row["action_owner"]: row["c"] for row in rows},
        "by_category": {row["category"]: row["c"] for row in category_rows},
    }


def get_source_inventory(conn: sqlite3.Connection) -> Dict[str, Any]:
    rows = conn.execute(
        """
        select competitor, source_type, count(*) c
        from sources
        where enabled = 1
        group by competitor, source_type
        order by competitor, source_type
        """
    ).fetchall()
    by_competitor: Dict[str, int] = {}
    by_type: Dict[str, int] = {}
    for row in rows:
        by_competitor[row["competitor"]] = by_competitor.get(row["competitor"], 0) + int(row["c"])
        by_type[row["source_type"]] = by_type.get(row["source_type"], 0) + int(row["c"])
    return {
        "enabled_sources": sum(by_competitor.values()),
        "by_competitor": by_competitor,
        "by_source_type": by_type,
    }


def get_source_coverage(conn: sqlite3.Connection, date_start: str, date_end: str) -> Dict[str, Any]:
    sources = conn.execute(
        """
        select competitor, tier, url, source_type, signal_type, cadence, priority, enabled
        from sources
        where enabled = 1
        order by priority asc, tier asc, competitor asc, source_type asc
        """
    ).fetchall()
    rows: List[Dict[str, Any]] = []
    by_competitor: Dict[str, Dict[str, int]] = {}
    by_type: Dict[str, Dict[str, int]] = {}
    totals = {
        "enabled_sources": len(sources),
        "checked_sources": 0,
        "successful_sources": 0,
        "failed_sources": 0,
        "missing_sources": 0,
        "signal_sources": 0,
        "baseline_signal_sources": 0,
        "changed_signal_sources": 0,
        "material_signal_sources": 0,
        "snapshots_in_window": 0,
        "signals_in_window": 0,
    }

    def bump(bucket: Dict[str, Dict[str, int]], key: str, status: str) -> None:
        label = key or "Unknown"
        if label not in bucket:
            bucket[label] = {"enabled": 0, "checked": 0, "ok": 0, "error": 0, "missing": 0, "signals": 0, "changed": 0}
        bucket[label]["enabled"] += 1
        if status != "missing":
            bucket[label]["checked"] += 1
        if status == "ok":
            bucket[label]["ok"] += 1
        elif status == "error":
            bucket[label]["error"] += 1
        else:
            bucket[label]["missing"] += 1

    for source in sources:
        url = source["url"]
        window_snapshot = conn.execute(
            """
            select *
            from snapshots
            where source_url = ?
              and date(fetched_at) between date(?) and date(?)
            order by fetched_at desc, id desc
            limit 1
            """,
            (url, date_start, date_end),
        ).fetchone()
        latest = window_snapshot or latest_snapshot(conn, url)
        snapshot_count = conn.execute(
            """
            select count(*) c
            from snapshots
            where source_url = ?
              and date(fetched_at) between date(?) and date(?)
            """,
            (url, date_start, date_end),
        ).fetchone()["c"]
        signal_rows = conn.execute(
            """
            select *
            from signals
            where source_url = ?
              and date(detected_date) between date(?) and date(?)
              and coalesce(status, 'new') != 'ignored'
            order by score desc, id desc
            """,
            (url, date_start, date_end),
        ).fetchall()
        signal_count = len(signal_rows)
        baseline_count = sum(1 for signal in signal_rows if signal_is_baseline(dict(signal)))
        changed_count = signal_count - baseline_count
        material_count = sum(
            1 for signal in signal_rows
            if not signal_is_baseline(dict(signal)) and float(signal["score"] or 0) >= 0.3
        )
        if window_snapshot:
            status = window_snapshot["status"] or "unknown"
            totals["checked_sources"] += 1
            totals["snapshots_in_window"] += int(snapshot_count)
            if status == "ok":
                totals["successful_sources"] += 1
            else:
                totals["failed_sources"] += 1
        else:
            status = "missing"
            totals["missing_sources"] += 1
        if signal_count:
            totals["signal_sources"] += 1
            totals["signals_in_window"] += signal_count
        if baseline_count:
            totals["baseline_signal_sources"] += 1
        if changed_count:
            totals["changed_signal_sources"] += 1
        if material_count:
            totals["material_signal_sources"] += 1
        bump(by_competitor, source["competitor"], status if status == "ok" else ("error" if status != "missing" else "missing"))
        bump(by_type, source["source_type"], status if status == "ok" else ("error" if status != "missing" else "missing"))
        if signal_count:
            by_competitor[source["competitor"]]["signals"] += signal_count
            by_type[source["source_type"]]["signals"] += signal_count
        if changed_count:
            by_competitor[source["competitor"]]["changed"] += changed_count
            by_type[source["source_type"]]["changed"] += changed_count
        rows.append({
            "competitor": source["competitor"],
            "tier": source["tier"],
            "url": url,
            "source_type": source["source_type"],
            "signal_type": source["signal_type"],
            "cadence": source["cadence"],
            "priority": source["priority"],
            "status": status,
            "checked_in_window": bool(window_snapshot),
            "snapshots_in_window": int(snapshot_count),
            "last_fetched_at": latest["fetched_at"] if latest else None,
            "http_status": latest["http_status"] if latest else None,
            "error": latest["error"] if latest else None,
            "signal_count": signal_count,
            "baseline_signal_count": baseline_count,
            "changed_signal_count": changed_count,
            "material_signal_count": material_count,
        })
    return {
        "date_start": date_start,
        "date_end": date_end,
        "totals": totals,
        "by_competitor": by_competitor,
        "by_source_type": by_type,
        "sources": rows,
    }


def source_ledger(signals: Sequence[sqlite3.Row], limit: int = 20) -> List[Dict[str, str]]:
    rows = []
    seen = set()
    for signal in signals:
        url = signal["source_url"]
        if not url or url in seen:
            continue
        seen.add(url)
        rows.append({
            "id": "S%d" % (len(rows) + 1),
            "competitor": signal["competitor"],
            "category": signal["category"],
            "title": signal["title"],
            "url": url,
            "evidence": signal["evidence_snippet"] or "",
        })
        if len(rows) >= limit:
            break
    return rows


def signal_is_daily_material(signal: Dict[str, Any]) -> bool:
    if not signal.get("source_url") or not signal.get("title"):
        return False
    if signal.get("category") == "algolia_baseline_comparison":
        return False
    if str(signal.get("competitor", "")).lower() == "algolia":
        return False
    try:
        return float(signal.get("score", 0)) >= 0.3
    except (TypeError, ValueError):
        return False


def signal_is_baseline(signal: Dict[str, Any]) -> bool:
    return (
        signal.get("category") == "algolia_baseline_comparison"
        or signal.get("source_type") == "official_algolia_baseline"
        or str(signal.get("competitor", "")).lower() == "algolia"
    )


def build_synthesis_packet(conn: sqlite3.Connection, cadence: str, date_start: str, date_end: str, limit: int = 18) -> Dict[str, Any]:
    signals = get_signals(conn, date_start=date_start, date_end=date_end, limit=limit, min_score=0.3)
    all_signals = get_signals(conn, date_start=date_start, date_end=date_end, limit=5000, min_score=0.0)
    if cadence == "daily":
        signals = [row for row in signals if signal_is_daily_material(dict(row))]
    counts = get_signal_counts(conn, date_start, date_end)
    return {
        "cadence": cadence,
        "date_start": date_start,
        "date_end": date_end,
        "counts": counts,
        "source_inventory": get_source_inventory(conn),
        "source_coverage": get_source_coverage(conn, date_start, date_end),
        "signals": [dict(row) for row in signals],
        "all_signals": [dict(row) for row in all_signals],
        "source_ledger": source_ledger(all_signals),
    }


def build_daily_prompt(packet: Dict[str, Any]) -> str:
    prompt_packet = {k: v for k, v in packet.items() if k != "all_signals"}
    return """You are Athena, writing an Algolia competitive intelligence pulse for Arijit.

Write a concise, source-backed decision brief from the structured signal ledger below. Do not write a research dump.

Use exactly these Markdown sections:
**Competitive pulse - {date_end}**
**Bottom line**
**Recommended action**
**Evidence**
**Watch trigger**
**Research coverage**

Rules:
- 450 words maximum.
- Every material claim must link to a source URL from the signal ledger.
- Pick one action owner from Product, Product Marketing, Sales Enablement, Partner Enablement, Competitive Intelligence, or Executive Review.
- Be explicit about confidence.
- Do not say Algolia lacks MCP. Algolia has MCP; compare packaging, adoption, positioning, distribution, or proof.
- No tables. No emoji. Use ASCII hyphens only.
- If evidence is weak, say what is unknown and what internal validation is needed.

Signal ledger:
{packet}
""".format(date_end=packet["date_end"], packet=json.dumps(prompt_packet, indent=2, default=str)[:18000])


def build_weekly_prompt(packet: Dict[str, Any]) -> str:
    prompt_packet = {k: v for k, v in packet.items() if k != "all_signals"}
    return """You are Athena, writing the weekly Algolia competitive intelligence synthesis for Arijit.

Write pattern-first analysis from the signal ledger. Do not recap day by day.

Use exactly these Markdown sections:
**Weekly competitive synthesis - {date_start} to {date_end}**
**What changed**
**Strategic pattern**
**Recommended actions by owner**
**Battlecard updates**
**Coverage gaps**

Rules:
- 900 words maximum.
- Return only the final Markdown report. Do not include reasoning notes, preambles, or statements about what you are about to do.
- Every material claim must link to a source URL from the signal ledger.
- Group recommendations by owner.
- Separate confirmed fact, public-evidence inference, and unknown.
- Coverage gaps must be supported by the packet. Do not say a competitor or source type is not configured if it appears in source_inventory. If it has no stored signal in this window, say "no stored signal this week" instead.
- Use source_coverage to distinguish collection health from market quiet. If a source was checked successfully and produced no changed signal, call it quiet. If it was not checked, call it missing coverage. If it failed, call it collection failure.
- Baseline captures are not competitive moves. If all signals are baselines, say this is a setup report and do not recommend battlecard changes.
- No tables. No emoji. Use ASCII hyphens only.

Signal ledger:
{packet}
""".format(
        date_start=packet["date_start"],
        date_end=packet["date_end"],
        packet=json.dumps(prompt_packet, indent=2, default=str)[:22000],
    )


def synthesize_with_hermes(prompt: str, timeout: int = 600) -> str:
    result = subprocess.run(
        [HERMES_BIN, "chat", "-q", prompt, "-m", SYNTHESIS_MODEL, "--quiet"],
        capture_output=True, text=True, timeout=timeout,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr[:800])
    lines = [line for line in result.stdout.splitlines() if not line.startswith("session_id:")]
    return clean_synthesis_markdown("\n".join(lines).strip())


def quiet_day_evidence(packet: Dict[str, Any]) -> str:
    coverage = packet.get("source_coverage") or {}
    failed = [
        source for source in coverage.get("sources", [])
        if source.get("status") != "ok"
    ][:3]
    if failed:
        return "\n".join(
            "- **{competitor}:** [{source_type}]({url}) returned `{status}`; {reason}".format(
                competitor=source.get("competitor", "Unknown"),
                source_type=source.get("source_type", "source"),
                url=source.get("url", ""),
                status=source.get("status", "error"),
                reason=(source.get("error") or "collection failed")[:180],
            )
            for source in failed
        )
    ledger = packet.get("source_ledger", [])[:3]
    if ledger:
        return "\n".join(
            "- **{competitor}:** [{title}]({url}) was checked with no material changed signal.".format(
                competitor=row.get("competitor", "Unknown"),
                title=row.get("title", "Source"),
                url=row.get("url", ""),
            )
            for row in ledger
        )
    return "- No material changed signal was available in the current ledger window."


def synthesize_local(packet: Dict[str, Any], cadence: str = "daily") -> str:
    signals = packet.get("signals", [])
    if not signals:
        if cadence == "weekly":
            return """**Weekly competitive synthesis - {date_start} to {date_end}**

**What changed**

No material public signals were stored in the ledger for this period.

**Strategic pattern**

No pattern is strong enough to act on.

**Recommended actions by owner**

- **Competitive Intelligence:** Review source coverage and confirm collectors are running.

**Battlecard updates**

No battlecard update recommended.

**Coverage gaps**

No source-backed signals available for this period.
""".format(**packet)
        coverage_totals = (packet.get("source_coverage") or {}).get("totals", {})
        return """**Competitive pulse - {date_end}**

**Bottom line**

No material public competitive signal was stored in the ledger today. Direct source collection checked {checked} of {enabled} enabled sources; {ok} succeeded, {failed} failed, and {missing} were missing from the collection window. Treat this as a quiet day with {confidence} confidence until failed sources are repaired.

**Recommended action**

Competitive Intelligence should repair or replace the failed sources before treating quiet days as confirmed market quiet.

**Evidence**

{evidence}

**Watch trigger**

- If any failed tier 1 or AI-native source returns on the next run and produces a changed signal, treat it as time-delayed and review the source same day.

**Research coverage**

Daily synthesis uses direct public-source diffs only. Broad search discovery and monitor ingestion are disabled in the production wrapper until their noise and runtime behavior are validated separately.
""".format(
            date_end=packet["date_end"],
            enabled=coverage_totals.get("enabled_sources", 0),
            checked=coverage_totals.get("checked_sources", 0),
            ok=coverage_totals.get("successful_sources", 0),
            failed=coverage_totals.get("failed_sources", 0),
            missing=coverage_totals.get("missing_sources", 0),
            confidence="medium" if coverage_totals.get("failed_sources", 0) == 0 else "low-medium",
            evidence=quiet_day_evidence(packet),
        )

    top = signals[0]
    evidence_items = signals[:4]
    owner = top["action_owner"]
    confidence = confidence_label(float(top["confidence"]))
    if cadence == "weekly":
        grouped = group_by_owner(signals)
        action_lines = []
        for group_owner, items in grouped.items():
            sample = items[0]
            action_lines.append(
                "- **%s:** Act on %s by validating whether [%s](%s) changes positioning, battlecards, roadmap questions, or partner enablement. Evidence summary: %s."
                % (group_owner, display_label(sample["category"]), sample["title"], sample["source_url"], sample["summary"])
            )
        evidence_links = "\n".join(
            "- **%s:** [%s](%s) - %s"
            % (s["competitor"], s["title"], s["source_url"], s["summary"])
            for s in evidence_items
        )
        ai_count = packet["counts"]["by_category"].get("ai_visibility", 0)
        content_count = packet["counts"]["by_category"].get("seo_content_movement", 0)
        pricing_count = packet["counts"]["by_category"].get("pricing_packaging", 0)
        return """**Weekly competitive synthesis - {date_start} to {date_end}**

**What changed**

The ledger captured {total} public signals. AI visibility is the dominant movement with {ai_count} signals, followed by SEO/content movement ({content_count}) and pricing/packaging ({pricing_count}). The strongest source-backed signal is from {competitor}: [{title}]({url}).

**Strategic pattern**

The pattern is named AI search packaging. Competitors are not just describing features; they are giving AI search and retrieval a marketable wrapper across MCP, agent, commerce reasoning, personalization, and product-discovery narratives. Treat this as a Product Marketing-led positioning problem first, then escalate to Product only where internal validation shows a real capability delta.

**Recommended actions by owner**

{actions}

**Battlecard updates**

{evidence}

**Coverage gaps**

This v1 run uses public sources only. It does not include Gong, Salesforce, Slack, G2 paid exports, Semrush API, or internal win/loss data.
""".format(
            date_start=packet["date_start"],
            date_end=packet["date_end"],
            total=packet["counts"]["total"],
            competitor=top["competitor"],
            title=top["title"],
            url=top["source_url"],
            ai_count=ai_count,
            content_count=content_count,
            pricing_count=pricing_count,
            category=display_label(top["category"]),
            confidence=confidence,
            actions="\n".join(action_lines),
            evidence=evidence_links,
        )

    evidence = "\n".join(
        "- **%s, %s:** [%s](%s) - %s"
        % (s["competitor"], s.get("event_date") or s["detected_date"], s["title"], s["source_url"], s["summary"])
        for s in evidence_items
    )
    return """**Competitive pulse - {date_end}**

**Bottom line**

{competitor} produced the highest-scored public signal: [{title}]({url}). The signal category is {category}, with {confidence} confidence and a {impact:.0%} impact score. Treat this as actionable only after checking whether the same theme appears in sales conversations or customer proof.

**Recommended action**

{owner} owns the first move. Review the source evidence today, decide whether it changes positioning, battlecards, or product response, and log the validation result in the next weekly synthesis.

**Evidence**

{evidence}

**Watch trigger**

- If a tier 1 competitor adds named customers, pricing changes, marketplace distribution, or documentation that supports this theme, escalate from watch to response planning.

**Research coverage**

The ledger used public sources only: direct source snapshots, monitor/search inputs, fixture replay, and Algolia baseline checks. Internal field intel and paid SaaS APIs are out of scope for v1.
""".format(
        date_end=packet["date_end"],
        competitor=top["competitor"],
        title=top["title"],
        url=top["source_url"],
        category=display_label(top["category"]),
        confidence=confidence,
        impact=float(top["impact"]),
        owner=owner,
        evidence=evidence,
    )


def group_by_owner(signals: Sequence[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for signal in signals:
        grouped.setdefault(signal["action_owner"], []).append(signal)
    return grouped


def confidence_label(value: float) -> str:
    if value >= 0.8:
        return "high"
    if value >= 0.6:
        return "medium"
    return "low"


def display_label(value: str) -> str:
    label = (value or "").replace("_", " ").strip().title()
    return label.replace("Ai ", "AI ")


def quality_score(markdown: str) -> float:
    score = 1.0
    if "|" in markdown and re.search(r"^\|", markdown, re.M):
        score -= 0.2
    if "http" not in markdown:
        score -= 0.25
    if "Recommended action" not in markdown and "Recommended actions by owner" not in markdown:
        score -= 0.2
    if "lacks MCP" in markdown or "Algolia does not have MCP" in markdown:
        score -= 0.4
    if "\u2014" in markdown or "\u2013" in markdown:
        score -= 0.1
    return max(round(score, 2), 0.0)


def validate_output(markdown: str, surface: str = "telegram") -> List[str]:
    errors = []
    if re.search(r"^\|", markdown, re.M):
        errors.append("tables_not_allowed")
    if "lacks MCP" in markdown or "Algolia does not have MCP" in markdown:
        errors.append("unsupported_algolia_gap")
    if surface == "telegram" and len(markdown.split()) > 520:
        errors.append("telegram_too_long")
    if "Recommended action" not in markdown and "Recommended actions by owner" not in markdown:
        errors.append("missing_action")
    if "http" not in markdown:
        errors.append("missing_links")
    return errors


def save_markdown(markdown: str, date_str: str, cadence: str = "daily") -> Path:
    BRIEFS_DIR.mkdir(parents=True, exist_ok=True)
    suffix = "" if cadence == "daily" else "-%s" % cadence
    path = BRIEFS_DIR / ("%s%s.md" % (date_str, suffix))
    path.write_text(clean_generated_text(markdown))
    return path


def save_html(html_text: str, date_str: str, cadence: str = "daily") -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    suffix = "" if cadence == "daily" else "-%s" % cadence
    path = REPORTS_DIR / ("%s%s.html" % (date_str, suffix))
    path.write_text(html_text)
    return path


def record_synthesis_run(
    conn: sqlite3.Connection,
    cadence: str,
    date_start: str,
    date_end: str,
    signal_ids: Sequence[int],
    markdown_path: Path,
    html_path: Path,
    score: float,
) -> None:
    conn.execute(
        """
        insert into synthesis_runs (cadence, date_start, date_end, input_signal_ids, markdown_path, html_path, quality_score)
        values (?, ?, ?, ?, ?, ?, ?)
        """,
        (cadence, date_start, date_end, json.dumps(list(signal_ids)), str(markdown_path), str(html_path), score),
    )
    conn.commit()


def extract_section(markdown: str, heading: str) -> str:
    wanted = heading.strip().lower()
    lines = markdown.splitlines()
    start = None
    for i, line in enumerate(lines):
        label = line.strip().strip("*").strip().lower()
        if label == wanted:
            start = i + 1
            break
    if start is None:
        return ""
    end = len(lines)
    for j in range(start, len(lines)):
        stripped = lines[j].strip()
        if re.fullmatch(r"-{3,}", stripped):
            continue
        if stripped.startswith("**") and stripped.endswith("**") and stripped.strip("*").strip():
            end = j
            break
    return "\n".join(lines[start:end]).strip()


def render_telegram(markdown: str, date_str: str, markdown_path: Path, html_path: Path) -> str:
    sections = {
        "Bottom line": extract_section(markdown, "Bottom line"),
        "Recommended action": extract_section(markdown, "Recommended action"),
        "Evidence": extract_section(markdown, "Evidence"),
        "Watch trigger": extract_section(markdown, "Watch trigger"),
    }
    evidence_lines = [line.strip() for line in sections["Evidence"].splitlines() if line.strip().startswith("- ")][:3]
    lines = [
        "Competitive pulse - %s" % date_str,
        "",
        "Bottom line",
        compact(sections["Bottom line"], 650),
        "",
        "Recommended action",
        compact(sections["Recommended action"], 600),
        "",
        "Evidence",
    ]
    lines.extend(evidence_lines or ["- No source-backed evidence section generated."])
    if sections["Watch trigger"]:
        lines.extend(["", "Watch trigger", compact(sections["Watch trigger"], 360)])
    lines.extend(["", "Artifacts", "Markdown: %s" % markdown_path, "HTML: %s" % html_path, "MEDIA:%s" % html_path])
    return "\n".join(lines)


def compact(text: str, max_chars: int) -> str:
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1", clean_generated_text(text or ""))
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"(^|\s)-{3,}(\s|$)", " ", text).strip()
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return "Not generated."
    if len(text) > max_chars:
        window = text[:max_chars - 3].rstrip()
        sentence_end = max(window.rfind(". "), window.rfind("? "), window.rfind("! "))
        if sentence_end >= int(max_chars * 0.55):
            return window[:sentence_end + 1].strip()
        word_end = window.rfind(" ")
        if word_end >= int(max_chars * 0.55):
            return window[:word_end].rstrip() + "..."
        return window + "..."
    return text


def plain_markdown_text(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1", text or "")
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return clean_generated_text(text)


def markdown_inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)),
        escaped,
    )
    escaped = re.sub(
        r'(?<!["=])(https?://[^\s<]+)',
        lambda m: '<a href="%s">%s</a>' % (m.group(1).rstrip(".,);"), m.group(1).rstrip(".,);")),
        escaped,
    )
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    return escaped


def heading_id(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", plain_markdown_text(text).lower()).strip("-")
    return slug or "section"


def markdown_block(markdown: str) -> str:
    parts = []
    in_list = False
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            if in_list:
                parts.append("</ul>")
                in_list = False
            continue
        if line.startswith("- "):
            if not in_list:
                parts.append("<ul>")
                in_list = True
            parts.append("<li>%s</li>" % markdown_inline(line[2:]))
            continue
        if in_list:
            parts.append("</ul>")
            in_list = False
        if line.startswith("**") and line.endswith("**"):
            heading = line.strip("*").strip()
            if re.match(r"competitive pulse\s*-", heading, flags=re.IGNORECASE):
                continue
            parts.append('<h2 id="%s">%s</h2>' % (html.escape(heading_id(heading)), markdown_inline(heading)))
        elif line.startswith("# "):
            heading = line[2:].strip()
            if re.match(r"competitive pulse\s*-", heading, flags=re.IGNORECASE):
                continue
            parts.append('<h1 id="%s">%s</h1>' % (html.escape(heading_id(heading)), markdown_inline(heading)))
        else:
            parts.append("<p>%s</p>" % markdown_inline(line))
    if in_list:
        parts.append("</ul>")
    return "\n".join(parts)


def algolia_logo_html() -> str:
    for design_root in ALGOLIA_DESIGN_SYSTEM_FALLBACKS:
        logo_path = design_root / "assets" / "Algolia-logo-blue.svg"
        try:
            if logo_path.exists():
                svg = logo_path.read_text()
                data_uri = "data:image/svg+xml," + quote(svg)
                return '<img class="brand-logo" src="%s" alt="Algolia">' % data_uri
        except OSError:
            continue
    return '<span class="brand-text">Algolia</span>'


def human_date(value: str) -> str:
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
        return parsed.strftime("%b ") + str(parsed.day) + parsed.strftime(", %Y")
    except Exception:
        return value


def report_period_label(packet: Dict[str, Any], cadence: str) -> str:
    start = packet.get("date_start", "")
    end = packet.get("date_end", "")
    label = "%s pulse" % cadence.title()
    if start and end and start != end:
        try:
            start_dt = datetime.strptime(start, "%Y-%m-%d")
            end_dt = datetime.strptime(end, "%Y-%m-%d")
            if start_dt.year == end_dt.year and start_dt.month == end_dt.month:
                return "%s - %s %s-%s, %s" % (
                    label,
                    start_dt.strftime("%b"),
                    start_dt.day,
                    end_dt.day,
                    end_dt.year,
                )
            if start_dt.year == end_dt.year:
                return "%s - %s %s-%s %s, %s" % (
                    label,
                    start_dt.strftime("%b"),
                    start_dt.day,
                    end_dt.strftime("%b"),
                    end_dt.day,
                    end_dt.year,
                )
        except Exception:
            pass
        return "%s - %s to %s" % (label, human_date(start), human_date(end))
    if end:
        return "%s - %s" % (label, human_date(end))
    return label


def render_html_report(markdown: str, packet: Dict[str, Any], cadence: str = "daily") -> str:
    if cadence == "weekly":
        return render_weekly_html_report(markdown, packet, cadence)
    signals = packet.get("signals", [])
    top = signals[0] if signals else {}
    owner = top.get("action_owner", "Competitive Intelligence") if top else "Competitive Intelligence"
    action_section = extract_section(markdown, "Recommended action")
    owner_match = re.search(r"(?:^|\n)\s*Owner:\s*([^\n]+)", action_section, flags=re.IGNORECASE)
    if owner_match:
        owner = plain_markdown_text(owner_match.group(1)).strip() or owner
    competitor = top.get("competitor", "No material signal") if top else "No material signal"
    confidence = confidence_label(float(top.get("confidence", 0))) if top else "none"
    evidence_count = len(packet.get("source_ledger", []))
    body = markdown_block(markdown)
    logo = algolia_logo_html()
    period_label = report_period_label(packet, cadence)
    bottom_line = compact(
        plain_markdown_text(extract_section(markdown, "Bottom line") or extract_section(markdown, "What changed")),
        280,
    )
    hero_headline = "Decision-ready competitive signal" if top else "No material competitive signal"
    top_signal = competitor if top else "Quiet"
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Competitive intelligence - {date_end}</title>
  <style>
    :root {{
      --algolia-blue: #003DFF;
      --algolia-blue-700: #0031cc;
      --algolia-blue-100: #e6ecff;
      --algolia-blue-050: #f2f5ff;
      --accent-cyan: #00B6FF;
      --accent-purple: #8A4FFF;
      --accent-pink: #FF4F81;
      --ink: #021046;
      --fg2: #2f3447;
      --muted: #6b7280;
      --line: #e1e4ec;
      --paper: #ffffff;
      --canvas: #f7f8fb;
      --navy: #0e1224;
      --success: #1f9d55;
      --warning: #d97706;
      --radius-md: 8px;
      --radius-xl: 16px;
      --shadow-sm: 0 2px 4px rgba(2, 16, 70, 0.06), 0 1px 2px rgba(2, 16, 70, 0.04);
      --shadow-lg: 0 18px 40px rgba(2, 16, 70, 0.10), 0 4px 12px rgba(2, 16, 70, 0.06);
      --font-display: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-body: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html {{ -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }}
    body {{
      margin: 0;
      overflow-x: hidden;
      background: #ffffff;
      color: var(--fg2);
      font-family: var(--font-body);
      font-size: 16px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--algolia-blue); text-decoration: none; }}
    a:hover {{ text-decoration: underline; text-underline-offset: 3px; }}
    .page {{ max-width: 920px; margin: 0 auto; padding: 28px; }}
    .brand {{ display: flex; align-items: center; gap: 10px; margin-bottom: 14px; color: var(--algolia-blue); font-weight: 700; font-size: 13px; }}
    .brand-logo {{ width: 128px; height: auto; display: block; }}
    .brand-text {{ font-weight: 800; }}
    .hero {{
      padding: 24px 26px 22px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background:
        radial-gradient(circle at 12% 18%, rgba(0, 182, 255, 0.18), transparent 32%),
        radial-gradient(circle at 80% 8%, rgba(138, 79, 255, 0.14), transparent 30%),
        var(--paper);
      box-shadow: var(--shadow-sm);
    }}
    .eyebrow {{ color: var(--algolia-blue); font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }}
    h1 {{ margin: 9px 0 10px; color: var(--ink); font-family: var(--font-display); font-size: clamp(28px, 4vw, 44px); line-height: 1.08; letter-spacing: 0; font-weight: 750; }}
    .lede {{ max-width: 760px; margin: 0; font-size: 16px; line-height: 1.5; color: var(--fg2); }}
    .stats {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-top: 18px; }}
    .stat {{ position: relative; min-height: 64px; padding: 11px 13px; border: 1px solid var(--line); border-radius: 10px; background: linear-gradient(180deg, #ffffff 0%, #f8faff 100%); box-shadow: 0 6px 14px rgba(2, 16, 70, 0.08), 0 1px 3px rgba(2, 16, 70, 0.05), inset 0 1px 0 rgba(255,255,255,.95); }}
    .stat b {{ display: block; color: var(--ink); font-size: 17px; line-height: 1.15; overflow-wrap: anywhere; }}
    .stat span {{ display: block; margin-top: 4px; color: var(--muted); font-size: 11px; line-height: 1.25; }}
    a.stat {{ display: block; color: inherit; text-decoration: none; transition: border-color 160ms ease, box-shadow 160ms ease, transform 160ms ease; }}
    a.stat::after {{ content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; box-shadow: inset 0 -1px 0 rgba(2,16,70,.08); }}
    a.stat:hover {{ border-color: var(--algolia-blue); box-shadow: 0 16px 32px rgba(0, 61, 255, 0.16), 0 5px 12px rgba(2, 16, 70, 0.10), inset 0 1px 0 rgba(255,255,255,.95); transform: translateY(-2px); }}
    a.stat:active {{ box-shadow: 0 6px 12px rgba(2,16,70,.10), inset 0 2px 4px rgba(2,16,70,.10); transform: translateY(0); }}
    a.stat:focus-visible {{ outline: 3px solid var(--algolia-blue-100); outline-offset: 2px; border-color: var(--algolia-blue); }}
    .grid {{ display: grid; grid-template-columns: minmax(0, .9fr) minmax(0, 1.1fr); gap: 22px; margin-top: 22px; }}
    .section {{ margin-top: 14px; }}
    .card {{ background: var(--paper); border: 1px solid var(--line); border-radius: 14px; padding: 24px; box-shadow: var(--shadow-sm); }}
    .brief h2, .card h2 {{ margin: 24px 0 10px; color: var(--ink); font-size: 23px; line-height: 1.2; letter-spacing: 0; }}
    .brief h2:first-child {{ margin-top: 0; }}
    .brief p {{ margin: 0 0 13px; font-size: 16px; line-height: 1.62; }}
    ul {{ margin: 10px 0 0; padding-left: 20px; }}
    li {{ margin: 8px 0; font-size: 16px; line-height: 1.55; }}
    .brief a {{ overflow-wrap: anywhere; word-break: break-word; }}
    code {{ font-family: var(--font-mono); font-size: 13px; background: var(--algolia-blue-050); border-radius: 6px; padding: 1px 5px; }}
    .signal-list {{ display: grid; gap: 12px; }}
    .signal {{ padding: 16px; border: 1px solid var(--line); border-radius: 12px; background: #fff; }}
    .signal-top {{ display: flex; justify-content: space-between; gap: 12px; margin-bottom: 10px; }}
    .signal-title {{ color: var(--ink); font-weight: 600; overflow-wrap: anywhere; }}
    .badge {{ display: inline-flex; align-items: center; border-radius: 999px; padding: 4px 9px; background: var(--algolia-blue-050); color: var(--algolia-blue); font-size: 12px; white-space: nowrap; }}
    .meta {{ color: var(--muted); font-size: 13px; }}
    .source-ledger-card {{ margin-top: 22px; }}
    .ledger {{ display: grid; gap: 0; border: 1px solid var(--line); border-radius: 12px; overflow: hidden; background: #fff; }}
    .ledger-row {{ display: grid; grid-template-columns: 58px minmax(0, 1fr) 220px; gap: 14px; align-items: center; padding: 12px 14px; border-top: 1px solid var(--line); }}
    .ledger-row:first-child {{ border-top: 0; }}
    .ledger-row .badge {{ justify-self: start; }}
    .ledger a {{ overflow-wrap: anywhere; }}
    @media (max-width: 860px) {{
      .page {{ padding: 14px 12px 24px; }}
      .brand {{ margin-bottom: 10px; gap: 8px; font-size: 12px; }}
      .brand-logo {{ width: 108px; }}
      .grid {{ grid-template-columns: 1fr; gap: 14px; margin-top: 14px; }}
      .hero {{ padding: 15px 14px 13px; border-radius: 12px; background: #f8faff; }}
      .hero h1 {{ margin: 7px 0 8px; font-size: 24px; line-height: 1.1; }}
      .hero .lede {{ font-size: 15px; line-height: 1.45; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }}
      .stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin-top: 12px; }}
      .stat {{ min-height: 54px; padding: 9px 10px; border-radius: 8px; }}
      .stat b {{ font-size: 15px; }}
      .stat span {{ font-size: 10.5px; }}
      .card {{ padding: 16px; border-radius: 12px; }}
      .brief h2, .card h2 {{ font-size: 19px; margin: 18px 0 8px; }}
      .brief p, .brief li {{ font-size: 16px; line-height: 1.58; }}
      .signal-list {{ gap: 8px; }}
      .signal {{ padding: 12px; }}
      .ledger-row {{ grid-template-columns: 1fr; gap: 6px; }}
      .source-ledger-card {{ margin-top: 14px; }}
    }}
    @media (max-width: 560px) {{
      .page {{ padding: 10px 8px 22px; }}
      .brand {{ margin: 0 0 8px 2px; font-size: 11px; }}
      .brand-logo {{ width: 96px; }}
      .hero {{ padding: 13px 12px 12px; }}
      .eyebrow {{ font-size: 10.5px; }}
      .hero h1 {{ margin: 6px 0 7px; font-size: 22px; }}
      .hero .lede {{ font-size: 14.5px; line-height: 1.42; }}
      .stats {{ gap: 7px; margin-top: 11px; }}
      .stat {{ padding: 8px 9px; min-height: 50px; }}
      .stat b {{ font-size: 14px; }}
      .stat span {{ font-size: 10px; }}
      .grid {{ gap: 10px; margin-top: 10px; }}
      .section {{ margin-top: 12px; }}
      .card {{ padding: 14px; }}
      .brief h2, .card h2 {{ font-size: 18px; margin: 16px 0 7px; }}
      .brief p, .brief li {{ font-size: 15.5px; line-height: 1.56; }}
      ul {{ padding-left: 18px; }}
      .signal {{ padding: 10px; }}
      .signal-list {{ gap: 6px; }}
      .source-ledger-card {{ margin-top: 10px; }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <div class="brand">{logo}<span>Competitive intelligence</span></div>
    <section class="hero">
      <div>
        <div class="eyebrow">{cadence_label}</div>
        <h1>{hero_headline}</h1>
        <p class="lede">{bottom_line}</p>
      </div>
      <div class="stats">
        <a class="stat" href="#recommended-action"><b>{owner}</b><span>Recommended owner</span></a>
        <a class="stat" href="#evidence"><b>{top_signal}</b><span>Top signal</span></a>
        <a class="stat" href="#evidence"><b>{evidence_count}</b><span>Linked sources</span></a>
        <a class="stat" href="#watch-trigger"><b>{confidence}</b><span>Confidence</span></a>
      </div>
    </section>
    <section class="section">
      <article class="card brief">{body}</article>
    </section>
  </main>
</body>
</html>
""".format(
        date_end=html.escape(packet.get("date_end", "")),
        period_label=html.escape(period_label),
        cadence_label=html.escape("%s competitive pulse" % cadence.title()),
        logo=logo,
        hero_headline=html.escape(hero_headline),
        owner=html.escape(owner),
        top_signal=html.escape(top_signal),
        evidence_count=evidence_count,
        confidence=html.escape(confidence),
        bottom_line=html.escape(bottom_line),
        body=body,
    )

def render_signal_cards(signals: Sequence[Dict[str, Any]], limit: int = 5) -> str:
    if not signals:
        return '<p class="meta">No material signals in this window.</p>'
    cards = []
    for signal in signals[:limit]:
        cards.append(
            """<div class="signal">
  <div class="signal-top"><div class="signal-title">{title}</div><span class="badge">{owner}</span></div>
  <div class="meta">{competitor} - {category} - score {score:.2f}</div>
  <p>{summary}</p>
  <p><a href="{url}">Open source</a></p>
</div>""".format(
                title=html.escape(signal.get("title", "")),
                owner=html.escape(signal.get("action_owner", "")),
                competitor=html.escape(signal.get("competitor", "")),
                category=html.escape(display_label(signal.get("category", ""))),
                score=float(signal.get("score", 0)),
                summary=html.escape(compact(signal.get("summary", ""), 220)),
                url=html.escape(signal.get("source_url", "")),
            )
        )
    return '<div class="signal-list">%s</div>' % "\n".join(cards)


def render_source_ledger(ledger: Sequence[Dict[str, str]]) -> str:
    if not ledger:
        return '<p class="meta">No source ledger entries.</p>'
    rows = []
    for row in ledger[:12]:
        rows.append(
            '<div class="ledger-row"><span class="badge">{id}</span><a href="{url}">{title}</a><span class="meta">{competitor} - {category}</span></div>'.format(
                id=html.escape(row["id"]),
                url=html.escape(row["url"]),
                title=html.escape(row["title"]),
                competitor=html.escape(row["competitor"]),
                category=html.escape(display_label(row["category"])),
            )
        )
    return '<div class="ledger">%s</div>' % "\n".join(rows)


def write_collection_raw(payload: Dict[str, Any], date_str: str) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / ("%s-v2-collection.json" % date_str)
    path.write_text(json.dumps(payload, indent=2, default=str))
    return path


def seed_fixture(conn: sqlite3.Connection, fixture_path: Path, detected_date: Optional[str] = None) -> List[int]:
    signals = fixture_to_signals(fixture_path, detected_date=detected_date)
    return insert_signals(conn, signals)


def date_window(end_date: str, days: int) -> Tuple[str, str]:
    end = datetime.strptime(end_date, "%Y-%m-%d")
    start = end - timedelta(days=days - 1)
    return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")
