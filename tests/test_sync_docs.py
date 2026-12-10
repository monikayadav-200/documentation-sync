import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "sync_docs.py"
COMMIT_SCRIPT = SCRIPT.parent / ".github" / "scripts" / "commit-summary.sh"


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


class WorkflowCommitTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.root = Path(self.temp_dir.name)
        self.remote = self.root / "remote.git"
        self.repo = self.root / "repo"
        self.git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        self.git(self.root, "clone", str(self.remote), str(self.repo))
        self.git(self.repo, "config", "user.name", "Test")
        self.git(self.repo, "config", "user.email", "test@example.com")
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "project-summary.md").write_text("initial\n")
        (self.repo / "other.txt").write_text("initial\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "Initial")
        self.git(self.repo, "push", "-u", "origin", "main")

    def git(self, cwd, *args):
        return subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
        ).stdout.strip()

    def run_commit(self):
        return subprocess.run(
            ["bash", str(COMMIT_SCRIPT)],
            cwd=self.repo,
            env={**os.environ, "GITHUB_REF": "refs/heads/main"},
            capture_output=True,
            text=True,
            check=False,
        )

    def test_commits_only_changed_summary_and_skips_unchanged(self):
        initial = self.git(self.repo, "rev-parse", "HEAD")
        (self.repo / "other.txt").write_text("uncommitted\n")
        self.git(self.repo, "add", "other.txt")
        result = self.run_commit()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git(self.repo, "rev-parse", "HEAD"), initial)

        (self.repo / "docs" / "project-summary.md").write_text("updated\n")
        result = self.run_commit()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.git(self.repo, "show", "--format=", "--name-only", "HEAD"),
            "docs/project-summary.md",
        )
        self.assertEqual(
            self.git(self.repo, "rev-parse", "HEAD"),
            self.git(self.repo, "rev-parse", "origin/main"),
        )

    def test_failed_push_returns_error(self):
        other = self.root / "other"
        self.git(self.root, "clone", str(self.remote), str(other))
        self.git(other, "config", "user.name", "Test")
        self.git(other, "config", "user.email", "test@example.com")
        (other / "other.txt").write_text("remote change\n")
        self.git(other, "add", "other.txt")
        self.git(other, "commit", "-m", "Concurrent change")
        self.git(other, "push", "origin", "main")
        (self.repo / "docs" / "project-summary.md").write_text("updated\n")
        result = self.run_commit()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("rejected", result.stderr)


if __name__ == "__main__":
    unittest.main()
