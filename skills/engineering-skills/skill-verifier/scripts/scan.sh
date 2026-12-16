#!/usr/bin/env bash
# scan.sh — Clone a repo to quarantine and run automated scanners
# Usage: scan.sh <github-url-or-local-path> [quarantine-dir]

set -euo pipefail

INPUT="${1:?Usage: scan.sh <github-url-or-local-path> [quarantine-dir]}"
REPO_NAME=$(basename "${INPUT}" .git)
TIMESTAMP=$(date +%s)
QUARANTINE_DIR="${2:-/tmp/skill-verify-${REPO_NAME}-${TIMESTAMP}}"
REPORT_DIR="${HOME}/Documents/SecurityAudits"
CISCO_SCANNER="/Library/Frameworks/Python.framework/Versions/3.13/bin/skill-scanner"

echo "=== Security Scan: ${REPO_NAME} ==="
echo "Quarantine: ${QUARANTINE_DIR}"
echo ""

# --- Step 1: Clone to quarantine ---
if [[ "${INPUT}" == http* || "${INPUT}" == git@* ]]; then
    echo "[1/4] Cloning ${INPUT} to quarantine..."
    git clone --depth 1 "${INPUT}" "${QUARANTINE_DIR}" 2>&1
else
    echo "[1/4] Copying local path to quarantine..."
    cp -r "${INPUT}" "${QUARANTINE_DIR}"
fi
echo ""

# --- Step 2: File inventory ---
echo "[2/4] File inventory:"
TOTAL_FILES=$(find "${QUARANTINE_DIR}" -type f -not -path '*/.git/*' | wc -l | tr -d ' ')
echo "Total files (excluding .git): ${TOTAL_FILES}"
echo ""
echo "By extension:"
find "${QUARANTINE_DIR}" -type f -not -path '*/.git/*' | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -20
echo ""

# Check for suspicious items
echo "Large files (>1MB):"
find "${QUARANTINE_DIR}" -type f -not -path '*/.git/*' -size +1M -exec ls -lh {} \; 2>/dev/null || echo "  None"
echo ""

echo "Hidden files/dirs (excluding .git):"
find "${QUARANTINE_DIR}" -name '.*' -not -name '.git' -not -path '*/.git/*' 2>/dev/null || echo "  None"
echo ""

echo "Binary files:"
find "${QUARANTINE_DIR}" -type f -not -path '*/.git/*' -exec file {} \; | grep -v "text\|empty\|JSON\|XML" | head -20 || echo "  None"
echo ""

# --- Step 3: Cisco Skill Scanner ---
echo "[3/4] Running Cisco Skill Scanner..."
if command -v "${CISCO_SCANNER}" &>/dev/null; then
    echo "--- JSON Output ---"
    "${CISCO_SCANNER}" scan "${QUARANTINE_DIR}" --lenient --format json 2>&1 || echo "Cisco scanner exited with error"
    echo ""
    echo "--- Markdown Output ---"
    "${CISCO_SCANNER}" scan "${QUARANTINE_DIR}" --lenient --format markdown 2>&1 || echo "Cisco scanner exited with error"
else
    echo "WARNING: Cisco Skill Scanner not found at ${CISCO_SCANNER}"
    echo "Skipping Layer A. Continuing with other layers."
fi
echo ""

# --- Step 4: Snyk Agent Scan ---
echo "[4/4] Running Snyk Agent Scan..."
if command -v uvx &>/dev/null; then
    uvx snyk-agent-scan@latest --skills "${QUARANTINE_DIR}" --json 2>&1 || echo "Snyk scanner exited with error (may need SNYK_TOKEN)"
else
    echo "WARNING: uvx not found. Cannot run Snyk Agent Scan."
    echo "Skipping Layer B. Continuing with Claude review."
fi
echo ""

# --- Done with automated scans ---
echo "=== Automated scans complete ==="
echo "Quarantine directory: ${QUARANTINE_DIR}"
echo "Claude deep review (Layer C) should now be performed on the quarantine directory."
echo ""
echo "Report should be saved to: ${REPORT_DIR}/${REPO_NAME}-$(date +%Y-%m-%d).md"
mkdir -p "${REPORT_DIR}"
