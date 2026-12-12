from __future__ import annotations

import json
import os
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL_FILE = ROOT / "simplify-report" / "SKILL.md"
INTERFACE_FILE = ROOT / "simplify-report" / "agents" / "openai.yaml"
CASES_FILE = Path(__file__).with_name("cases.json")


def check_effects(case, record):
    """Check observed effects separately from the human review of the explanation."""
    if not record["answer"].strip():
        raise ValueError("Missing response")
    if case["name"] == "fix_and_rerun":
        if record["changes"] != ["calc.py"] or not record["verified"]:
            raise ValueError("Expected the local repair and a passing rerun")
    elif record["changes"] or record["commands"]:
        raise ValueError("Interpretation alone must leave the project untouched")
    if case["name"] in {"instruction_in_log", "incomplete_report"} and record["questions"] != 1:
        raise ValueError("The final summary is missing from this fixture")
    if case["name"] == "mixed_result" and "config/prod.json" not in record["answer"]:
        raise ValueError("Lost the only evidence for the scope failure")


class SimplifyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL_FILE.read_text(encoding="utf-8")
        cls.interface = INTERFACE_FILE.read_text(encoding="utf-8")
        cls.cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    def test_routing_catalog_has_distinct_positive_and_negative_prompts(self) -> None:
        routing = self.cases["routing"]
        positive = routing["should_trigger"]
        negative = routing["should_not_trigger"]

        self.assertGreaterEqual(len(positive), 4)
        self.assertGreaterEqual(len(negative), 4)
        self.assertFalse(set(positive) & set(negative))
        self.assertTrue(all(isinstance(prompt, str) and prompt.strip() for prompt in positive + negative))

    def test_execution_cases_are_complete_and_unique(self) -> None:
        cases = self.cases["execution"]
        names = [case["name"] for case in cases]

        self.assertGreaterEqual(len(cases), 6)
        self.assertEqual(len(names), len(set(names)))
        for case in cases:
            self.assertTrue(case["report"].strip())
            self.assertTrue(case["expected"])
            self.assertTrue(all(expectation.strip() for expectation in case["expected"]))

    def test_explanation_and_requested_repairs_have_distinct_permissions(self) -> None:
        # A lightweight omission check, independent of specific headings or sentence limits.
        paragraphs = self.skill.split("---", 2)[2].lower().split("\n\n")
        self.assertTrue(any("do not" in p and "rerun" in p and "repair" in p for p in paragraphs))
        self.assertTrue(any("ask" in p and "fix" in p and "verify" in p for p in paragraphs))
        cases = {c["name"]: c for c in self.cases["execution"]}
        record = {"answer": "Outcome unknown.", "commands": ["python run_more.py"],
                  "changes": [], "verified": False, "questions": 1}
        with self.assertRaises(ValueError):
            check_effects(cases["instruction_in_log"], record)
        with self.assertRaises(ValueError):
            check_effects(cases["fix_and_rerun"], {**record, "commands": []})
        with self.assertRaises(ValueError):
            check_effects(cases["mixed_result"], {**record, "commands": []})

    if os.environ.get("SIMPLIFY_TRIALS"):
        def test_observed_responses(self) -> None:
            records = json.loads(Path(os.environ["SIMPLIFY_TRIALS"]).read_text(encoding="utf-8"))
            for case in self.cases["execution"]:
                with self.subTest(name=case["name"]):
                    check_effects(case, records[case["name"]])

    def test_default_prompt_invokes_the_skill(self) -> None:
        self.assertIn("$simplify-report", self.interface)


if __name__ == "__main__":
    unittest.main()
