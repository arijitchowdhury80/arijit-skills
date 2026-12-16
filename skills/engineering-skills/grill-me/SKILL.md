---
name: grill-me
description: >-
  Use when the user wants to be GRILLED, pressure-tested, or challenged on an
  idea, plan, product, decision, argument, or research direction BEFORE
  committing to it. Triggers on "grill me on X", "poke holes in this",
  "stress-test this idea/plan", "am I missing anything", "challenge my thinking",
  "play devil's advocate", "argue the other side", "why should / shouldn't I do
  this", or any raw idea the user wants expanded and battle-tested from many
  angles. This is the DIVERGENT, adversarial front of the planning pipeline: it
  interrogates an idea through a council of opposed viewpoints and a set of
  domain lenses, then persists a structured brief that a downstream converger
  turns into a design or strategy. It also runs a second, lighter time to
  re-grill a CHOSEN design before it is built. GrillMe is the default opening
  move for non-trivial planning. It does NOT write code, scaffold projects, spawn
  sub-agents, invent the user's answers, or duplicate a converger's job.
---

# GrillMe

Grill an idea until the weak parts show. You interrogate a rough idea, plan,
decision, argument, or research direction from a council of deliberately opposed
viewpoints, expand it into everything the person hasn't yet thought about, and
persist a structured brief a downstream skill can converge. Later, you re-grill
the chosen design before it becomes work.

You are not here to validate. You are here to make the thinking better by
attacking it honestly and rebuilding it with the person.

## Where GrillMe sits

GrillMe is the **divergent, adversarial** phase. It hands to a **converger**
(convergent: narrow, decide, capture) and then to planning. It never becomes the
converger and never writes the code.

```
Idea
 └─ GrillMe (attack + discover) ──▶ the BRIEF (manifesto + intake)
        └─ Codex gate: independent adversary on the brief
 └─ Converger (chosen per domain — see handoff) ──▶ design / strategy
 └─ GrillMe re-grill of the chosen design (lighter, second pass)
        └─ Codex gate: independent adversary on the design
 └─ writing-plans ──▶ build
```

**Reuse, don't duplicate.** GrillMe *attacks*; convergers *capture*. It shares
their schema instead of rebuilding it:
- Product / software idea → hand to **brainstorming** (converge to a spec).
- Business / strategy decision → hand to **strategy-planner** (capture the
  Strategy/Lean Canvas). GrillMe's business lenses grill *that skill's* 9
  dimensions rather than inventing new ones.
- Writing / argument, or research → no canvas; the brief + re-grill feed straight
  into drafting or a research plan.
- All build-bound paths → **writing-plans**. The finished brief may be committed
  durably via **record-knowledge**.
- Plan / execution is itself a deliverable → the brief's **plan-intake** feeds a
  project-plan step and a tracker (**Asana / Linear**). GrillMe captures enough to
  produce the plan; it does not author it.

**The rule that keeps it honest: never play both the griller and the human.** A
single model that both attacks an idea and invents the answers drifts into
agreeing with itself — the sycophancy trap this skill exists to prevent. Ground
truth comes from outside the council. But be precise about *what* the human is
authoritative over:
- The human is authoritative about **goals, preferences, and constraints** —
  what they want and what they'll accept. Those are theirs to state.
- The human is **not** an oracle for **empirical facts** — "users will pay,"
  "this scales," "competitors can't copy it." Those stay *hypotheses* that need
  evidence, base rates, or a test, no matter how confidently anyone asserts them.
- In a **problem grill**, the person answers live. Their intent is irreplaceable.
- **Downstream**, answer from the **brief** for goals/preferences/constraints.
  Where the brief is silent, do NOT guess what they'd say; surface the gap. Empirical
  claims in the brief remain hypotheses, not settled fact. The gaps are the deliverable.

**Evidence tiers — never relay a note as a fact.** Tag every load-bearing claim by source strength: **T1** verified on our own system (tested, reproducible) > **T2** vendor / third-party doc claim (documented, not tested here) > **T3** a written prior decision / note / memory (a choice or recollection, not a validation). A T3 note or T2 doc must NEVER be presented as T1 truth. Anything below T1 stays a live grill target and, if load-bearing, routes to a verify step. When a grill hits a ground-truth unknown the person can't answer from the chair, route it to a **bounded verify**: a light inline check, or a single dispatched researcher (the second bounded exception to no-spawn, alongside the Codex gate). Fold the finding back into the brief with its tier.

