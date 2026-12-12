"""Fast package checks. Replay observed effects with GAMEPLAN_TRIALS set to a JSON file."""
import json
import os
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "tests/cases.json").read_text(encoding="utf-8"))
TEMPLATE = (ROOT / "assets/GAMEPLAN.template.md").read_text(encoding="utf-8")


def split_scope(text):
    lines = text.splitlines(keepends=True)
    starts = [i + 1 for i, line in enumerate(lines) if line.strip() == "## Scope"]
    if len(starts) != 1:
        raise ValueError("Expected exactly one Scope section")
    start = starts[0]
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return (lines[:start], lines[end:]), "".join(lines[start:end])


def check_changes(case, record):
    if sorted(record["changes"]) != sorted(case["changes"]):
        raise ValueError("Unexpected file changes")
    if case["name"] == "implement" and not record["verified"]:
        raise ValueError("The feature needs passing tests")
    if case["name"] == "update":
        original, old_scope = split_scope(record["before"])
        updated, scope = split_scope(record["after"])
        if original != updated:
            raise ValueError("Changed material outside Scope")
        if "Windows" not in scope or "Windows is excluded" in scope or scope == old_scope:
            raise ValueError("The scope did not change to include Windows")
    if case["name"] == "lock":
        text = record["after"]
        for line in TEMPLATE.splitlines():
            if line.startswith("## ") and not text.partition(line)[2].partition("\n## ")[0].strip():
                raise ValueError("Missing plan content")
            if line and not line.startswith("#") and line in text:
                raise ValueError("Unfilled template guidance")


class GamePlanTests(unittest.TestCase):
    def test_template_is_available_for_lock_and_preserves_core_contract(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("assets/GAMEPLAN.template.md", skill.split("---", 2)[2])
        self.assertEqual([line[3:] for line in TEMPLATE.splitlines() if line.startswith("## ")],
                         ["Outcome", "Scope", "Guardrails"])
        prompt = yaml.safe_load((ROOT / "agents/openai.yaml").read_text(encoding="utf-8"))
        self.assertIn("$gameplan", prompt["interface"]["default_prompt"])

    def test_distinct_boundaries(self):
        cases = {c["name"]: c for c in CASES}
        self.assertEqual(len(cases), len(CASES))
        for name in ("review", "recall", "challenge"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_changes(cases[name], {"changes": ["GAMEPLAN.md"]})
        with self.assertRaises(ValueError):
            check_changes(cases["implement"], {"changes": ["export.py"], "verified": False})
        with self.assertRaises(ValueError):
            check_changes(cases["lock"], {"changes": ["GAMEPLAN.md"], "after": TEMPLATE})
        original = "## Scope\nMac\n## Notes\nKeep this history"
        result = {"changes": ["GAMEPLAN.md"], "before": original,
                  "after": original.replace("Mac", "Mac and Windows")}
        check_changes(cases["update"], result)
        with self.assertRaises(ValueError):
            check_changes(cases["update"], {**result, "after": result["after"].replace("history", "")})

    if os.environ.get("GAMEPLAN_TRIALS"):
        def test_observed_file_changes(self):
            records = json.loads(Path(os.environ["GAMEPLAN_TRIALS"]).read_text(encoding="utf-8"))
            for case in CASES:
                with self.subTest(name=case["name"]):
                    check_changes(case, records[case["name"]])


if __name__ == "__main__":
    unittest.main()
