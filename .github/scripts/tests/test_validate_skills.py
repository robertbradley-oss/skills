"""Exercise package discovery and validation with disposable packages."""

import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest

import yaml


SCRIPT = Path(__file__).resolve().parents[1] / "validate_skills.py"
SPEC = importlib.util.spec_from_file_location("validate_skills", SCRIPT)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class PublishedCatalogTests(unittest.TestCase):
    def test_examples_invoke_the_linked_skill(self):
        readme = (validator.ROOT / "README.md").read_text(encoding="utf-8")
        for row in readme.splitlines():
            link = validator.CATALOG_LINK.match(row)
            if link:
                name = link.group(1)
                with self.subTest(skill=name):
                    self.assertIn("$" + name, re.findall(r"\$[\w-]+", row))

    def test_readme_lists_each_copilot_profile_once(self):
        root = validator.ROOT
        profiles = [p.relative_to(root).as_posix() for p in root.glob(".github/agents/*.agent.md")]
        readme = (root / "README.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((\.github/agents/[^)]+\.agent\.md)\)", readme)
        self.assertTrue(profiles)
        self.assertCountEqual(links, profiles)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skill = self.root / "sample"
        self.metadata = self.skill / "agents/openai.yaml"
        self.metadata.parent.mkdir(parents=True)
        self.entry = self.skill / "SKILL.md"
        self.entry.write_text(
            "---\nname: sample\ndescription: Check a sample.\n---\nRead the sample.\n",
            encoding="utf-8",
        )
        self.row = "| [Sample](sample/) | Check the sample. |\n"
        self.readme = self.root / "README.md"
        self.readme.write_text(self.row, encoding="utf-8")
        self.write_metadata()

    def write_metadata(self, prompt="Use $sample to check the sample.", automatic=True):
        data = {
            "interface": {
                "display_name": "Sample",
                "short_description": "Check the supplied sample for errors",
                "default_prompt": prompt,
            },
            "policy": {"allow_implicit_invocation": automatic},
        }
        self.metadata.write_text(yaml.safe_dump(data), encoding="utf-8")

    def test_packages_discovered_without_a_manual_list(self):
        (self.root / ".github/agents").mkdir(parents=True)
        (self.root / "notes").mkdir()
        self.write_metadata(automatic=False)
        self.assertEqual(validator.skill_directories(self.root), [self.skill])
        validator.validate_skill(self.skill)

    def test_missing_stale_and_duplicate_links(self):
        for text, error in [
            ("", "missing=.*sample"),
            (self.row + "| [Old](old/) | Old skill |\n", "stale=.*old"),
            (self.row * 2, "duplicate=.*sample"),
        ]:
            with self.subTest(error=error):
                self.readme.write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error):
                    validator.skill_directories(self.root)

    def test_partial_packages_are_still_checked(self):
        for file in (self.entry, self.metadata):
            with self.subTest(file=file.name):
                content = file.read_bytes()
                file.unlink()
                self.assertEqual(validator.skill_directories(self.root), [self.skill])
                with self.assertRaisesRegex(ValueError, "is missing"):
                    validator.validate_skill(self.skill)
                file.write_bytes(content)

    def test_prompt_must_reference_exact_skill_name(self):
        self.write_metadata(prompt="Use $sample-report to explain these results.")
        with self.assertRaisesRegex(ValueError, "default_prompt"):
            validator.validate_skill(self.skill)

    def test_invocation_policy_must_be_boolean(self):
        self.write_metadata(automatic="false")
        with self.assertRaisesRegex(ValueError, "allow_implicit_invocation"):
            validator.validate_skill(self.skill)

    def test_case_files_are_usable_and_distinct(self):
        path = self.skill / "tests/cases.json"
        path.parent.mkdir()
        case = {"name": "Given input", "request": "Check it", "check": "Report the result"}
        for value, error in [
            ("{", "cases.json"),
            ("[]", "nonempty"),
            (json.dumps([case, case]), "duplicate case"),
            (json.dumps([{**case, "check": ""}]), "missing check"),
        ]:
            with self.subTest(error=error):
                path.write_text(value, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error):
                    validator.validate_skill(self.skill)
        path.write_text(json.dumps([case]), encoding="utf-8")
        validator.validate_skill(self.skill)

    def test_asset_fixtures_require_unique_ids(self):
        path = self.skill / "assets/example-cases.json"
        path.parent.mkdir()
        path.write_text('{"cases": [{"id": "a"}, {"id": "a"}]}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate case"):
            validator.validate_skill(self.skill)
