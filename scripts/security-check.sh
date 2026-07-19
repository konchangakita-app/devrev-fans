#!/usr/bin/env bash
# Security scan for devrev-fans skills before publishing.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DIR="${REPO_ROOT}/skills"
FAILED=0

echo "=== devrev-fans Security Check ==="
echo "Scanning: $SKILLS_DIR"
echo

check() {
  local label="$1"
  local pattern="$2"
  local extra_args="${3:-}"

  local matches
  matches=$(grep -rn "$pattern" $extra_args "$SKILLS_DIR" 2>/dev/null || true)

  if [[ -n "$matches" ]]; then
    echo "FAIL: $label"
    echo "$matches" | head -20
    if [[ $(echo "$matches" | wc -l) -gt 20 ]]; then
      echo "... (truncated)"
    fi
    echo
    FAILED=1
  else
    echo "PASS: $label"
  fi
}

# JWT tokens (eyJ followed by base64-like chars, 20+ chars; exclude truncated examples ending with ...)
jwt_matches=$(grep -rn 'eyJ[A-Za-z0-9_-]\{20,\}' \
  --include=*.py --include=*.md --include=*.html --include=*.js --include=*.json \
  "$SKILLS_DIR" 2>/dev/null | grep -v '\.\.\."' || true)
if [[ -n "$jwt_matches" ]]; then
  echo "FAIL: Hardcoded JWT tokens"
  echo "$jwt_matches" | head -20
  echo
  FAILED=1
else
  echo "PASS: Hardcoded JWT tokens"
fi

# Personal paths (exclude generic examples)
check "Personal user paths" '/Users/skon\|/Users/ribhu' \
  "--include=*.py --include=*.md --include=*.html --include=*.js"

# Secret files
if find "$SKILLS_DIR" -type f \( -name '.env' -o -name 'vault.json' -o -name 'deploy.env' \) 2>/dev/null | grep -q .; then
  echo "FAIL: Secret files found (.env, vault.json, deploy.env)"
  find "$SKILLS_DIR" -type f \( -name '.env' -o -name 'vault.json' -o -name 'deploy.env' \)
  FAILED=1
else
  echo "PASS: No secret files"
fi

# Runtime output directories
if find "$SKILLS_DIR" -type d -name 'out' -path '*/code/out' 2>/dev/null | grep -q .; then
  echo "FAIL: Runtime output directories (code/out/) found"
  find "$SKILLS_DIR" -type d -name 'out' -path '*/code/out'
  FAILED=1
else
  echo "PASS: No runtime output directories"
fi

# Evaluation results (local only)
if find "$SKILLS_DIR" -name 'evaluation_results.json' 2>/dev/null | grep -q .; then
  echo "FAIL: evaluation_results.json found (should not be published)"
  find "$SKILLS_DIR" -name 'evaluation_results.json'
  FAILED=1
else
  echo "PASS: No evaluation_results.json"
fi

echo
if [[ $FAILED -eq 1 ]]; then
  echo "Security check FAILED. Fix issues before publishing."
  exit 1
else
  echo "Security check PASSED."
fi
