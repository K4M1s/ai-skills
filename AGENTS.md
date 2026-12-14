# AGENTS.md

This repo is a collection of portable agent skills in the
[Agent Skills](https://agentskills.io/specification) format. The same skill
must work in Claude Code, OpenCode, Codex, GitHub Copilot, Gemini CLI and any
other agent that reads `SKILL.md`.

## Layout

```
skills/<name>/SKILL.md      one folder per skill (required)
skills/<name>/scripts/      optional: executable helpers
skills/<name>/references/   optional: docs loaded only when needed
skills/<name>/assets/       optional: templates and static files
scripts/validate.py         spec validator (also runs in CI)
scripts/link.sh             symlinks skills into local agent folders
.claude-plugin/             lets Claude Code install the repo as a plugin
```

To create or change a skill, follow `skills/manage-skills/SKILL.md`.

## Rules for every skill

**Frontmatter: only spec fields.** `name` (lowercase, hyphens, ≤ 64 chars,
same as the folder) and `description` (≤ 1024 chars) are required. `license`,
`compatibility` and `metadata` are optional. Do not use agent-specific fields
(e.g. Claude Code's `disable-model-invocation`, `model`, `context`): other
agents ignore them and the validator warns about them. `allowed-tools` is
experimental; avoid it.

**The description is the trigger.** Agents see only `name` and `description`
until they decide to load a skill. Write what the skill does *and* when to use
it, in the third person, with the words the user actually types (include
Polish phrasings where useful). State when it should *not* be used if it could
be confused with another skill.

**Stay agent-neutral.** Write "run the command", "edit the file", "search the
code", not the tool names of one agent (`Bash`, `Edit`, `TodoWrite`, ...).
Don't assume a specific model, slash commands or agent-only features.

**Progressive disclosure.** Keep `SKILL.md` under 500 lines, ideally far less.
Move long reference material into `references/` and link it with a relative
path, one level deep, saying when to read it.

**Prefer scripts for deterministic work.** If a step must always be done the
same way (parsing, generating, checking), put it in `scripts/` and tell the
agent to run it. Scripts must be POSIX `sh`/`bash` or stdlib-only Python 3,
executable, and called with paths relative to the skill folder.

**Few, focused skills.** Every description is loaded into every session.
Extend an existing skill rather than adding an overlapping one.

**No secrets, no personal data.** This repo is public.

## Before committing

```sh
python3 scripts/validate.py   # must pass
scripts/link.sh               # refresh local symlinks
```

Commit messages: `feat(skills): add <name>`, `fix(<name>): ...`,
`docs: ...`, `chore: ...`.
