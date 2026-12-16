#!/usr/bin/env bash
# Adversarial review of GrillMe lens packs by Codex (GPT-5.x), run as an
# independent foreign-model critic. Reviews the PLAYBOOKS THEMSELVES — not any
# idea, not any code — asking: what lenses are missing, wrong, or shallow, and
# what named framework should ground each pack.
#
# Runs all packs in parallel (one Codex agent per pack), read-only sandbox so
# nothing on disk is touched. Each review's final message lands in reviews/.
#
# Usage:  bash review-packs.sh
# Output: <grill-me>/evals/reviews/<pack>.review.md   (+ .log for the raw stream)

set -uo pipefail

# Resolve the grill-me skill root from this script's location (…/evals/scripts).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
PACK_DIR="$SKILL_ROOT/references"
CORE="$SKILL_ROOT/SKILL.md"
OUT_DIR="$SKILL_ROOT/evals/reviews"
mkdir -p "$OUT_DIR"

# Packs to review. "core" reviews the universal core lens table inside SKILL.md;
# the rest are the domain packs. 4 domain packs + core = 5 targets, still run in
# parallel (the machine, not the count, is the limit).
declare -a TARGETS=("product" "business" "writing" "research")

PROMPT='You are an independent adversarial reviewer. Below (in the <stdin> block) is a "lens pack" from a skill called GrillMe — a checklist of interrogation lenses used to stress-test an idea in one domain. Review the PLAYBOOK ITSELF, not any idea and not any code. Your job is to break confidence that this playbook is thorough and correct.

Answer these, specifically and tersely:
1. MISSING: which important lenses for this domain are absent? Name each and one line on why it matters.
2. WRONG/WEAK: which listed lenses are misleading, shallow, or badly worded? Quote and fix.
3. GROUND IT: name 1-3 respected, real frameworks or authorities this pack should cite to be credible (author + work).
4. VERDICT: is this pack thorough enough to ship as a v1? One paragraph, no hedging. Prefer one strong critique over many weak ones.

Do not validate it. Assume it is shallow until the text proves otherwise.'

run_one () {
  local name="$1" file="$2"
  echo "[start] $name -> $OUT_DIR/$name.review.md"
  # Content on stdin (appended as <stdin> block); prompt as arg; read-only.
  cat "$file" | codex exec \
      -s read-only \
      --skip-git-repo-check \
      --ephemeral \
      -C "$SKILL_ROOT" \
      -o "$OUT_DIR/$name.review.md" \
      "$PROMPT" \
      > "$OUT_DIR/$name.log" 2>&1
  echo "[done ] $name (exit $?)"
}

echo "== Codex adversarial review of GrillMe packs =="
echo "skill root: $SKILL_ROOT"
pids=()
# Core lives inside SKILL.md; the packs are separate files.
run_one "core" "$CORE" &
pids+=($!)
for t in "${TARGETS[@]}"; do
  run_one "$t" "$PACK_DIR/$t.md" &
  pids+=($!)
done

# Supervisor: wait for every agent; kill condition is simply all-complete.
fail=0
for pid in "${pids[@]}"; do
  wait "$pid" || fail=$((fail+1))
done

echo "== all reviews finished ($fail failures) =="
echo "results in: $OUT_DIR"
ls -la "$OUT_DIR"/*.review.md 2>/dev/null
exit "$fail"
