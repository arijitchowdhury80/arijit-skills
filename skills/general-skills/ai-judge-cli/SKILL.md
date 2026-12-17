---
name: ai-judge-cli
description: Use when you need to SCORE a single answer (or a few panels of answers) for quality AND grounding by RUNNING the judge from the command line — not by writing code. Pipe a request JSON in, get back a 4-dimension "Confidence" verdict (Grounding / Coverage / Depth / Relevance) with a grounding hard-gate and per-claim certainty. Best for ad-hoc "judge this RAG answer", comparing 2–4 answers to the same question, or wiring the judge into a Bash step of a larger agent flow. For the build-it-into-your-own-project pattern (import the @lab/judge package and write an adapter) use the `ai-judge` skill instead.
---

# AI Judge — runnable CLI

Run the answer-quality **Confidence** judge as a one-shot command. You feed it a question + one or more answers (each with the sources the answer was allowed to use); it returns a structured verdict scoring every answer on 4 dimensions, applying a reproducible grounding gate, and flagging unsupported claims.

This is the **runnable** judge (detect-search model): invoke it via Bash, parse the JSON. It wraps the same engine as the deployed `/api/judge` HTTP service, so the verdict shape and provider are identical.

## What it scores

Each answer (called a "panel") gets:

- **4 dimensions, each 1–10** — `grounding` (claims backed by the provided sources), `coverage` (does it address what the question asked), `depth` (substance / specificity, not fluff), `relevance` (on-topic, no padding).
- **Grounding hard-gate** — an answer that states facts its sources don't support is **capped** regardless of how well it reads. `gateTripped: true` means a reproducible grounding violation. The gate decides on *claim recurrence* across rounds, so the same answer gets the same verdict twice (no flicker).
- **Composite "Confidence"** — `synthesizedScore` / `composite` (0–10): gate × mean of the 4 dimensions. This is the headline number.
- **Flagged claims** — each with a `certainty` (0–1) that it's a real, unsupported claim. This is the "why" behind a gate trip.
- **`followUpQuality` (0–10)** — only scored when a panel includes a `generatedFollowUp`; rates whether that generated follow-up question is on-topic, logical, and advances the conversation. A separate signal, NOT folded into the composite.

The on-screen/CLI verdict is **indicative** (fast model, 1 round). For an authoritative verdict on a full transcript, the batch `cli judge` is the canonical path.

## Prerequisite (provider / .env)

The CLI resolves its LLM from `.env.local` at the repo root (AC2):
`~/Dropbox/AI-Development/RAG/Algolia-Central2/.env.local`.
It needs a working **`GOOGLE_API_KEY`** (Gemini, the default) — or `OPENAI_API_KEY` with quota plus `LLM_PROVIDER=openai`. No vendor SDK is bundled; the provider is injected by the project's adapters. The CLI must be run from `lab/server` so `.env.local` and the workspace deps (`@lab/judge`) resolve.

## How to invoke

From `lab/server`, pipe the request JSON to the CLI (via `tsx`):

```bash
cd ~/Dropbox/AI-Development/RAG/Algolia-Central2/lab/server
cat request.json | npx tsx src/judge/judgeCli.ts
# or:
npx tsx src/judge/judgeCli.ts --file calibration/cli-fixture.json
# or via the npm script:
cat request.json | npm run -s judge:cli
```

`stdout` is the verdict JSON (pretty-printed). Progress + errors go to `stderr`, so `stdout` stays parseable. Exit code is `0` on success, non-zero on any error (bad JSON, missing fields, LLM failure).

A ready-to-run fixture lives at `lab/server/calibration/cli-fixture.json` (1 panel, with sources + a generated follow-up).

## Input schema (a `LiveJudgeRequest`)

```jsonc
{
  "question": "the question the answers respond to",        // required
  "panels": [                                               // required, non-empty
    {
      "panelId": "P1",                  // stable id echoed back on the verdict
      "label": "single · neural",       // optional human label
      "answer": "the answer text to score",
      "sources": [                      // the docs the answer was allowed to use
        { "id": "S1", "title": "...", "url": "...", "text": "body used for the grounding check" }
      ],
      "generatedFollowUp": "optional generated follow-up question to score"
    }
  ],
  "followUp": "optional 2nd turn (enables the engagement dimension)",
  "isRefusalTest": false,               // true when a clean refusal is the CORRECT answer
  "rounds": 1                           // optional; default 1 (indicative)
}
```

Pass 2–4 panels with the **same `question`** to A/B-compare answers (e.g. two prompts or systems) — they're judged blind and in parallel.

> **Grounding note:** if you omit `sources` while the grounding gate is on, everything looks ungrounded. Provide the sources the answer was actually allowed to cite. The `text` field is what the gate reads (it falls back to `title`).

## Output schema (a `LiveJudgeResult`)

```jsonc
{
  "rounds": 1,
  "panels": [
    {
      "panelId": "P1",
      "dims": { "grounding": 8, "coverage": 7, "depth": 7, "relevance": 9 },  // each 1–10
      "dimensions": [ { "id": "grounding", "label": "Grounding", "score": 8 }, ... ],
      "synthesizedScore": 7.6,          // the Confidence composite (0–10)
      "composite": 7.6,                 // alias of synthesizedScore
      "preGateScore": 7.6,
      "gateTripped": false,             // grounding hard-gate
      "borderline": false,
      "flaggedClaims": [ { "claim": "...", "reason": "...", "certainty": 0.9 } ],  // certainty 0–1
      "perJudge": [ { "role": "skeptic", "score": 7, "note": "..." }, ... ],
      "followUpQuality": 8,             // only when generatedFollowUp present
      "rationale": "one-paragraph synthesis",
      "error": "..."                    // present only if THIS panel failed (others still scored)
    }
  ],
  "deltas": { "multiLift": 0.4 }        // present when both neural panels (P4 − P3) were judged
}
```

## Reading the verdict

1. **`synthesizedScore`** is the headline Confidence (0–10).
2. **`gateTripped: true`** → the answer made an unsupported claim; check `flaggedClaims` (highest `certainty` first) for what tripped it. A capped score reads worse than the dimensions alone would suggest — that's intended.
3. **`dims`** tells you *where* it's weak (low `coverage` = missed part of the question; low `depth` = thin/generic; low `relevance` = padded/off-topic).
4. A per-panel `error` isolates one bad answer — the other panels are still scored.

## When NOT to use this

- You're **building the judge into your own codebase** → use the `ai-judge` skill (import `@lab/judge`, write one `LlmComplete` adapter).
- You need the **authoritative** verdict over a full saved transcript → use the batch `cli judge` (slow accurate model, multi-round).
- A regex / mechanical check would do (no LLM judgment needed).
