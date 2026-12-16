# GrillMe brief — Slack "who's-around" bot
_2026-08-20 · full grill · ready for converger_

## The idea (as stated)
A Slack bot that shows, at a glance, who on my team is online, in a meeting, on
PTO, or heads-down, so I stop DMing people who can't answer.

## Separate threads parked
- A broader "team analytics dashboard" idea — parked, not this.

## Council
### Advocate — strongest case for
Cheap to build on Slack's presence + calendar APIs; removes a daily friction;
sticky once a team relies on it.
### Skeptic — strongest case against
Slack already shows presence dots. The real signal (heads-down vs free) needs
calendar access people may not grant. Thin wedge over the native feature.
### Neutral Analyst — what's missing to settle it
Whether calendar-derived status is accurate enough to trust, and whether teams
will grant calendar scope. Both unknown without a probe.

## Lens findings
- **Vision:** "never ping someone who can't answer." Clear.
- **Audience:** lead-heavy teams of 5–15 in one Slack workspace. NOT for async
  or huge orgs.
- **Deliverables:** a `/around` command + a channel status board. That's v1.
- **Security:** reads calendars — sensitive. Free/busy only, never event titles.
- **Execution:** first milestone = presence-only board, no calendar, in 1 week.

## Surviving objections
1. Calendar scope consent may be too low to make status accurate.
2. Marginal value over Slack's native presence until calendar is wired.

## Assumptions still unverified
- Teams will grant calendar free/busy scope to a bot. (needs a probe)
- Free/busy is a good proxy for "can answer now." (needs data)

## Converger intake
- **Purpose:** stop people DMing teammates who can't respond right now.
- **Audience:** lead-heavy Slack teams of 5–15; not async-first, not huge orgs.
- **Constraints:** Slack-only v1; calendar reads limited to free/busy; ship v1 in
  ~1 week; no event titles ever stored.
- **Definition of done:** `/around` command + a live channel status board.
- **Decomposition:** build presence-only board first; wire calendar second;
  team-analytics dashboard is a separate parked project.
- **Objections the design must beat:** the two Surviving objections above.

## Synthesis & recommendation
Worth a v1, but scoped to presence-only first to de-risk the calendar-consent
unknown. Recommendation: build the presence board, then probe calendar consent
before investing in calendar-derived status.

## Handoff
Ready for the converger. Problem space settled here.
