"""Exercise workspace setup and its handoff to Run using disposable Git repositories."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SKILLS = Path(__file__).resolve().parents[2]
SCRIPT = SKILLS / "setup/scripts/workspace.py"


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "Project Workspace"
        self.settings = self.root / ".agent-workspace"
        self.config = self.settings / "workspace.yml"
        self.repo = self.base / "Project Repo"
        self.env = dict(
            os.environ,
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_ALLOW_PROTOCOL="file",
        )
        self.call("git", "init", "-q", self.repo)
        self.call(
            "git",
            "-C",
            self.repo,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.org",
            "commit",
            "-qm",
            "base",
            "--allow-empty",
        )

    def call(self, *cmd, error=None):
        result = subprocess.run(cmd, env=self.env, capture_output=True, text=True, check=False)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def cli(self, command, *args, **kwargs):
        return self.call(sys.executable, SCRIPT, command, self.root, *args, **kwargs)

    def init(self):
        self.cli("init", "--link", self.repo, "--apply")

    def test_preview_multiple_repos_and_run(self):
        args = ("--link", self.repo, "--new", "Backend", "--description", "Editor")
        self.assertIn("Preview only", self.cli("init", *args))
        self.assertFalse(self.root.exists())
        self.cli("init", *args, "--apply")
        self.cli("validate")
        self.assertTrue((self.root / self.repo.name).samefile(self.repo))
        self.assertTrue((self.root / "Backend/.git").is_dir())
        doc = yaml.safe_load(self.config.read_text())
        self.assertEqual(doc["description"], "Editor")
        self.assertEqual(len(doc["repositories"]), 2)
        self.assertTrue((self.root / "worktrees").is_dir())
        self.assertIn("agent-workflow-run", (self.root / "AGENTS.md").read_text())
        for name in ("land", "cleanup"):
            self.assertIn(f"agent-workflow-{name}", (self.root / "AGENTS.md").read_text())
            self.assertIn(f"/agent-workflow:{name}", (self.root / "CLAUDE.md").read_text())
        self.assertIn("@AGENTS.md", (self.root / "CLAUDE.md").read_text())
        for guide in self.root.rglob("README.md"):
            for link in re.findall(r"\]\(([^)]+)\)", guide.read_text()):
                self.assertTrue((guide.parent / link).exists(), link)
        task = self.settings / "job-records/task-export"
        task.mkdir()
        self.assertIn(
            "After: 0", self.call(sys.executable, SKILLS / "run/scripts/handoff.py", task, "status")
        )

    def test_recursive_discovery_refresh_and_removal(self):
        self.init()
        folder = self.root / "knowledge"
        nested = folder / "tools/boards"
        nested.mkdir(parents=True)
        topic = nested / "timing.MD"
        topic.write_text(
            "---\nmeta: internal\n---\n# Timer\n\nUse for\nboard tests.\n\n"
            "## Capture\n\n```sh\n# Not a heading\n```\n\n[Manual](../manual.pdf)"
        )
        (folder / "links.md").write_text("Use the [repo](../Project%20Repo/README.md).")
        (self.root / "evaluation/design.md").write_text("# Visual review\n\nCompare themes.")
        (self.repo / "README.md").write_text("External material")
        (folder / "linked.md").symlink_to(self.repo / "README.md")
        (folder / "cycle").symlink_to(folder)
        (folder / ".hidden").mkdir()
        (folder / ".hidden/note.md").write_text("hidden")
        (nested / "readme.md").write_text("guide")
        (self.root / "support/script.md").write_text("manual")
        index = self.settings / "indexes/knowledge.yml"
        self.cli("validate", error="stale index")
        self.assertEqual(yaml.safe_load(index.read_text()), [])
        self.cli("refresh")
        items = yaml.safe_load(index.read_text())
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "links")
        self.assertEqual(
            items[1],
            {
                "title": "Timer",
                "path": "knowledge/tools/boards/timing.MD",
                "summary": "Use for board tests.",
                "headings": ["Capture"],
            },
        )
        evaluation = yaml.safe_load((self.settings / "indexes/evaluation.yml").read_text())
        self.assertEqual([item["title"] for item in evaluation], ["Visual review"])
        before = index.stat().st_mtime_ns
        self.cli("refresh")
        self.assertEqual(before, index.stat().st_mtime_ns)
        topic.unlink()
        self.cli("refresh")
        self.cli("validate")
        self.assertEqual(len(yaml.safe_load(index.read_text())), 1)

    def test_repair_preserves_user_files(self):
        self.root.mkdir()
        instructions = self.root / "AGENTS.md"
        instructions.write_text("User instructions")
        self.init()
        custom = self.root / "knowledge/README.md"
        custom.write_text("Custom guide")
        support = self.root / "support/README.md"
        support.unlink()
        self.cli("validate", error="support/README.md")
        self.assertFalse(support.exists())
        self.cli("repair")
        self.assertIn("agent-workflow", support.read_text())
        self.assertEqual(custom.read_text(), "Custom guide")
        self.assertEqual(instructions.read_text(), "User instructions")
        self.cli("validate")
        (self.root / "permissions.md").unlink()
        self.cli("repair", error="permissions.md")
        self.assertFalse((self.root / "permissions.md").exists())

    def test_collision_and_unsafe_paths(self):
        self.call(
            sys.executable,
            SCRIPT,
            "init",
            self.repo,
            "--new",
            "nested",
            "--apply",
            error="outer workspace",
        )
        self.assertFalse((self.repo / ".agent-workspace").exists())
        self.cli("init", "--new", "../escape", "--apply", error="Invalid or reserved")
        self.cli("init", "--new", "knowledge", "--apply", error="Invalid or reserved")
        self.assertFalse(self.root.exists())
        self.root.mkdir()
        (self.root / self.repo.name).write_text("Keep")
        self.cli("init", "--link", self.repo, "--apply", error="already in use")
        self.assertFalse(self.config.exists())
        (self.root / "support").symlink_to(self.repo)
        self.cli("init", "--new", "Server", "--apply", error="Unsafe workspace path")
        self.assertFalse((self.repo / "README.md").exists())

    def test_clone_and_failed_extension(self):
        self.env.update(
            GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0=f"url.{self.repo.as_uri()}.insteadOf",
            GIT_CONFIG_VALUE_0="https://github.com/example/editor.git",
        )
        self.cli("init", "--clone", "example/editor", "--apply")
        self.assertTrue((self.root / "editor/.git").is_dir())
        before = self.config.read_bytes()
        self.cli(
            "init",
            "--link",
            self.repo,
            "--clone",
            "example/missing",
            "--apply",
            error="Workspace error",
        )
        self.assertEqual(self.config.read_bytes(), before)
        self.assertFalse((self.root / self.repo.name).exists())
        self.cli("init", "--link", self.repo, "--apply")
        self.cli("validate")
        self.assertEqual(len(yaml.safe_load(self.config.read_text())["repositories"]), 2)

    def test_link_and_index_integrity(self):
        self.init()
        link = self.root / self.repo.name
        link.unlink()
        self.cli("validate", error="Repository link changed")
        link.symlink_to(self.repo)
        index = self.settings / "indexes/knowledge.yml"
        index.unlink()
        index.symlink_to(self.config)
        self.cli("refresh", error="Unsafe workspace path")
        self.assertIn("repositories", self.config.read_text())

    def test_existing_inner_checkout(self):
        self.root.mkdir()
        dest = self.root / self.repo.name
        self.repo.rename(dest)
        self.cli("init", "--link", dest, "--apply")
        self.assertFalse(dest.is_symlink())
        self.cli("validate")

    def test_invalid_settings_are_preserved(self):
        self.init()
        self.config.write_text("version: 999\n")
        self.cli("init", "--new", "Another", "--apply", error="unsupported")
        self.assertEqual(self.config.read_text(), "version: 999\n")
