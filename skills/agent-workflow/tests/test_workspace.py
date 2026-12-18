"""End-to-end checks using local Git repositories, including a redirected clone."""

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[1]
SETUP = SKILL / "scripts/setup.py"
TICKET = SKILL / "scripts/ticket.py"


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.repo = self.base / "City Builder"
        self.root = self.base / "Workspace"
        self.config = self.root / ".agent-workspace/workspace.yml"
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
            "--allow-empty",
            "-qm",
            "base",
        )
        self.link = f"1\n{self.repo}\n\n"

    def call(self, *args, answers="", success=True):
        result = subprocess.run(
            args, input=answers, env=self.env, capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        return result.stdout

    def wizard(self, answers, **kwargs):
        return self.call(sys.executable, SETUP, self.root, answers=answers, **kwargs)

    def ticket(self, *args, **kwargs):
        return self.call(sys.executable, TICKET, "--workspace", self.root, *args, **kwargs)

    def test_link_update_and_cancel(self):
        self.wizard(self.link + "6\n")
        self.assertFalse(self.root.exists())
        self.wizard(self.link + "1\n")
        self.assertTrue((self.root / self.repo.name).is_symlink())
        before = self.config.read_bytes()
        self.wizard("\n5\nTemporary description\n6\n")
        self.assertEqual(before, self.config.read_bytes())
        self.wizard("\n2\n4\n1\nsupport:bench.md\n2\n4\n2\nAsk Lee\n1\n")
        settings = yaml.safe_load((self.config.parent / "knowledge/index.yml").read_text())
        self.assertEqual(settings["materials"]["supplements"], ["workspace:knowledge/materials.md"])
        self.assertIn("Ask Lee", (self.config.parent / "knowledge/materials.md").read_text())
        self.assertEqual(settings["materials"]["references"], ["support:bench.md"])
        self.assertEqual(before, self.config.read_bytes())

    def test_suggestions_are_reviewed_and_cannot_redirect_the_source(self):
        draft = self.base / "draft.yml"
        draft.write_text("permissions:\n  supplements: [Lee manages access]\n")
        args = (sys.executable, SETUP, self.root, "--suggestions", draft)
        preview = self.call(*args, answers=self.link + "6\n")
        self.assertIn("Lee manages access", preview)
        self.assertFalse(self.config.exists())
        self.call(*args, answers=self.link + "1\n")
        before = self.config.read_bytes()
        draft.write_text("source: {path: other}\n")
        self.call(*args, answers="1\n", success=False)
        self.assertEqual(before, self.config.read_bytes())

    def test_clone_uses_local_requests_until_opt_in(self):
        self.env.update(
            GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0=f"url.{self.repo.as_uri()}.insteadOf",
            GIT_CONFIG_VALUE_0="https://github.com/example/city.git",
        )
        self.wizard("2\nexample/city\nRequire a timing trace\n3\n3\n\nBoard missing\nTrace\n1\n")
        data = yaml.safe_load(self.config.read_text())
        self.assertEqual(data["tickets"], {"type": "local"})
        evaluation = yaml.safe_load((self.config.parent / "evaluation/index.yml").read_text())
        self.assertEqual(evaluation["checks"][0]["status"], "unavailable")
        self.assertEqual(evaluation["verification"]["gaps"], [])
        self.assertEqual(evaluation["rubrics"]["supplements"], ["workspace:evaluation/rubrics.md"])
        self.assertIn(
            "Require a timing trace", (self.config.parent / "evaluation/rubrics.md").read_text()
        )
        self.assertTrue((self.root / "city/.git").is_dir())
        self.wizard("\n4\nexample/city\n1\n")
        self.assertEqual(yaml.safe_load(self.config.read_text())["tickets"]["repo"], "example/city")

    def test_failed_clone_preserves_settings(self):
        self.wizard("2\nexample/other\n\n1\n", success=False)
        self.assertFalse(self.config.exists())
        self.assertFalse((self.root / "other").exists())

    def test_collision_preserves_user_files(self):
        self.root.mkdir()
        target = self.root / self.repo.name
        target.write_text("keep me")
        self.wizard(self.link + "1\n", success=False)
        self.assertEqual(target.read_text(), "keep me")
        self.assertFalse(self.config.exists())

    def test_ticket_isolation_and_recovery(self):
        self.wizard(self.link + "1\n")
        (self.repo / "local").write_text("user edit")
        self.ticket("start", "../escape", "--request", "bad", success=False)
        self.ticket("start", "export", "--request", "Add export")
        tree = self.root / "worktrees/export"
        task = tree / ".agent-workspace/export"
        self.assertFalse((tree / "local").exists())
        self.assertEqual(self.call("git", "-C", tree, "status", "--porcelain"), "")
        state = task / "review-state.yaml"
        record = yaml.safe_load(state.read_text())
        self.assertEqual(record["next_actor"], "orchestrator")
        record["next_actor"] = "coordinator"
        state.write_text(yaml.safe_dump(record))
        (task / "history/001-contract-proposal.md").write_text("proposal")
        self.assertIn("Existing ticket", self.ticket("start", "export", "--request", "Other"))
        status = self.ticket("status")
        self.assertIn("001-contract-proposal.md", status)
        self.assertIn("Add export", status)
        self.assertNotIn("Other", status)
        self.assertEqual(yaml.safe_load(state.read_text()), record)
        self.assertEqual((self.repo / "local").read_text(), "user edit")

    def test_handoff_gates(self):
        self.wizard(self.link + "1\n")
        self.ticket("start", "timer", "--request", "Fix timing")
        tree = self.root / "worktrees/timer"
        task = tree / ".agent-workspace/timer"
        history = task / "history"
        cmd = (sys.executable, SKILL / "scripts/handoff.py", task, "--gate")

        def publish(name, fields):
            raw = yaml.safe_dump({"date": "2026-12-17", **fields})
            if name.endswith(".md"):
                raw = f"---\n{raw}---\nBench timing per board guide.\n"
            (history / name).write_text(raw)
            return raw

        proposal = publish(
            "001-contract-proposal.md",
            {
                "author": "implementer",
                "requirement": "Fix timing",
                "criteria": "Board guide",
                "checks": [
                    {"id": "A", "expected": "1ms", "procedure": "Measure", "evidence": "Trace"}
                ],
                "next": "reviewer",
            },
        )
        working = task / "contract.md"
        working.write_text(proposal)
        publish(
            "002-contract-review.md",
            {
                "author": "reviewer",
                "proposal": "history/001-contract-proposal.md",
                "sha256": hashlib.sha256(proposal.encode()).hexdigest(),
                "decision": "ACCEPT",
                "next": "implementer",
            },
        )
        self.call(*cmd, "code")
        working.write_text("Changed")
        self.call(*cmd, "code", success=False)
        working.write_text(proposal)
        result = {"id": "A", "observed": "1ms", "result": "PASS", "evidence": "trace.csv"}
        handoff = {
            "author": "implementer",
            "review": "history/002-contract-review.md",
            "base": self.call("git", "-C", tree, "rev-parse", "HEAD").strip(),
            "checkout": str(tree),
            "candidate": "build7",
            "reproduce": "Run on bench",
            "results": [result],
            "addressed": [],
            "next": "reviewer",
        }
        publish("003-implementation-handoff.yaml", handoff)
        review = {
            "author": "reviewer",
            "handoff": "history/003-implementation-handoff.yaml",
            "candidate": "build7",
            "code_quality": "PASS",
            "acceptance": "BLOCKED",
            "results": [
                {
                    **result,
                    "observed": "No bench",
                    "result": "BLOCKED",
                    "evidence": "Lee has bench until Friday",
                }
            ],
            "open_blockers": ["B"],
            "next": "orchestrator",
        }
        publish("004-implementation-review.md", review)
        self.call(*cmd, "record")
        self.call(*cmd, "deliver", success=False)
        review.update(acceptance="PASS", open_blockers=[], results=[result])
        publish("005-implementation-review.md", review)
        self.call(*cmd, "deliver")
        publish("006-implementation-handoff.yaml", {**handoff, "candidate": "build8"})
        self.call(*cmd, "record")
        self.call(*cmd, "deliver", success=False)
        review.update(handoff="history/006-implementation-handoff.yaml")
        publish("007-implementation-review.md", review)
        self.call(*cmd, "deliver", success=False)
        review.update(candidate="build8", results=[{**result, "id": "wrong"}])
        publish("008-implementation-review.md", review)
        self.call(*cmd, "deliver", success=False)

    def test_discovery_preview_and_guides(self):
        (self.repo / "CONTRIBUTING.md").write_text("Keep functions small.")
        args = (sys.executable, SETUP, self.root, "--link", self.repo)
        preview = self.call(*args, "--preview")
        self.assertIn("repo:CONTRIBUTING.md", preview)
        self.assertFalse(self.root.exists())
        token = preview.split()[-1]
        (self.repo / "README.md").write_text("New documentation")
        self.call(*args, "--apply", token, success=False)
        self.assertFalse(self.root.exists())
        token = self.call(*args, "--preview").split()[-1]
        self.call(*args, "--apply", token)
        self.assertEqual(len(list(self.config.parent.rglob("*.yml"))), 5)
        for path in (
            "",
            "support",
            "worktrees",
            ".agent-workspace",
            ".agent-workspace/knowledge",
            ".agent-workspace/operations",
            ".agent-workspace/evaluation",
        ):
            self.assertIn("agent-workflow", (self.root / path / "README.md").read_text())
        self.assertEqual((self.repo / "README.md").read_text(), "New documentation")
        guide = self.root / "support/README.md"
        guide.write_text("User-owned documentation.")
        self.assertIn("agent-workflow", (self.root / "AGENTS.md").read_text())
        self.assertIn("@AGENTS.md", (self.root / "CLAUDE.md").read_text())
        (self.root / "AGENTS.md").write_text("Custom instructions")
        self.wizard("\n1\n")
        self.assertEqual((self.root / "AGENTS.md").read_text(), "Custom instructions")
        self.assertEqual(guide.read_text(), "User-owned documentation.")

    def test_new_project_and_missing_index(self):
        self.wizard("3\nMars\nExample project\n\n1\n")
        self.assertTrue((self.root / "Mars/.git").is_dir())
        (self.config.parent / "permissions.yml").unlink()
        self.ticket("status", success=False)
        self.wizard("1\n", success=False)

    def test_legacy_upgrade(self):
        self.config.parent.mkdir(parents=True)
        (self.root / self.repo.name).symlink_to(self.repo)
        old = {
            "version": 1,
            "source": {"mode": "link", "path": self.repo.name, "target": str(self.repo)},
            "tickets": {"type": "local"},
            "notes": ["Use bench B"],
            "references": [{"name": "Bench", "location": "support/bench.md"}],
            "checks": [
                {
                    "status": "required",
                    "when": "always",
                    "procedure": "make test",
                    "evidence": "test log",
                }
            ],
        }
        self.config.write_text(yaml.safe_dump(old))
        self.assertIn("Use bench B", self.ticket("status"))
        self.assertEqual(yaml.safe_load(self.config.read_text()), old)
        self.wizard("\n1\n")
        status = self.ticket("status")
        self.assertIn("Use bench B", (self.config.parent / "knowledge/overview.md").read_text())
        for expected in ["workspace:knowledge/overview.md", "support/bench.md", "make test"]:
            self.assertIn(expected, status)

    def test_topic_updates_and_stale_preview(self):
        self.wizard(self.link + "1\n")
        draft = self.base / "add.yml"
        args = (sys.executable, SETUP, self.root, "--suggestions", draft)
        topic = self.config.parent / "evaluation/ui-acceptance.md"
        index = topic.parent / "index.yml"
        draft.write_text("rubrics:\n  supplements: [{topic: ui-acceptance, text: Both themes}]\n")
        token = self.call(*args, "--preview").split()[-1]
        self.assertFalse(topic.exists())
        self.call(*args, "--apply", token)
        before = index.read_bytes()
        self.assertNotIn(b"Both themes", before)
        draft.write_text("rubrics:\n  supplements: [{topic: ui-acceptance, text: Check focus}]\n")
        token = self.call(*args, "--preview").split()[-1]
        topic.write_text(topic.read_text() + "\nUser edit\n")
        self.call(*args, "--apply", token, success=False)
        for _ in range(2):
            token = self.call(*args, "--preview").split()[-1]
            self.call(*args, "--apply", token)
        self.assertEqual(index.read_bytes(), before)
        for line in ("Both themes", "User edit", "Check focus"):
            self.assertEqual(topic.read_text().count(line), 1)
        topic.unlink()
        self.assertIn("Unresolved reference: rubrics", self.ticket("status"))
        self.call(*args, "--preview", success=False)

    def test_v2_migration_and_strict_links(self):
        self.wizard(self.link + "1\n")
        for path in self.config.parent.rglob("*.yml"):
            doc = yaml.safe_load(path.read_text())
            doc["version"] = 2
            if path.name == "permissions.yml":
                doc["permissions"]["supplements"] = ["Ask before flashing"]
            path.write_text(yaml.safe_dump(doc))
        topic = self.config.parent / "permissions.md"
        self.assertIn("Ask before flashing", self.ticket("status"))
        self.wizard("\n6\n")
        self.assertFalse(topic.exists())
        self.wizard("\n1\n")
        self.assertIn("Ask before flashing", topic.read_text())
        path = self.config.parent / "permissions.yml"
        self.assertIn("workspace:permissions.md", path.read_text())
        for invalid in ["inline note", "workspace:../escape.md", "repo:rules.md"]:
            doc = yaml.safe_load(path.read_text())
            doc["permissions"]["supplements"] = [invalid]
            path.write_text(yaml.safe_dump(doc))
            self.ticket("status", success=False)


if __name__ == "__main__":
    unittest.main()
