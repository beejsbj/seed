#!/usr/bin/env python3
"""Structural checks for the Seed repository. Exit 1 and list problems if any fail.

    python3 checks/check_repo.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "home"
SKILLS = HOME / "Agents" / "skills"
PLACEHOLDERS = {"{Name}", "{Language}", "{Workspace}"}
RULES_MAX_LINES = 120
SKILL_DESCRIPTION_MAX = 1024


def frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 3)
    fields = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    return fields


def check_skills(problems: list[str]) -> list[str]:
    names = []
    for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        skill = folder / "SKILL.md"
        if not skill.is_file():
            problems.append(f"{folder.relative_to(ROOT)}: no SKILL.md")
            continue
        fields = frontmatter(skill.read_text(encoding="utf-8"))
        if fields.get("name") != folder.name:
            problems.append(f"{skill.relative_to(ROOT)}: name must be '{folder.name}'")
        description = fields.get("description", "")
        if not description:
            problems.append(f"{skill.relative_to(ROOT)}: description is missing")
        elif len(description) > SKILL_DESCRIPTION_MAX:
            problems.append(f"{skill.relative_to(ROOT)}: description is over {SKILL_DESCRIPTION_MAX} characters")
        names.append(folder.name)
    return names


def check_placeholders(problems: list[str]) -> None:
    for path in HOME.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".html", ".json"}:
            for found in set(re.findall(r"\{[A-Z][A-Za-z]+\}", path.read_text(encoding="utf-8"))):
                if found not in PLACEHOLDERS:
                    problems.append(f"{path.relative_to(ROOT)}: unknown placeholder {found}")


def check_links(problems: list[str]) -> None:
    for doc in [ROOT / "README.md", ROOT / "SETUP.md", *HOME.rglob("*.md")]:
        for target in re.findall(r"\]\(([^)#\s]+)\)", doc.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("mailto:"):
                continue
            if not (doc.parent / target).exists():
                problems.append(f"{doc.relative_to(ROOT)}: link to missing {target}")


def check_rules(problems: list[str]) -> None:
    rules = HOME / "Agents" / "AGENTS.md"
    lines = len(rules.read_text(encoding="utf-8").splitlines())
    if lines > RULES_MAX_LINES:
        problems.append(f"{rules.relative_to(ROOT)}: {lines} lines; keep the house rules under {RULES_MAX_LINES}")


def check_t3_json(problems: list[str]) -> None:
    path = HOME / "t3.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        problems.append(f"{path.relative_to(ROOT)}: not valid JSON ({exc})")
        return
    scripts = {s.get("name"): s for s in data.get("scripts", [])}
    board = scripts.get("Board")
    if not board or "board.py" not in board.get("command", "") or not board.get("previewUrl"):
        problems.append(f"{path.relative_to(ROOT)}: needs a Board script that runs board.py with a previewUrl")


def check_setup_mentions(problems: list[str], skills: list[str]) -> None:
    setup = (ROOT / "SETUP.md").read_text(encoding="utf-8")
    for name in skills:
        if f"`{name}`" not in setup:
            problems.append(f"SETUP.md: never names the {name} skill, so setup can't check it")
    for lane in ("needs-you", "doing", "later", "done"):
        if not (HOME / "Board" / lane).is_dir():
            problems.append(f"home/Board/{lane}/ is missing")


def main() -> int:
    problems: list[str] = []
    skills = check_skills(problems)
    check_placeholders(problems)
    check_links(problems)
    check_rules(problems)
    check_t3_json(problems)
    check_setup_mentions(problems, skills)
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print(f"ok: {len(skills)} skills, links, placeholders, rules size, t3.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
