---
name: linkedin-carousel
description: Turn a blog post, essay, or long-form idea into a LinkedIn carousel (PDF document post) in Arijit's "Fresh Editorial" brand system, plus the accompanying LinkedIn caption. Use this skill whenever the user mentions carousels, LinkedIn document posts, atomizing a blog into social content, "make this a carousel," or wants any multi-slide visual asset for LinkedIn/X — even if they don't say the word "carousel." Also use when the user asks to turn a blog into "posts" or "content pieces," since the carousel is the anchor asset of every atomization.
---

# LinkedIn Carousel Builder — Fresh Editorial

Turns long-form content (the "mother" blog) into a 9–11 slide LinkedIn carousel PDF that matches The Build Log brand (site from `CAROUSEL_SITE` in `~/.config/arijit-skills/local.env`): warm paper, Fraunces display, Newsreader editorial italic, fresh pastels, 4-corner pastel wash, mono terminal fragments as authenticity texture.

Design source of truth: `AI-OS/Personal-Branding/DESIGN-SYSTEM.md` (LOCKED 2026-07-07). Re-skinned from Evidence Noir 2026-07-07; same slide schema, new visual system.

## Workflow

1. **Read the FULL source end-to-end. No exceptions, no shortcut.** Extract the complete text and read every section before writing a single slide. Grepping for numbers or skimming captions is NOT reading and produces decks with assets but no story (this exact failure shipped twice on 2026-07-07). Then extract: the problem the piece opens with, why the author acted, what failed first, the discovery, the fix, the transferable method, the strongest numbers, and the CTA.
2. **Write the story arc as TEXT and get it approved before rendering.** Slide-by-slide copy, shown to Arijit first. The narrative must answer, in order: what's the problem → why did I do this → what did I try that failed → what did I discover → what worked → how the reader copies it.
3. **Write the slide spec** as `slides.json` (schema below). Never just summarize section by section.
4. **Build:** `python3 scripts/build_carousel.py slides.json output.pdf`
5. **Render a contact sheet and visually inspect every slide** for overflow before delivering. Fix text that wraps past the footer rule (y=2500 at 2160×2700).
6. **HONESTY GATE (non-negotiable):** verify EVERYTHING on every slide against the live source before delivering — numbers, claims, AND labels/filenames/titles (terminal card titles, chart labels, kickers). Grep the published blog for each. Anything that isn't in the source or verifiably real doesn't ship; a plausible-looking invented filename is a fabrication the same as an invented stat. (Gate exists because: slide-7 stat fabrication in deck v1; invented "# instructions.md" terminal label survived to v5.)
7. **Write the caption** (rules below) and deliver both.

## The narrative arc (non-negotiable)

Slide 1 — HOOK. Default = a `panel` slide with `"hook": true`: an arresting question headline over a comic panel, with the swipe cue. This is what the shipped Trust deck opened with and what Arijit rated kick-ass; a bare number hook (`hook_number`) is the fallback when no panel art exists. Must work as a standalone image; assume 90% of viewers never swipe.
Slide 2 — THE STING. The most counterintuitive or painful finding. Creates the "wait, what?" that earns the swipe.
Slides 3–7 — THE EVIDENCE. One idea per slide, ever. A chart, a framework, a before/after, a named discovery. If a slide needs a paragraph to explain, split it or cut it.
Slide 8 — THE COMPRESSED METHOD. The whole takeaway on one slide (numbered list). This is the screenshot slide people save.
Slide 9 — THE THESIS. The single quotable line, editorial serif, minimal.
Slide 10 — CTA. An action the reader can take this week + "link in comments" + follow reason.

## Copy rules per slide

- Headlines: ≤ 9 words, sentence case, Fraunces (never all-caps walls). Argue, don't describe.
- Body: ≤ 30 words per slide. If more is needed, the slide is doing two jobs.
- Max ONE aphorism/italic line per slide. Numbers beat adjectives everywhere.
- Never end a slide with a colon or "here's how" — each slide must be complete on its own.
- No em dashes in slide copy. No "→" glyph in Newsreader-set text (renders as tofu) — use ":" or "·".
- De-AI check applies to slides too: no "not X, but Y" more than once across the whole deck.

## slides.json schema

```json
{"author": "Arijit Chowdhury", "site": "<your site>", "slides": [
  {"type": "hook_number", "kicker": "audit · one month of my own logs",
   "number": "504", "headline": "I put 504 of my own AI failures on trial.",
   "sub": "Only what I could prove with a verbatim quote."},
  {"type": "big_stat", "kicker": "...", "number": "154", "number_color": "red",
   "headline": "...", "body": "...", "mono_lines": ["item ...... 62"]},
  {"type": "bar_chart", "headline": "...", "bars": [["Corrections",123],["Rage signals",99]],
   "highlight": "Rage signals", "footnote": "+ 109 more ..."},
  {"type": "statement", "line1": "soft setup line", "line2": "green payoff line", "italic": "one editorial line"},
  {"type": "terminal", "headline": "...", "term_title": "# instructions.md",
   "term_keep": "run the validator,", "term_strike": "or do the equivalent inline",
   "body": "...", "italic": "..."},
  {"type": "tier_list", "headline": "...", "tiers": [["MECHANISM","expensive","desc","amber"]], "italic": "..."},
  {"type": "numbered_list", "headline": "Seven moves.", "items": ["...", "..."]},
  {"type": "quote", "line1": "setup, soft italic", "line2": "payoff, green italic", "body": "one plain line"},
  {"type": "cta", "headline": "...", "italic": "...", "box_bold": "Full method: link in comments",
   "box_sub": "Follow for the build log."}
]}
```

