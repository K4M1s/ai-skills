# ai-skills

My agent skills for software development, in the open
[Agent Skills](https://agentskills.io) format (`SKILL.md`). One copy works in
Claude Code, OpenCode, Codex, GitHub Copilot, Gemini CLI, Cursor and the other
agents that support the standard.

## Skills

| Skill | What it does |
|---|---|
| [manage-skills](skills/manage-skills/SKILL.md) | Creates and updates skills in this repo, so every new skill ends up here |

## Install

### Everything, for all your agents (recommended)

Uses the [`skills` CLI](https://github.com/vercel-labs/skills):

```sh
npx skills add K4M1s/ai-skills -g -s '*' -y \
  -a claude-code -a opencode -a codex -a github-copilot -a gemini-cli
```

- `-s '*'` installs every skill in the repo, `-g` installs for your user
  (all projects), `-y` skips the prompts.
- Pick the agents you use with `-a`. (`--all` also works, but it targets
  every agent the CLI knows, 40+ folders.)

Keep it up to date, including skills added to the repo later:

```sh
npx skills update -g -y --discover
```

### Claude Code plugin

```
/plugin marketplace add K4M1s/ai-skills
/plugin install ai-skills@k4m1s-skills
```

### From a clone (live editing)

```sh
git clone https://github.com/K4M1s/ai-skills ~/ai-skills
~/ai-skills/scripts/link.sh
```

This symlinks each skill into `~/.claude/skills` and `~/.agents/skills` (and
`~/.copilot/skills`, `~/.gemini/skills` if those agents are installed). Edits
and `git pull` take effect immediately; re-run the script after adding or
removing skills. Use this *or* `npx skills` on a given machine, not both.

## Contributing / adding skills

Ask your agent to "create a skill for …": the `manage-skills` skill writes it
into this repo, validates it and commits it. Conventions are in
[AGENTS.md](AGENTS.md). Check everything with:

```sh
python3 scripts/validate.py
```

## License

[MIT](LICENSE)
