#!/usr/bin/env bash
# Symlink every skill in this repo into the skill directories of local agents.
#
# This is "dev mode" for the machine you author skills on: the agents read
# skills straight from this checkout, so an edit (or `git pull`) is live
# immediately and new skills appear after re-running this script.
#
# Other machines/users can install with `npx skills` instead (see README).
#
# Usage:
#   scripts/link.sh            # link all skills, prune stale links
#   scripts/link.sh --dry-run  # show what would change
#
# Targets (override with AI_SKILLS_TARGETS="dir1 dir2"):
#   ~/.claude/skills    Claude Code (OpenCode reads it too)
#   ~/.agents/skills    shared location: Codex, OpenCode, Gemini CLI, ...
#   ~/.copilot/skills   GitHub Copilot     (only if ~/.copilot exists)
#   ~/.gemini/skills    Gemini CLI         (only if ~/.gemini exists)
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
SKILLS="$REPO/skills"
DRY=0
[[ "${1:-}" == "--dry-run" ]] && DRY=1

run() { if ((DRY)); then echo "  [dry-run] $*"; else "$@"; fi; }

if [[ -n "${AI_SKILLS_TARGETS:-}" ]]; then
  read -r -a TARGETS <<<"$AI_SKILLS_TARGETS"
else
  TARGETS=("$HOME/.claude/skills" "$HOME/.agents/skills")
  [[ -d "$HOME/.copilot" ]] && TARGETS+=("$HOME/.copilot/skills")
  [[ -d "$HOME/.gemini" ]] && TARGETS+=("$HOME/.gemini/skills")
fi

for target in "${TARGETS[@]}"; do
  echo "→ $target"
  run mkdir -p "$target"

  for skill in "$SKILLS"/*/; do
    skill="${skill%/}"
    name="$(basename "$skill")"
    [[ -f "$skill/SKILL.md" ]] || continue
    link="$target/$name"

    if [[ -L "$link" ]]; then
      if [[ "$(readlink "$link")" == "$skill" ]]; then
        continue  # already linked
      fi
      echo "  ! $name: symlink points elsewhere ($(readlink "$link")), skipping"
    elif [[ -e "$link" ]]; then
      echo "  ! $name: a real file/dir already exists, skipping (remove it to link)"
    else
      echo "  + $name"
      run ln -s "$skill" "$link"
    fi
  done

  # Prune links into this repo whose skill no longer exists.
  for link in "$target"/*; do
    [[ -L "$link" ]] || continue
    dest="$(readlink "$link")"
    if [[ "$dest" == "$SKILLS/"* && ! -e "$dest" ]]; then
      echo "  - $(basename "$link") (removed from repo)"
      run rm "$link"
    fi
  done
done
