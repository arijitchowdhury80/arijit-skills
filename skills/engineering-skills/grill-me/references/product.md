# Domain pack — product / software

Run on top of the universal core. Quick grill: pick the 4-6 that bite hardest for
this idea. Full grill: work the table. Order roughly front-to-back — evidence
before execution, because a product that scopes, demos, and ships an unvalidated
problem fails no matter how well built.

| Lens | The question it forces | The failure it catches |
|---|---|---|
| **Problem evidence** | What observed behavior proves the problem is frequent, painful, and underserved today? | Building for a problem nobody has |
| **Value validation** | What experiment shows people adopt, switch, or pay — not merely praise the concept? | Praise mistaken for demand |
| **Alternatives / switching cost** | The real competitor is the current workflow. What's the migration cost and lock-in? | Losing to "good enough" status quo |
| **Business viability** | Pricing, unit economics, market size, strategic fit — does the money work? | Useful software that can't sustain itself |
| **Deliverables** | What exactly ships in v1? Definition of done? | Fuzzy scope that never lands |
| **Usability / accessibility** | Can users discover, understand, and complete the core job — across abilities? | A capable product nobody can drive |
| **Reliability / operations** | SLOs, failure modes, observability, support, rollback, recovery? | Ships, then can't be run safely |
| **Security (threat model)** | Assets, actors, trust boundaries, abuse cases, mitigations, residual risk. | Three security prompts standing in for a threat model |
| **Privacy / compliance** | Data minimization, consent, retention, residency, regulatory exposure? | Legal/ethical exposure treated as "security later" |
| **Positioning + distribution** | Not just the category: which channel reaches buyers repeatedly and economically, and who owns the purchase? | No repeatable route to the buyer |
| **Press release** | Can the launch note state a specific customer, problem, measurable benefit, and credible differentiation? (Valuable infra is often "boring.") | A value prop that won't resolve |
| **Demo** | What end-to-end task demonstrates the promised outcome under realistic conditions? | Spectacle hiding weak utility |
| **Measurement** | Baseline, success metric, guardrail metrics, instrumentation — impact vs activity? | Can't tell if it worked |
| **Implementation** | Which technical assumptions threaten the next evidence-producing milestone? | Hand-waving the hard part; premature scale worry |
| **Team** | Who builds and runs it? Skills gap? Single point of failure? | Fantasy staffing |
| **Execution** | Decision thresholds, evidence deadlines, and pivot/stop actions defined *before* testing? | Kill criteria that stay rhetorical |
| **Accessibility** | Semantic structure, keyboard/focus order, contrast, alt text, video captions — is there a pre-publish a11y gate? | Polished but inaccessible pages; compliance + brand risk |
| **Consistency & concurrency** (if built on an external system-of-record) | Version-pinning / immutable revisions, freshness checks, multi-user locking, publish atomicity / idempotency / rollback? | Silent overwrite; stale renders; half-published pages |

**Grounded in:** Marty Cagan, *Inspired* (value / usability / feasibility /
business-viability risks); Teresa Torres, *Continuous Discovery Habits*
(opportunity mapping, assumption testing); NIST *Secure Software Development
Framework* (SP 800-218).

**Converger:** hand to `brainstorming` to converge to a design and spec.
