#!/usr/bin/env bash
# Install devrev-fans skills into DevRev Computer skills directory.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
COMPUTER_BASE="${HOME}/.devrev/computer"

usage() {
  cat <<EOF
Usage: $(basename "$0") [skill-name ...]

Install skills from devrev-fans into DevRev Computer.

Examples:
  $(basename "$0")                          # install all skills
  $(basename "$0") pat-manager             # install one skill
  $(basename "$0") pat-manager crawler-job  # install multiple

Skills are copied to: ~/.devrev/computer/<identity>/skills/
EOF
}

find_identity_dir() {
  if [[ ! -d "$COMPUTER_BASE" ]]; then
    echo "Error: $COMPUTER_BASE not found. Is DevRev Computer installed?" >&2
    exit 1
  fi

  local identities=()
  for d in "$COMPUTER_BASE"/don_identity_*; do
    [[ -d "$d" ]] && identities+=("$d")
  done

  if [[ ${#identities[@]} -eq 0 ]]; then
    echo "Error: No Computer identity found under $COMPUTER_BASE" >&2
    exit 1
  fi

  if [[ ${#identities[@]} -eq 1 ]]; then
    echo "${identities[0]}"
    return
  fi

  echo "Multiple Computer identities found:" >&2
  local i=1
  for d in "${identities[@]}"; do
    echo "  $i) $(basename "$d")" >&2
    ((i++))
  done

  local choice
  read -rp "Select identity [1]: " choice
  choice="${choice:-1}"
  echo "${identities[$((choice - 1))]}"
}

install_skill() {
  local skill="$1"
  local src="${REPO_ROOT}/skills/${skill}"
  local dest="${IDENTITY_DIR}/skills/${skill}"

  if [[ ! -d "$src" ]]; then
    echo "Error: Skill not found: $src" >&2
    exit 1
  fi

  mkdir -p "${IDENTITY_DIR}/skills"
  rsync -a --delete \
    --exclude='code/out/' \
    --exclude='evaluation_results.json' \
    --exclude='.env' \
    "$src/" "$dest/"
  echo "Installed: $skill -> $dest"
}

# Parse args
if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

IDENTITY_DIR="$(find_identity_dir)"
echo "Target: ${IDENTITY_DIR}/skills/"

if [[ $# -eq 0 ]]; then
  SKILLS=(pat-manager crawler-job kb-fetch)
else
  SKILLS=("$@")
fi

for skill in "${SKILLS[@]}"; do
  install_skill "$skill"
done

echo "Done. Restart DevRev Computer to load new skills."
