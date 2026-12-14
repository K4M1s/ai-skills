---
name: manage-skills
description: Create, update, rename or delete the user's agent skills (SKILL.md) in their ai-skills Git repository, which is the single source of truth for all their skills. Use whenever the user asks to create a new skill, turn a workflow into a skill, improve, edit or fix an existing skill, or remove one — e.g. "make a skill for X", "update the review skill", "stwórz skill", "zaktualizuj skill", "dodaj do skilli". Always save skills in this repo, never directly in ~/.claude/skills, ~/.agents/skills or another agent's folder.
license: MIT
---

# Manage skills in the ai-skills repo

All of the user's skills live in one Git repo and are linked from there into
every agent's skill folder. A skill written anywhere else gets lost and is not
shared with the other agents, so every create, update or delete happens in the repo.

## 1. Find the repo

Run `scripts/find-repo.sh` from this skill's folder. It prints the repo root:
it follows this skill's own symlink back to the repo, and otherwise checks
`$AI_SKILLS_REPO`, then `~/ai-skills`.

If it fails, the skill was installed as a copy. Ask the user where their
clone is, or whether to clone it, and do not write the skill anywhere else.

Read the repo's `AGENTS.md` before changing anything: it holds the conventions
every skill must follow.

## 2. Make the change

**New skill**
1. Agree on what it should do, and when it should and should not trigger. Ask
   for a real example of the workflow if you do not have one: skills distilled
   from real use work better than invented ones.
2. Check `skills/` for an existing skill that overlaps. Extending it is usually
   better than adding a second skill with a similar description.
3. Create `skills/<name>/SKILL.md` following `AGENTS.md`. The name is lowercase
   with hyphens and matches the folder.

**Update**: edit the files in `skills/<name>/` in the repo. If the path you
were given is a symlink, resolve it and edit the repo copy.

**Rename / delete**: `git mv` or `git rm` the folder.

## 3. Validate and link

From the repo root:

```sh
python3 scripts/validate.py <name>   # must pass
scripts/link.sh                      # links new skills, prunes deleted ones
```

Fix every validation error. Some agents only rescan skills at startup, so tell
the user a restart may be needed to pick up a new skill.

## 4. Commit

Show the user a short summary of the change, then commit only the skill's
files with a message like `feat(skills): add <name>` or
`fix(<name>): <what changed>`. Push only when the user asks to.
