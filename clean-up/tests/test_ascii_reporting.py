from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "clean-up"


class AsciiReportingTests(unittest.TestCase):
    def test_real_redirected_markdown_and_json_keep_unicode_names(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            name = "notes-\u2606.tmp"
            (Path(temporary) / name).write_bytes(b"draft")
            for encoding in ("cp1252", "utf-8"):
                for fmt in ("json", "markdown"):
                    with self.subTest(encoding=encoding, fmt=fmt):
                        result = subprocess.run(
                            [sys.executable, "-B", str(PACKAGE / "scripts/triage_repository.py"),
                             "--workspace", temporary, "--format", fmt],
                            env={**os.environ, "PYTHONIOENCODING": encoding},
                            capture_output=True, check=True,
                        )
                        text = result.stdout.decode(encoding)
                        if fmt == "json":
                            self.assertEqual(json.loads(text)["unresolved"][0]["target"], name)
                        else:
                            display = name if encoding == "utf-8" else r"notes-\u2606.tmp"
                            self.assertIn(display, text)
            self.assertEqual((Path(temporary) / name).read_bytes(), b"draft")

    def test_runtime_and_skill_reporting_sources_are_ascii_safe(self) -> None:
        paths = [PACKAGE / "SKILL.md", PACKAGE / "OPERATIONS.md", PACKAGE / "TASK_FINISHING.md", PACKAGE / "agents" / "openai.yaml"]
        paths.extend(sorted((PACKAGE / "scripts").glob("*.py")))

        for path in paths:
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                data = path.read_bytes()
                try:
                    data.decode("ascii")
                except UnicodeDecodeError as exc:
                    self.fail(f"Non-ASCII reporting source {path}: byte {exc.start}")

    def test_skill_requires_plain_ascii_reports(self) -> None:
        text = (PACKAGE / "OPERATIONS.md").read_text(encoding="ascii")
        self.assertIn("Use plain ASCII punctuation and symbols in every report", text)


if __name__ == "__main__":
    unittest.main()
