#!/usr/bin/env python3
"""Validate every active skill package in this repository."""

from __future__ import annotations

from collections import Counter
import json
import re
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
CATALOG_LINK = re.compile(r"^\|\s*\[[^\]]+\]\(([a-z0-9-]+)/\)\s*\|", re.MULTILINE)
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_PATTERN = re.compile(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)


def fail(message: str) -> None:
    raise ValueError(message)


def skill_directories(root: Path) -> list[Path]:
    """Include incomplete packages so a missing entrypoint cannot escape validation."""
    packages = sorted(
        p for p in root.iterdir()
        if not p.name.startswith(".")
        and ((p / "SKILL.md").is_file() or (p / "agents/openai.yaml").is_file())
    )
    if not packages:
        fail("No top-level skill packages found")

    readme = (root / "README.md").read_text(encoding="utf-8")
    linked = Counter(CATALOG_LINK.findall(readme))
    actual = {p.name for p in packages}
    missing = sorted(actual - linked.keys())
    stale = sorted(linked.keys() - actual)
    duplicates = sorted(name for name, count in linked.items() if count > 1)
    if missing or stale or duplicates:
        fail(f"README.md package links: missing={missing}, stale={stale}, duplicate={duplicates}")
    return packages


def validate_cases(path: Path) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        fail(f"{path}: {error}")

    if path.parent.name == "assets":
        data = data.get("cases") if isinstance(data, dict) else None
        fields = ("id",)
    elif isinstance(data, dict):
        # Simplify groups its execution cases separately from routing examples.
        data = data.get("execution")
        fields = ("name", "report")
    else:
        fields = ("name", "request", "check")
    if not isinstance(data, list) or not data:
        fail(f"{path}: expected a nonempty list of cases")
    seen = set()
    for i, case in enumerate(data, 1):
        if not isinstance(case, dict):
            fail(f"{path}: case {i} must be an object")
        for field in fields:
            if not isinstance(case.get(field), str) or not case[field].strip():
                fail(f"{path}: missing {field} in case {i}")
        key = case[fields[0]].strip()
        if key in seen:
            fail(f"{path}: duplicate case {key}")
        seen.add(key)


def validate_skill(skill_dir: Path) -> None:
    directory_name = skill_dir.name
    skill_file = skill_dir / "SKILL.md"
    agent_file = skill_dir / "agents" / "openai.yaml"

    if not skill_file.is_file():
        fail(f"{directory_name}: SKILL.md is missing")
    if not agent_file.is_file():
        fail(f"{directory_name}: agents/openai.yaml is missing")

    content = skill_file.read_text(encoding="utf-8")
    match = FRONTMATTER_PATTERN.match(content)
    if match is None:
        fail(f"{directory_name}: invalid YAML frontmatter boundary")

    frontmatter = yaml.safe_load(match.group(1))
    if not isinstance(frontmatter, dict):
        fail(f"{directory_name}: frontmatter must be a mapping")
    if set(frontmatter) != {"name", "description"}:
        fail(f"{directory_name}: frontmatter must contain only name and description")

    name = frontmatter["name"]
    description = frontmatter["description"]
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
        fail(f"{directory_name}: name must use lowercase hyphen-case")
    if name != directory_name:
        fail(f"{directory_name}: folder and frontmatter names differ")
    if len(name) > 64:
        fail(f"{directory_name}: name exceeds 64 characters")
    if not isinstance(description, str) or not description.strip():
        fail(f"{directory_name}: description must be a non-empty string")
    if len(description) > 1024 or "<" in description or ">" in description:
        fail(f"{directory_name}: description violates length or character rules")
    if len(content.splitlines()) > 500:
        fail(f"{directory_name}: SKILL.md exceeds the 500-line context guideline")

    agent_metadata = yaml.safe_load(agent_file.read_text(encoding="utf-8"))
    if not isinstance(agent_metadata, dict) or not isinstance(agent_metadata.get("interface"), dict):
        fail(f"{directory_name}: agents/openai.yaml lacks interface metadata")
    interface = agent_metadata["interface"]
    for field in ("display_name", "short_description", "default_prompt"):
        if not isinstance(interface.get(field), str) or not interface[field].strip():
            fail(f"{directory_name}: interface.{field} must be a non-empty string")
    mentions = re.findall(r"\$[\w-]+", interface["default_prompt"])
    invocation = "$" + directory_name
    if invocation not in mentions:
        fail(f"{directory_name}: default_prompt must mention {invocation}")

    policy = agent_metadata.get("policy", {})
    if not isinstance(policy, dict) or not isinstance(policy.get("allow_implicit_invocation", True), bool):
        fail(f"{directory_name}: policy.allow_implicit_invocation must be a boolean")

    for path in [*skill_dir.glob("tests/cases.json"), *skill_dir.glob("assets/*-cases.json")]:
        validate_cases(path)


def main() -> int:
    try:
        for skill in skill_directories(ROOT):
            validate_skill(skill)
            print(f"validated {skill.name}")
    except (OSError, UnicodeError, ValueError, yaml.YAMLError) as error:
        print(f"validation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