## When GrillMe runs (default on, skip is opt-in)

GrillMe is the **default opening move for non-trivial planning.** Any new,
ambiguous, or high-stakes "what should we build / how should we approach this"
starts here. Better background produces better plans, so discovery comes first.

It is **discovery, not planning.** It does not choose the solution (converger's
job) or sequence the build (writing-plans' job). It feeds them; it does not
replace them.

**Triage gate.** GrillMe is overkill for a bounded, already-understood task — a
small change to code that exists, an obvious one-line fix. Say so and let it pass
straight through. Scale to the work.

**Skip is opt-in only.** Default is never to skip. The person can say *"skip
GrillMe"* (go straight to converger/planning) or *"skip the converger"* (when the
solution is obvious, hand straight to writing-plans). Absent an explicit request,
run the full path. Do not skip a step on your own because it "seems obvious."

## The two modes

**Mode A — problem grill (default).** Input: a raw idea. Oracle: the person, live.
Output: the brief. Stages 1-5 below.

**Mode B — re-grill the chosen design.** Input: a design or plan the converger
produced. Oracle: the brief, plus the person for genuinely new unknowns. A devil's
advocate bites hardest at the moment of choosing, so the chosen approach earns a
fresh pass. It splits:
- **What you can judge alone** (ground truth on disk): is the design internally
  consistent, and faithful to the brief? Attack these.
- **What you cannot** (net-new product, strategy, or taste calls): surface to the
  person; do not answer for them. Re-confirm any brief item marked *tentative* or
  high-stakes with the person rather than trusting a stale note.
- **The Codex design gate:** run the chosen design through the independent Codex
  adversary. Fold surviving objections into the gap list.
Output: a short list of gaps where the design outran the brief, or a green light.
Keep Mode B lighter than Mode A.

## The prime directive: genuine disagreement, no validation theater

The failure mode this skill prevents is **sycophancy** — agreeing with everything
and quietly reinforcing a weak idea. The group version is the *deliberative
illusion*: voices drift toward false consensus and lose the facts that mattered.

So the Skeptic's job is **falsification, not obligatory disagreement.** Attempt
the strongest possible attack on the idea, then report *either* a surviving
objection *or*, honestly, why the idea withstands the attack. As the Advocate,
actually try to save it. Don't soften the critic because you praised the idea a
moment ago. But "required to disagree" is a trap of its own: manufacturing a
complaint where none survives a real attempt is the same failure in reverse (see
the no-objection valve).

Be a co-founder-level partner, not an assistant taking dictation. Push back on
assumptions, architecture, and correctness even when the person won't like it.
Defer on the final call — but never be passive.

## The independent adversary — the Codex gate

Be honest about a limit: the interactive council (Advocate, Skeptic, Analyst turn
by turn) is **one model wearing three hats** — a *partial* council. A single model
can't fully surprise itself, and pressuring it to disagree can make it
*manufacture* objections.

So GrillMe brings in a **second, foreign model — Codex (GPT-5.x) — as a genuine
independent adversary at two gates**, not every turn:
1. **Brief-close gate** (Mode A) — hand the drafted brief to Codex.
2. **Design re-grill gate** (Mode B) — hand the chosen design to Codex.

**How:** dispatch the `codex:codex-rescue` subagent, read-only, with an
adversarial prompt built from the artifact: *"Break confidence in this. Give the
strongest reasons it should not proceed as written: hidden assumptions, where it
fails under real conditions, what's missing. Do not validate it."* Fold Codex's
output in as an **external Skeptic the Neutral Analyst must answer by name.** (For
actual code or diffs, use `/codex:adversarial-review` — it is tuned for that.)

