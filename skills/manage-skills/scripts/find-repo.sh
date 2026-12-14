#!/usr/bin/env bash
# Print the root of the ai-skills repo, or exit 1 if it cannot be found.
set -euo pipefail

is_repo() { [[ -d "$1/skills" && -f "$1/scripts/validate.py" ]]; }

# 1. This skill is normally a symlink into the repo: resolve it.
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
candidate="$(cd "$here/../../.." && pwd -P)"
if is_repo "$candidate"; then echo "$candidate"; exit 0; fi

# 2. Explicit override, then the default clone location.
for candidate in "${AI_SKILLS_REPO:-}" "$HOME/ai-skills"; do
  if [[ -n "$candidate" ]] && is_repo "$candidate"; then
    (cd "$candidate" && pwd -P); exit 0
  fi
done

echo "ai-skills repo not found: set AI_SKILLS_REPO or clone it to ~/ai-skills" >&2
exit 1
