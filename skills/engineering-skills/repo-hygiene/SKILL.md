---
name: repo-hygiene
description: Systematic, safety-gated cleanup of junk and residual files in a repository - Finder/.DS_Store debris, __pycache__, build output, stale run evidence, orphaned screenshots, gitignored accumulation. Use whenever the user asks to "clean up the repo", "remove junk/leftover/residue files", "reclaim disk space", "what can we delete", mentions a folder "full of crap" or "clutter", asks what is safe to delete, or wants a periodic hygiene pass - even if they name no specific folder. Also use before any bulk deletion the user requests, because the archive-then-delete discipline in this skill is what makes bulk deletion reversible.
---

# Repo Hygiene

Clean residue out of a repository without ever destroying something the user
wanted. The method below was validated on a real 641MB -> 505M cleanup that
reclaimed ~136M with zero tracked-file loss. It exists because unstructured
cleanup has repeatedly gone wrong in this portfolio: evidence deleted that
open tasks still needed, and "unreferenced" files that were actually load-bearing.

The one rule that matters most, learned the hard way: **deletion commands take
their arguments ONLY from a generated list file on disk, never from memory.**
In the validating run, one deletion batch typed from recall destroyed 12
evidence directories outside the verified list. A path the model "remembers"
is a hypothesis; a path read from the list file is a fact. This rule is not
bureaucracy - it is the seatbelt.

## Phase 0: Inventory (read-only)

Survey before judging anything:

```bash
du -sh <root>                       # total size
du -sh <root>/* <root>/.* | sort -rh | head -25
git status --ignored --porcelain    # tracked vs untracked vs ignored split
git ls-files | wc -l                # what is actually in the repo
cat .gitignore                      # and any nested .gitignore files
```

Key distinction: `gitignore` names a path = someone previously classified that
path as non-source. But committed files stay tracked even after a gitignore
rule is added (a real incident: `stage6-looks/screenshots` was listed in
.gitignore yet its PNGs were tracked). Always confirm with
`git ls-files <path>` before treating a gitignored path as untracked.

## Phase 1: Classify into tiers

**Tier A - pure junk, delete straight, no archive needed:** `.DS_Store`,
`__pycache__/`, `*.pyc`, `dist/` and other build output, `test-results/`,
`playwright-report/`, stale `*.log`, tool dump dirs (e.g. `.playwright-mcp`).
These regenerate or are OS debris. Verify "build output" by checking a build
script exists that recreates it.

**Tier B - gitignored local output and root strays:** run-output dirs the
gitignore names by path, plus one-off screenshots/debug dumps sitting in the
repo root that no doc references. Grep for references before calling a stray
orphaned.

**Tier C - stale untracked evidence:** old run/checkpoint/analysis dirs, old
raw snapshots, generated output folders. These are the dangerous tier: they
are untracked, so deletion is permanent (no git recovery), and they are where
"referenced by a doc I didn't grep" lives. Everything below exists for Tier C.

Present the tier table to the user with sizes before deleting anything.

## Phase 2: Reference sweep for Tier C

Never judge a Tier C candidate stale by date alone. Run the bundled sweep:

```bash
python3 -I ~/.claude/skills/repo-hygiene/scripts/reference_sweep.py --repo <repo-root> \
  --candidates candidates.txt \
  --extra-corpus /path/to/Obsidian/vault (if one exists) \
  --out sweep-results.json
```

The candidates file lists repo-relative paths, one per line. The script
searches every corpus text file for each candidate's basename and writes a
three-way classification:

- `kept_ref` - referenced by a file outside all candidates, or by the vault. KEEP.
- `ref_by_candidate` - referenced only from inside another candidate tree. KEEP (conservative).
- `no_ref` - zero references anywhere. Deletable.

Treat `no_ref` as necessary, not sufficient. Phase 3 adds what grep cannot see.

## Phase 3: Active-work guard

Grep cannot know that a run directory is the evidence base of a task the user
is actively working on. Before finalizing the delete list:

1. Read the session's work-state / open-task list. Any candidate tied to an
   open or paused task is excluded, no matter its reference count.
2. Apply an mtime floor. Default: keep everything modified in the last 7 days;
   ask the user for the floor they want. Runs from "this week" are cheap to
   keep and expensive to lose.
3. When in doubt between deleting and keeping, keep. Disk is cheaper than
   evidence.

Write the final delete list to disk. From here on, that file is the single
source of truth for what gets removed.

## Phase 4: Archive before delete

Every Tier B and Tier C item goes into a dated tarball OUTSIDE the repo
(sibling directory, not inside it - an archive inside the repo defeats the
space reclaim):

```bash
tar -czf <sibling-dir>/<project>-cleanup-<date>.tar.gz -T delete-list.txt
tar -tzf <tarball> | wc -l        # member count - record it
gzip -t <tarball> && echo OK      # integrity check - do not skip
```

Spot-check that the biggest and most important members are present before
removing anything. Tier A items skip the archive (regenerable by definition).

## Phase 5: Delete, mechanically

The permission layer commonly denies bulk deletion forms (`xargs rm -rf`,
loops over a list). Plan for chunked, explicit deletions from the start:

1. Read the delete list file. Split into chunks of ~10-25 paths.
2. Issue each chunk as an explicit `rm -r` command whose arguments are copied
   verbatim from the file output. If a path is not in the file, it does not
   get deleted - no exceptions, even if it "looks like the same pattern."
3. Before each chunk: sanity-check the paths against the list. After the
   incident that motivated this skill, the difference between reading the
   list and recalling it was 12 lost evidence directories.

## Phase 6: Post-checks and report

```bash
git status --porcelain | grep -E "^ ?D"   # MUST be empty
du -sh <root>                              # before vs after
```

If any tracked file shows as deleted, restore it immediately with
`git checkout -- <path>` and flag the gitignore/tracked mismatch in the
report. Report honestly: sizes reclaimed per tier, archive location and size,
anything excluded by the active-work guard and why, and any incident (what was
deleted outside the list, whether the archive covers it, and the recovery
path). Never bury a deletion mistake - the user plans recoveries around
accurate reports.

## Report format

# Hygiene report
| Tier | Items | Reclaimed | Disposition |
(per-tier table)
- Archive: <path>, <size>, member count, integrity check result
- Excluded by active-work guard: <list + reason>
- Post-checks: tracked deletions = 0, sizes before/after
- Incidents: <none, or full disclosure with recovery path>

## Retention policy

If the repo has a retention doc (look for NAMING-AND-RETENTION.md or similar
under docs/), read it first - it encodes earlier retention decisions. If none
exists and this is a recurring cleanup target, offer to create one from this
run's classifications so the next pass starts from policy, not scratch.
