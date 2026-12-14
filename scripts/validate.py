#!/usr/bin/env python3
"""Validate every skill in skills/ against the Agent Skills specification.

https://agentskills.io/specification

Stdlib only, so it runs anywhere (locally and in CI) without installing
anything. Exits non-zero if any skill has an error; warnings do not fail
the run unless --strict is given.

Usage:
    python3 scripts/validate.py            # validate all skills
    python3 scripts/validate.py my-skill   # validate selected skills
    python3 scripts/validate.py --strict   # treat warnings as errors
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO / "skills"

SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_BODY_LINES = 500
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse the YAML subset used in SKILL.md frontmatter.

    Supports `key: value`, quoted values, block scalars (`|`, `>`, with
    optional `-`/`+`) and one level of nested mapping (for `metadata`).
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with a '---' frontmatter line")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("frontmatter is not closed with '---'") from None

    fm_lines, body = lines[1:end], "\n".join(lines[end + 1 :])
    data: dict = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0].isspace():
            raise ValueError(f"unexpected indentation: {line!r}")
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"expected 'key: value', got {line!r}")
        key, value = key.strip(), value.strip()
        i += 1

        # Collect indented continuation lines.
        block = []
        while i < len(fm_lines) and (not fm_lines[i].strip() or fm_lines[i][0].isspace()):
            block.append(fm_lines[i])
            i += 1

        if value[:1] in ("|", ">"):
            parts = [b.strip() for b in block]
            joiner = "\n" if value[0] == "|" else " "
            data[key] = joiner.join(p for p in parts if p).strip()
        elif not value and block:
            nested = {}
            for b in block:
                if not b.strip():
                    continue
                k, s, v = b.strip().partition(":")
                if not s:
                    raise ValueError(f"expected nested 'key: value' under {key!r}, got {b!r}")
                nested[k.strip()] = unquote(v.strip())
            data[key] = nested
        else:
            # Plain multi-line scalars fold into one line.
            full = " ".join([value] + [b.strip() for b in block if b.strip()])
            data[key] = unquote(full)
    return data, body


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value


def validate_skill(skill_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"missing SKILL.md"], warnings

    try:
        fm, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    except ValueError as exc:
        return [str(exc)], warnings

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append("'name' is required")
    else:
        if len(name) > 64:
            errors.append(f"'name' is {len(name)} chars (max 64)")
        if not NAME_RE.match(name):
            errors.append(f"'name' {name!r} must be lowercase a-z, 0-9 and single hyphens")
        if name != skill_dir.name:
            errors.append(f"'name' {name!r} must match directory name {skill_dir.name!r}")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("'description' is required")
    elif len(desc) > 1024:
        errors.append(f"'description' is {len(desc)} chars (max 1024)")

    compat = fm.get("compatibility")
    if compat is not None and (not isinstance(compat, str) or not 1 <= len(compat) <= 500):
        errors.append("'compatibility' must be 1-500 chars")

    meta = fm.get("metadata")
    if meta is not None and not isinstance(meta, dict):
        errors.append("'metadata' must be a key-value mapping")

    for key in fm:
        if key not in SPEC_FIELDS:
            warnings.append(f"non-portable frontmatter field {key!r} (other agents ignore it)")
    if "allowed-tools" in fm:
        warnings.append("'allowed-tools' is experimental and not supported by every agent")

    n_lines = len(body.splitlines())
    if n_lines > MAX_BODY_LINES:
        warnings.append(f"body is {n_lines} lines; move detail to references/ (target < {MAX_BODY_LINES})")

    # Every relative link in any markdown file of the skill must resolve.
    for md in skill_dir.rglob("*.md"):
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if path and not (md.parent / path).exists():
                errors.append(f"{md.relative_to(skill_dir)}: broken link {target!r}")

    return errors, warnings


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    names = [a for a in argv if not a.startswith("-")]
    if not SKILLS_DIR.is_dir():
        print(f"no skills directory at {SKILLS_DIR}", file=sys.stderr)
        return 1

    dirs = [SKILLS_DIR / n for n in names] if names else sorted(
        p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    failed = False
    for d in dirs:
        if not d.is_dir():
            print(f"✗ {d.name}: no such skill directory")
            failed = True
            continue
        errors, warnings = validate_skill(d)
        if strict:
            errors, warnings = errors + warnings, []
        print(f"{'✗' if errors else '✓'} {d.name}")
        for e in errors:
            print(f"    error: {e}")
        for w in warnings:
            print(f"    warning: {w}")
        failed |= bool(errors)

    print(f"\n{len(dirs)} skill(s) checked" + (", FAILED" if failed else ", all valid"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