Slide types: `panel`, `hook_number`, `big_stat`, `bar_chart`, `statement`, `terminal`, `tier_list`, `numbered_list`, `quote`, `cta`. Fonts bundled in `assets/`. Requires Pillow. Color keys keep legacy names: `"amber"` renders as the green accent, `"red"` as deep blush (reserve for failure/pain data only).

### The `panel` slide (DEFAULT story carrier — the deck's soul)

The panel type renders a tilted polaroid comic panel (pinned, captioned) between a headline and a body/takeaway. Derivatives must inherit the blog's comic-panel NARRATIVE, not just its palette — a poster-deck of stats with no story was rejected outright (2026-07-07). The shipped Trust deck (v5) used 4 panels in 10 slides: opener (hook), midpoint beats, and closer.

```json
{"type": "panel", "kicker": "the problem · the trust tax", "hook": true,
 "headline": "Question or claim, can run long, auto-shrinks",
 "image": "img1.jpg", "caption": "One line under the polaroid.",
 "panel_width": 1060, "tilt": -2.0,
 "body": "2-4 plain sentences.", "italic": "optional editorial close"}
```

- `hook: true` adds the "swipe →" cue and reserves room for it — use on slide 1 only.
- Set `"image_dir"` at the spec's top level; `image` paths resolve against it. Panel art = the blog's own comic panels (reuse, don't regenerate).
- Panel auto-shrinks to fit above the footer, floor 640px wide; if it hits the floor, cut body text instead of accepting a tiny panel.

## Design tokens (do not drift — from DESIGN-SYSTEM.md)

- Paper #FCFAF1 · Panel #EEF3E7 · Card #FFFFFF · Ink #28322B · Body #434840 · Soft #61675B · Mute #909585
- Accent green #4E9A51 / deep #3A7A3E (spice, not base) · Deep blush #C24E62 (failure data only) · Hairline #E4E8DC
- Pastel data set (bars): #7FBF7F · #F4C95D · #F2A0AE · #8FC7D8 · #C4A5E2
- Display: Fraunces 600/700, sentence case; kickers/footer author = uppercase Fraunces letter-spaced (small-caps cue). Editorial: Newsreader Italic. Body: Newsreader. Mono: JetBrains Mono ONLY inside the terminal component.
- 4-corner pastel wash on every slide (static echo of the blog's morph background) — alpha 0.20, never behind unreadable text.
- Every slide carries: top hairline + kicker, slide index (NN / NN, Newsreader italic), footer hairline + author + site.
- 4:5 ratio, exported 1080×1350. Margins 170px at 2160×2700 working size.

## Caption rules (post copy that carries the carousel)

- Line 1 is the whole game: a claim or number, ≤ 12 words / ≤140 chars (mobile preview cutoff), no emoji, no "I'm excited."
- Total caption 1,300–1,900 characters (the researched engagement sweet spot). Short 1–2 sentence paragraphs, one blank line between each. Write like a person, not a press release. Never pad to hit the range.
- One question at the end to seed comments (comments in hour 1 decide reach).
- Blog link goes in the FIRST COMMENT, pinned, never the caption (outbound body links cost roughly half the reach in 2026; link-in-comment restores it).
- 3 hashtags max, at the end, niche over broad (>5 reads as spam).
- No Unicode-bold, no checkmark-per-line, no rigid Problem/Solution/Takeaway skeleton — over-formatting is the recognizable AI tell now.
- Post the carousel natively as a PDF document post, not as images (document posts: +39% reach vs average post, AuthoredUp 3M-post analysis).
- Posting slot (US tech/AI audience, 2026 data): prime = Wednesday 4 PM ET; strong = Tue–Thu 1–5 PM ET; fallback = Tue–Thu 10–11 AM ET.
- Voice: the `tone-of-voice` skill, Register 3.
- Full research + sources: `AI-OS/Personal-Branding/research/linkedin-carousel-best-practices-2026.md` (2026-07-07).
- Blog links in caption/comment carry UTM: `?utm_source=linkedin&utm_medium=carousel&utm_campaign=<slug>` — Umami then attributes per-asset traffic.

## Field results (update after every posted deck — this is the skill's eval loop)

| Date | Deck | Impressions | Blog visitors (Umami) | Impr→visit | Notes |
|---|---|---|---|---|---|
| 2026-07-07 | Trust v5 (panel-led, 10 slides) | ~670 in first ~18h | ~41 uniques, 11+ referrer-tagged LinkedIn (much "direct" = LI app strips referrer) | ~6% (LinkedIn norm 1-2%) | Panel-hook opener + link-in-first-comment (comment itself: 104 impressions). Validates panel narrative + comment-link strategy. |

What the Trust deck proved: question-hook over comic panel out-performs; link-in-comment works (measured); the deck drove real cross-geo traffic (US/IN/UK/AU). Re-verify these against the next 2 decks before treating as law.
