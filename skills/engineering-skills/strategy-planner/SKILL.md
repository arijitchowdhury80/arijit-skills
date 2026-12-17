---
name: strategy-planner
description: "Use when making a product-level direction decision — what to build, for whom, and why — producing a 9-section Strategy Canvas (FULL, default) or Lean Canvas (QUICK, for unvalidated hypotheses). Do NOT use when the goal is an implementation plan or coding steps — use superpowers:writing-plans or the embedded planning phase of module-builder, frontend-builder, or feature-builder instead."
user-invocable: true
---

# Product Strategy

You are developing a product strategy for **$ARGUMENTS**.

## Mode Selection

- **FULL MODE (default)** — Use the 9-section Strategy Canvas below. Choose this for committed product work, roadmap planning, or any strategy that will guide real investment.
- **QUICK MODE** — Use the Lean Canvas at the bottom of this skill. Choose this when the user says "lean", "quick", "hypothesis", or is exploring a new/unvalidated idea without commitment.

Announce which mode you're using and why before proceeding.

---

# FULL MODE: Product Strategy Canvas (9 sections)

## Step 1: Gather Context

- If the user provides market data, competitive analysis, or business context, read it first.
- If a workspace exists (`docs/workspace/{feature}/`), read `_status.md` and prior outputs.
- Read existing architecture docs or specs if referenced.

## Step 2: Build the Strategy Canvas

### 1. Vision
- What are we aspiring to achieve?
- How can we inspire the team and users?
- What values do we uphold?

### 2. Market Segments
- Markets are defined by people's problems (Jobs to Be Done), not demographics.
- Who is our first/primary segment? Why this segment first?
- What are their desired outcomes and constraints?

### 3. Relative Costs
- Are we optimizing for low cost (high volume, thin margins) or unique value (premium, defensible)?
- What's our cost position relative to alternatives?

### 4. Value Propositions
For each target segment:
- **What before**: Customer's current situation, pain, friction
- **How**: How our product delivers the solution
- **What after**: The improved outcome
- **Alternatives**: What customers use today instead

### 5. Trade-offs
- What will we NOT do? What's out of scope?
- How does saying "no" create focus and amplify our value?
- What features/markets are we deliberately ignoring?

### 6. Key Metrics
- **North Star Metric**: Single metric that captures overall value delivery
- **OMTM (One Metric That Matters)**: The one metric to optimize this quarter
- How do these connect to the vision?

### 7. Growth
- Sales-led or product-led growth?
- Primary acquisition channels
- How do we scale? What are the unit economics?

### 8. Capabilities
- What competencies do we need to win?
- What do we build vs. buy vs. partner?
- What capabilities must we develop that we don't have today?

### 9. Defensibility (Can't/Won't Copy)
- Why can't competitors easily replicate this?
- Network effects, switching costs, data moats, IP, brand?
- What barriers to entry exist?

## Step 3: Validate Coherence

After filling all 9 sections, check:
- Do the elements reinforce each other? (Vision aligns with segments, value props support growth strategy, trade-offs protect focus)
- What must be true for this strategy to work? (These are your critical hypotheses)
- Where is the strategy weakest?

## Step 4: Surface Key Hypotheses

List 3-5 assumptions that must hold for the strategy to succeed. For each:
- State the hypothesis clearly
- Rate confidence (high/medium/low)
- Suggest a low-effort experiment to test it

## Step 5: Save Output

Save to the workspace:
```
docs/workspace/{feature}/XX-strategy.md
```

Update `_status.md`: mark strategy as complete, note key hypotheses and trade-offs.

## Notes

- Strategy is about making choices, not describing everything. The trade-offs section is the most important — it defines focus.
- Revisit quarterly as market conditions change.
- If this is an internal tool (not a commercial product), sections 3, 7, and 9 may be lighter — but don't skip them entirely. Even internal tools compete for time and attention.

---

# QUICK MODE: Lean Canvas (rapid hypothesis testing)

Use this mode when the user is exploring a new or unvalidated idea and needs fast alignment on hypotheses, not a committed strategy.

## Step 1: Gather Context

- If the user provides product descriptions, market data, or research, read them first.
- If a workspace exists (`docs/workspace/{feature}/`), read `_status.md` and prior outputs.

## Step 2: Build the Lean Canvas

### 1. Problem
- Top 3 customer problems or needs
- What pains and frustrations do they experience?
- What unsatisfactory solutions exist today?

### 2. Solution
- Top 3 features or approaches that address the problems
- How each feature maps to a specific problem
- What makes this solution novel or better than existing approaches?

### 3. Unique Value Proposition (UVP)
- One clear sentence: why customers choose this over alternatives
- What makes this different (not just "better")?
- Can a non-expert understand this in 5 seconds?

### 4. Unfair Advantage
- What can't competitors easily copy?
- Network effects, proprietary data, brand, relationships, IP, switching costs?
- If you can't name one, that's a risk worth flagging.

### 5. Customer Segments
- Who is the target customer? Be specific.
- Who are the early adopters (the first people who will pay/use)?
- How large is the addressable market?

### 6. Channels
- How do customers discover and try the product?
- Primary acquisition channels (organic, paid, referral, sales)
- What's the path from awareness to first use?

### 7. Revenue Streams
- How does this make money?
- Pricing model (subscription, usage-based, one-time, freemium)
- What's the expected revenue per customer?

### 8. Cost Structure
- Key fixed costs (infrastructure, team, tools)
- Key variable costs (per-customer, per-transaction)
- What's the cost to acquire a customer (CAC)?

### 9. Key Metrics
- **Activation**: How do users get value quickly?
- **Retention**: What brings them back?
- **Revenue**: What drives financial success?
- **North Star**: One metric that captures overall health

## Step 3: Surface Key Hypotheses (Quick Mode)

The Lean Canvas is a set of hypotheses, not facts. After completing it:

1. List the 3-5 riskiest assumptions (lowest confidence, highest impact if wrong)
2. For each, suggest a validation experiment:
   - Landing page test, user interview, prototype, data analysis, concierge MVP
3. Order experiments by effort (cheapest first)

## Step 4: Save Output (Quick Mode)

Save to the workspace:
```
docs/workspace/{feature}/XX-lean-canvas.md
```

Update `_status.md`: mark lean-canvas as complete, note top hypotheses.

## Notes (Quick Mode)

- Lean Canvas is a brainstorming and alignment tool, not a strategy document. If the idea gets committed, upgrade to FULL MODE (Strategy Canvas).
- Known limitations: "Problem" and "Segments" overlap (markets ARE defined by problems). "Solution" and "UVP" overlap. This is by design — it's meant to be fast, not rigorous.
- For internal tools: sections 6-8 (Channels, Revenue, Costs) still apply — replace "revenue" with "value delivered" and "cost" with "investment required."
- Update the canvas as you learn. It's a living document, not a one-time exercise.

---

### Attribution

- FULL MODE adapted from Pawel Huryn's product-strategy (pm-skills, MIT license). 9-section Product Strategy Canvas.
- QUICK MODE adapted from Pawel Huryn's lean-canvas (pm-skills, MIT license). Framework by Ash Maurya (*Running Lean*).
