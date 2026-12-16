#!/usr/bin/env bash
set -euo pipefail

cd /opt/data/workspace
export COMPETITIVE_RESEARCH_OUTPUT_ROOT=/opt/data/workspace/Knowledge/competitive-research

output="$(
  /opt/hermes/.venv/bin/python /opt/data/skills/competitive-research/scripts/daily-research-run.py 2>&1
)" || {
  printf '%s\n' "$output"
  exit 1
}

pulse="$(
  printf '%s\n' "$output" | awk '
    /^={60}$/ {
      inside = !inside
      next
    }
    inside { print }
  '
)"

if [ -n "$pulse" ]; then
  printf '%s\n' "$pulse"
else
  printf '%s\n' "$output"
fi
