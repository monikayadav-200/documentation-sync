import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "sync_docs.py"


class SyncDocsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.metadata = self.root / "project-metadata.json"
        self.summary = self.root / "docs" / "project-summary.md"

    def run_sync(self):
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_generates_summary_and_ignores_other_fields(self):
        self.metadata.write_text(
            json.dumps(
                {
                    "name": "Example",
                    "description": "A project",
                    "version": "1.2",
                    "internal": "do not publish",
                }
            ),
            encoding="utf-8",
        )
        result = self.run_sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.summary.read_text(encoding="utf-8"),
            "# Project Summary\n\n"
            "- **Name:** Example\n"
            "- **Description:** A project\n"
            "- **Version:** 1.2\n",
        )

    def test_missing_and_blank_fields_are_not_found(self):
        self.metadata.write_text('{"name": "  ", "version": ""}', encoding="utf-8")
        result = self.run_sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.summary.read_text(encoding="utf-8").count("Not Found"), 3)

    def test_invalid_input_fails_without_replacing_summary(self):
        for content in ('{', '[]', '{"name": null}', '{"version": 1}'):
            with self.subTest(content=content):
                self.metadata.write_text(content, encoding="utf-8")
                self.summary.parent.mkdir(parents=True, exist_ok=True)
                self.summary.write_text("existing summary", encoding="utf-8")
                result = self.run_sync()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Documentation sync failed:", result.stderr)
                self.assertEqual(self.summary.read_text(encoding="utf-8"), "existing summary")

    def test_missing_metadata_fails_without_replacing_summary(self):
        self.summary.parent.mkdir(parents=True)
        self.summary.write_text("existing summary", encoding="utf-8")
        result = self.run_sync()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Documentation sync failed:", result.stderr)
        self.assertEqual(self.summary.read_text(encoding="utf-8"), "existing summary")

    def test_unchanged_input_does_not_rewrite_summary(self):
        self.metadata.write_text('{"name": "Example"}', encoding="utf-8")
        first = self.run_sync()
        self.assertEqual(first.returncode, 0, first.stderr)
        before = self.summary.stat().st_mtime_ns
        contents = self.summary.read_bytes()
        second = self.run_sync()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.summary.read_bytes(), contents)
        self.assertEqual(self.summary.stat().st_mtime_ns, before)

    def test_repository_summary_matches_metadata(self):
        repository = SCRIPT.parent
        self.metadata.write_bytes((repository / "project-metadata.json").read_bytes())
        result = self.run_sync()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.summary.read_bytes(),
            (repository / "docs" / "project-summary.md").read_bytes(),
        )


if __name__ == "__main__":
    unittest.main()
