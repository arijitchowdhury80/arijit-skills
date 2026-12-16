---
name: root-cause-sweep
description: Close a bug at the class level, not the instance. Use after diagnosing any bug, test failure, or defect, and BEFORE claiming it fixed — especially for a recurring issue ("this keeps happening", "same bug again", "you fixed this yesterday"). Enforces AIOS guardrail #5 (no lipstick on the pig, no symptom patches). Names the root cause, sweeps every instance across code AND published artifacts, fixes the generator/template/skill, and logs a prevention heuristic.
---

# Root-Cause-and-Sweep

A fix is not done until the whole CLASS is closed. This kills the #1 recurrence failure from Arijit's retrospective: patching one output while the same bug lives on in N other places.

## The mandatory closing steps

Run these before saying a bug is fixed:

1. **Name the root cause** — the underlying mechanism, not the symptom. "The chart is blank" is a symptom; "the render reads `activity` as a string but the API returns objects" is the cause. Write it in one sentence.
2. **Sweep every instance** — grep/search the class across:
   - the whole repo (`grep -rn "<pattern>"`), not just the file you were looking at,
   - every PUBLISHED / served / deployed artifact (the live copy, the inlined data, the other reports/pages — the "17 others" trap),
   - sibling projects if the same generator/skill feeds them.
   List what you found. If you find one, assume there are more until the sweep proves otherwise.
3. **Fix the source, not the output** — patch the generator, template, skill, or shared function that PRODUCES the bug. Editing one rendered output and leaving the generator intact = the bug returns next run.
4. **Verify the class is closed** — re-run the sweep; confirm zero remaining instances; check the user-visible surface (guardrail #1 Done-Means-Live).
5. **Log the prevention heuristic** — one line to the project lessons log / memory: symptom → root cause (named mechanism) → fix → the heuristic that stops the class recurring. Recall this FIRST next time a similar bug appears.

## Red flags that mean you're about to symptom-patch

- "I'll just fix this one and move on" → sweep first.
- Editing a rendered file (`index.html`, a report, an inlined JSON) without touching the code that generated it.
- "It works now" after changing the instance you were staring at, without grepping for siblings.
- A bug the user says recurs — that is proof the last fix was a symptom patch. Find the generator.

## Output
State: the named root cause, the sweep results (N instances found across which files/artifacts), the generator-level fix, the verification, and the logged heuristic.
