"""Offline checks for Coordinator records and cleanup preflight."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

PLUGIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PLUGIN / "skills/cleanup/scripts"))
from check import check, query


class LifecycleTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.task = self.root / ".agent-workspace/job-records/export"
        self.task.mkdir(parents=True)

    def cli(self, kind, *args, error=None):
        result = subprocess.run(
            [sys.executable, PLUGIN / "shared/records.py", self.task, kind, *args],
            text=True, capture_output=True,
        )
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return yaml.safe_load((self.task / f"{kind}.yml").read_text())

    def save(self, data, **kwargs):
        draft = self.root / "draft.yml"
        draft.write_text(yaml.safe_dump(data))
        return self.cli("landing" if "prs" in data else "resources", "save", draft, **kwargs)

    def test_manual_and_auto(self):
        data = self.cli("landing", "init")
        data["request"] = "Land export"
        data["prs"]["a"] = dict(repo="org/repo", branch="export", target="main", head="one",
                                candidate="abc", url="pr/1", checks="pending", review="pass",
                                feedback=[], approval=None, merged=None)
        data = self.save(data)
        self.cli("landing", "ready", "a", "one", error="Outstanding")
        data["prs"]["a"]["checks"] = "pass"
        data = self.save(data)
        self.cli("landing", "ready", "a", "one", error="Manual approval")
        data["prs"]["a"]["approval"] = "one"
        data = self.save(data)
        self.cli("landing", "ready", "a", "one")
        self.cli("landing", "ready", "a", "two", error="Remote head changed")
        data["prs"]["a"]["head"] = "two"
        data = self.save(data)
        self.assertIsNone(data["prs"]["a"]["approval"])
        self.cli("landing", "ready", "a", "two", error="Outstanding")
        data.update(mode="auto", request="Land with auto-merge")
        data["prs"]["a"].update(checks="pass", review="pass")
        data["prs"]["b"] = dict(data["prs"]["a"], url="pr/2", repo="org/second")
        data = self.save(data)
        self.cli("landing", "ready", "a", "two")
        for key in ("a", "b"):
            self.cli("landing", "merged", error="Merge incomplete")
            data["prs"][key]["merged"] = dict(head="two", commit="sha", time="now")
            data = self.save(data)
        self.cli("landing", "merged")

    def test_retries_survive_resume(self):
        stale = self.cli("landing", "init")
        self.cli("landing", "retry", "lint")
        self.save(stale, error="Stale")
        self.cli("landing", "init")
        self.cli("landing", "retry", "lint")
        self.cli("landing", "retry", "lint", error="Retry limit")
        self.cli("landing", "retry", "test")

    def entry(self, kind, path, **kwargs):
        stat = path.stat()
        return dict(kind=kind, location=str(path), identity=f"{stat.st_dev}:{stat.st_ino}",
                    owner="export", proof="created", created="now", consumers=[],
                    status="active", attempt=None, reason=None, **kwargs)

    def test_disposable_worktree(self):
        repo = self.root / "repo"
        path = self.root / "linked"
        query("git", "init", "-q", repo)
        git = ("git", "-C", repo)
        query(*git, "-c", "user.name=Test", "-c", "user.email=test@example.org",
              "commit", "--allow-empty", "-qm", "initial")
        query(*git, "worktree", "add", "-q", "-b", "export", path)
        data = self.cli("resources", "init")
        data["resources"]["wt"] = self.entry("worktree", path, common_dir=str(repo / ".git"))
        data = self.save(data)
        check(self.task, data, "wt")
        (repo / ".git/info/exclude").write_text("private\n")
        (path / "private").write_text("preserve")
        with self.assertRaisesRegex(ValueError, "ignored"):
            check(self.task, data, "wt")
        (path / "private").unlink()
        check(self.task, data, "wt")
        query(*git, "worktree", "remove", path)
        self.assertFalse(path.exists())
        self.assertTrue(repo.exists())

    def test_batch_and_partial_cleanup(self):
        data = self.cli("resources", "init")
        output = self.root / "build"
        output.mkdir()
        item = self.entry("output", output, root=str(self.root))
        item["owner"] = "batch"
        data.update(batch="batch", members=[dict(task="export", finished=False)])
        data["resources"]["out"] = item
        with self.assertRaisesRegex(ValueError, "unfinished"):
            check(self.task, data, "out")
        data["members"][0]["finished"] = True
        item["consumers"] = ["other"]
        with self.assertRaisesRegex(ValueError, "consumers"):
            check(self.task, data, "out")
        item.update(consumers=[], status="failed")
        data = self.save(data)
        check(self.task, data, "out")
        output.rename(self.root / "old")
        output.mkdir()
        with self.assertRaisesRegex(ValueError, "identity changed"):
            check(self.task, data, "out")
        data["resources"]["out"]["status"] = "absent"
        data = self.save(data)
        with self.assertRaisesRegex(ValueError, "Already cleaned"):
            check(self.task, data, "out")

    def test_docker_ownership_and_usage(self):
        data = self.cli("resources", "init")
        item = self.entry("container", self.root)
        item.update(identity="abc", location="desktop")
        data["resources"]["docker"] = item
        labels = {"agent-workflow.owner": "export"}
        usage = "busy"

        def docker(*args):
            if args[1] == "context":
                return "desktop"
            if args[1] == "ps":
                return usage
            return json.dumps([{"Id": "abc", "Config": {"Labels": labels}}])

        check(self.task, data, "docker", docker)
        item["kind"] = "image"
        with self.assertRaisesRegex(ValueError, "in use"):
            check(self.task, data, "docker", docker)
        usage = ""
        check(self.task, data, "docker", docker)
        labels.clear()
        with self.assertRaisesRegex(ValueError, "ownership changed"):
            check(self.task, data, "docker", docker)