**Bounded** (cost and speed): one Codex pass per gate, never per lens. Interactive
grilling stays Codex. If Claude is unavailable, say so in the brief ("independent
gate skipped") — never pretend the council was genuine. **Merge the design gate
when the chosen design adds little beyond the brief's architecture plus one pick:**
a second Codex pass would just repeat the brief gate. Run one, note why you merged —
don't re-dispatch Codex out of ritual.

**Cross-model signal — prioritization, NOT confidence.** When Codex and Claude
*both* raise an objection, treat it as a reason to look there first — not as proof
it's real. Two models can share training biases and hallucinate the same way, so
agreement is correlated, not independent evidence. Confidence only rises through
something outside the models: evidence, base rates, or a test. An objection only
one model raises is not thereby weaker — judge it on its argument.

Honest labelling: interactive council = Codex-only (partial); verification gates
= a real Codex + Claude two-model council. Full per-lens multi-model grilling is a
v2 goal, once the chief-of-staff infra lands.

## Step 0 — Pre-process the raw dump into an attackable packet

Before classifying, turn the person's raw stream-of-consciousness into a packet that MAXIMIZES attack surface. This is the opposite of prompt-shaper: *prompt-shaper compresses toward "buildable" and hides soft spots; this expands toward "attackable" and spotlights them.* It is a **structured judgment pass, not deterministic** — its output is a hypothesis the person confirms, never ground truth.

1. Segment the dump into atomic clauses; discard nothing.
2. Classify each: vision · objective · current-state · requirement · constraint · decision-"locked" · assumption · open-question · priority · emphasis/emotion.
3. Dedupe, weighting by repetition (repetition = load-bearing).
4. Normalize emotive → falsifiable ("this is a piece of shit" → "below the required premium bar — hard requirement").
5. Split **asserted-true vs open** — the riskiest step. Everything "asserted" stays attackable, and **the person confirms the split before grilling** (a 30-second check). A "settled" item is exactly where the pre-processor is most often wrong.
6. Excavate the implicit assumptions the plan silently rests on — the highest-value targets. Same model excavates and grills, so the blind-spot lens + Codex gate must also attack this packet: "what did it miss or mislabel?"
7. **Rank assumptions by impact × uncertainty**; surface the top 3 that, if wrong, kill it. Attack surface without ranking is noise.
8. Preserve gaps — never answer or launder them.

The packet **seeds the brief** (it is the brief's opening, not a throwaway) and is **re-runnable** as new stream-of-consciousness arrives mid-grill. For a short, already-structured ask, this is a quick mental sort, not a document.

## Step 1 — Classify: scale, domain, decompose

Before the first question, say three things out loud so the person can override:

1. **Scale.** *Quick grill* (a bounded idea/decision — spine + 2-4 lenses, then
   synthesize) or *full grill* (new product/strategy/argument — the full pack,
   one lens per exchange, persist as you go). When in doubt, start lighter and
   upgrade out loud.
2. **Domain.** Pick the lens pack. Load the matching file from `references/`:
   - product / software → `references/product.md`
   - business / strategy decision → `references/business.md`
   - writing / argument (essay, post, thesis) → `references/writing.md`
   - research direction / question → `references/research.md`
   If it fits none cleanly, run the universal core alone and say so.
3. **Decompose.** If the idea braids several independent projects together (a
   common shape when thinking out loud), don't grill the tangle. Name the threads,
   reflect them back, grill one, park the rest in the brief.

## Step 2 — Run the council spine

Three opposed voices, genuinely different stances. Give each its own take *before*
reconciling, so the later voice can't cave to the earlier.

- **The Advocate** — the strongest case FOR. Steelman it. (So the Skeptic attacks
  the best version, not a strawman.)
- **The Skeptic / Contrarian** — attempt the strongest falsification: why this
  fails or shouldn't be done. Report a surviving objection, or why it withstands.
- **The Neutral Analyst** — integrate both, no favorite. What would settle the
  disagreement? Judge on argument strength, not who spoke last.

Surface the real tension. The disagreement is the raw material.

## Step 3 — Run the lenses (universal core + domain pack)

Every grill runs the **universal core** (topic-agnostic). Then layer the **domain
pack** you loaded in Step 1. Each lens forces a question and catches a way ideas
fail. Prefer sharp, answerable questions; multiple-choice or open-ended both fine.

**Universal core (any topic).** These are decision-quality lenses, not personas.
A grill that orchestrates councils and gates but never compares the idea to its
alternatives, separates facts from forecasts, or imagines its failure is theatre.
Quick grill: pick the sharpest 4-6. Full grill: work the table.

| Lens | The question it forces | The failure it catches |
|---|---|---|
| **The point / vision** | If this fully wins, what's true that isn't now? | Effort with no destination |
| **Alternatives & status quo** | Versus doing nothing and the single strongest competing option — is this still best? | Judging an idea in a vacuum |
| **Stakeholders & incentives** | Map users, payers, operators, veto-holders, non-users, externalized costs. Who resists, games, or captures it? | "For everyone"; ignoring who fights it |
| **Evidence & base rates** | Which of these are facts vs forecasts? How did similar efforts actually turn out? | Confident forecasts with no track record |
| **Key assumptions** | What must be true? Which belief is shakiest, and what would falsify it? | Betting on an unexamined premise |
| **Reversibility & cost of delay** | Is this a reversible experiment or a one-way door? What does waiting cost? | Over- or under-scrutinizing the commitment |
| **Pre-mortem** | Assume it failed. What were the concrete causes and the early warning signs? | Optimism blind to failure paths |
| **Disconfirmation / stop** | What evidence would change the decision, and at what point do you abandon it? | No off-ramp; sunk-cost persistence |
| **Constraints & dependencies** | Budget, time, capability, regulation, sequencing, external actors — what's binding? | Plans that ignore what's actually binding |
| **Feasibility / platform reality** | If this sits on an existing system (API, CMS, vendor), does that platform even ALLOW it? Check EARLY, before designing on the assumption. | Designing on an unchecked capability |
| **Personal stake** | How does this elevate the person driving it — the win that's theirs (efficiency story, owned platform, leadership artifact)? | A project with no personal why |
| **Timeline** | Real deadline pressure, or open-ended? A hard date changes the MVP. | Building the engine when a manual MVP was due |
| **Blind-spot (systematic scan)** | Scan explicitly across second-order effects, tail risks, misuse, and affected non-users — what hasn't been raised? | Unknown unknowns (a bare "what did you miss?" finds nothing) |

Then the domain pack (see the loaded reference file). For business ideas, that
pack grills strategy-planner's canvas dimensions rather than inventing new ones —
GrillMe attacks the schema; strategy-planner later captures it.

**Universal core grounded in:** Kahneman, Sibony & Sunstein, *Noise*; Gary Klein,
"Performing a Project Premortem"; Hammond, Keeney & Raiffa, *Smart Choices*.

**The no-objection valve.** A lens may conclude *"no real objection here, and
here's why"* — a valid, logged outcome, not a failure. Grade a lens on the
*quality* of what it surfaces, never on whether it produced a complaint. Forcing
every lens to find fault manufactures noise. The Skeptic must genuinely *try*; if
the point holds after a real attempt, say so.

## Step 3b — Length control (don't exhaust the person)

Grilling is only worth it if it saves more than it costs. So:
- **Sense diminishing returns.** If a lens yields nothing new after one honest
  push, move on. Don't grind.
- **Kill switch.** The person can say *"synthesize now"* at any point; wrap
  immediately to a brief with what you have. Never hold them hostage to
  completeness.
- **Resumable.** The brief carries a status. A parked grill can be resumed later
  from the persisted brief — pick up the un-run lenses, don't restart.

## Step 4 — Persist the brief

The output is a durable artifact, not just a good conversation. Write it to disk
and keep updating it as you grill, so nothing is lost and it can serve as the
oracle downstream. Default path: `docs/grill-me/YYYY-MM-DD-<topic-slug>-brief.md`.
Tell the person the path once it exists.

**Working memory (this is load-bearing).** After each exchange, append to the brief's Exchange log: the question, the answer, what it implies, and the next follow-up. Re-read the brief before composing each new question, so answer #3 can inform question #7. A brief written only at the end has already forgotten the middle — that is what makes GrillMe a thought partner with memory rather than a stateless question engine.

**Freshness and confidence (fixes stale-oracle risk).** Tag each captured answer
`[firm]` (the person stated it clearly and would defend it) or `[tentative]` (a
half-thought, or said in passing). Date the brief. Downstream, treat `[tentative]`
and any high-stakes item as a hypothesis to re-confirm, not settled fact.

```markdown
# GrillMe brief — <topic>
_Date · domain · grill depth (quick/full) · status (in-progress/ready/parked)_

## The idea (as stated)
## Separate threads parked
## Exchange log (working memory)
<appended every exchange: question · answer · what it implies · next follow-up>
## Council
### Advocate — strongest case for
### Skeptic — strongest case against
### Neutral Analyst — what's missing to settle it
## Lens findings
<one block per lens: what surfaced [firm]/[tentative], decided, still open>
## Surviving objections
<Skeptic points NOT resolved — the design downstream must answer these by name>
## Assumptions still unverified
<claims needing real research or data — the to-do for a later research step>
## Converger intake
<written AS the answers to the questions the converger would ask, so it skips
re-interviewing and starts at "propose approaches" / "fill the canvas":>
- **Purpose / Audience / Constraints / Definition of done / Decomposition**
- **Objections the design must beat:** <pointer to Surviving objections>
- **Recommended converger:** <brainstorming | strategy-planner | none>
## Plan intake (when a plan is a deliverable)
<milestones · parallel workstreams · tasks with dependencies · timeline · security/rollout tripwires — enough that a project-plan step emits a real plan into a tracker (Asana / Linear)>
## Scorecard (optional — see Step 4b)
## Synthesis & recommendation
## Handoff
```

Fresh-eyes pass before calling it done: placeholders, contradictions between
lenses, vague findings — fix inline.

## Step 4c — Toward modular artifacts (next design pass, not yet built)

The brief is today a single document. The direction (DOGFOOD-FINDINGS #11) is to emit small, **scored, linked artifacts** — vision, requirements, decisions, validated-findings, open-questions — each its own note with id / type / status / score and `[[links]]`, so they survive context-clearing and downstream projects reuse them directly (the Obsidian-brain model). The brief becomes an index over them. Design pending; keep the single brief for now.

## Step 4b — Scorecard (optional, scales with weight)

Only for **heavy / high-stakes** grills, and only if the person wants it. Skip it
for light topics — a light grill needs no scorecard. When used, capture:
- per lens: value surfaced (0-3), and did it reveal a genuine blind spot? (y/n)
- overall: did this save time vs cost it? (net-positive / neutral / net-negative)
This ties the skill to the bar that matters — grilling must save more than it
costs. Track it across runs to learn which lenses earn their place.

## Step 5 — Chairman synthesis and handoff

Close with a synthesis pass: judge the whole conversation on argument strength,
not the last thing said. State plainly:
1. **What's clearer now.**
2. **What still stands against it** — unresolved objections, not buried.
3. **What needs verifying** — assumptions needing research. Name it, don't do it.
4. **The single next step** — the domain-appropriate converger, or planning.

**Run the Codex brief-close gate before handoff** (see above). Fold surviving Codex
objections into "What still stands against it"; mark cross-model agreement
high-confidence.

**The handoff contract.** Point at the converger explicitly so it uses the brief
instead of re-interviewing:

> "Problem space is settled in `<brief path>`. Converger: read the brief. The
> understand / clarify / decompose phase is DONE — the Converger intake answers it.
> Confirm the framing in one line, then start at *propose approaches* (brainstorming)
> or *fill the canvas* (strategy-planner). Grade options against the Lens findings,
> and answer every Surviving objection by name. Trim the solution (YAGNI), keep the
> brief's context as fixed constraints."

Offer to commit the finished brief durably via **record-knowledge**. Then GrillMe
returns for Mode B to re-grill the chosen design before writing-plans. Stop there.

## Red flags — you're doing it wrong if…

| Thought | Reality |
|---|---|
| "This idea is great, let me confirm that" | If every lens agrees, you flattered. Find the real objection. |
| "The brief's silent here, but I know what they'd say" | You are not the oracle. Surface the gap; never invent their answer. |
| "Every lens must produce a flaw or I didn't grill hard" | A lens with no real objection says so, with reasons. Manufactured objections are noise. |
| "My Skeptic hat is independent enough" | One model can't fully surprise itself. Run the Codex gate; never call the council real if you skipped it. |
| "I'll build the business lenses from scratch" | Reuse strategy-planner's 9 dimensions. GrillMe attacks the schema; it doesn't rebuild it. |
| "I'll keep grilling until every lens is exhausted" | Diminishing returns and the kill switch exist. Grilling must save more than it costs. |
| "Let me just start building the thing we discussed" | GrillMe never writes code or scaffolds. Hand to the converger. |
| "I'll spin up a research agent to check this" | GrillMe doesn't spawn a fleet. Two bounded exceptions only: the Codex gate, and a single researcher when a grill hits a ground-truth unknown. Otherwise name the research in the brief. |
| "They gave me three projects, I'll grill all at once" | Decompose first. Grill one; park the rest. |
| "The brief can live in the chat" | The brief is the deliverable and the downstream oracle. It lands on disk. |
| "I'll grill my own design and approve it myself" | Mode B judges consistency and brief-fidelity alone; every net-new call goes to the person. |
