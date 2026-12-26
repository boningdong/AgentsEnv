"""Exercise real Git checkouts and the public CLI without network access."""

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

RUN = Path(__file__).resolve().parents[1]


class HandoffTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.task = self.root / ".agent-workspace/job-records/task-1"
        self.history = self.task / "history"
        self.drafts = self.task / "drafts"
        self.drafts.mkdir(parents=True)
        (self.drafts / "product-spec.md").write_text("Export")
        (self.drafts / "mock.png").write_bytes(b"design")
        self.checkouts = []
        for name in ("worktrees/front", ".agent-workspace/worktrees/back"):
            repo = self.root / name
            self.git(repo, "init", "-q", str(repo), init=True)
            (repo / "source").write_text("original")
            self.git(repo, "add", "source")
            self.git(
                repo,
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.org",
                "commit",
                "-qm",
                "base",
            )
            self.checkouts.append({"path": str(repo), "base": self.git(repo, "rev-parse", "HEAD")})
        self.repo = repo
        (repo / ".agent-workspace").symlink_to(self.task)
        self.publish("product-approval")
        (self.task / "evidence/log").write_text("observed")

    def git(self, repo, *args, init=False):
        return subprocess.check_output(
            ["git", *args], cwd=self.root if init else repo, text=True
        ).strip()

    def cli(self, *args, error=None):
        result = subprocess.run(
            [sys.executable, RUN / "scripts/handoff.py", self.task, *args],
            capture_output=True,
            text=True,
            check=False,
        )
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def draft(self, kind, **updates):
        count = len(list(self.history.iterdir())) if self.history.exists() else 0
        template = RUN / f"assets/templates/{kind}.md"
        data = yaml.safe_load(template.read_text().split("---\n")[1])
        data.update(after=count, session=data["author"] + "-id")
        if kind == "product-approval":
            data.update(confirmation="Approved by user", assets=["mock.png"])
        elif kind == "contract-proposal":
            data.update(
                checkouts=self.checkouts,
                criteria="Spec",
                checks=[{"id": "A", "expected": "Export", "procedure": "Run", "evidence": "Log"}],
            )
        elif kind == "contract-review":
            path = self.history / f"{count:03}-contract-proposal.md"
            data.update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), decision="ACCEPT")
        elif kind == "follow-up":
            data.update(reason="CI failure: export")
        else:
            data.update(
                results=[{"id": "A", "result": "PASS", "observed": "Export", "evidence": "log"}]
            )
            if kind == "implementation-review":
                candidate = self.cli("status").split("Candidate: ")[1].splitlines()[0]
                data.update(candidate=candidate, code_quality="PASS", acceptance="PASS")
            else:
                data.update(reproduce="Check out recorded commit")
        file = self.drafts / f"{kind}.md"
        file.write_text("---\n" + yaml.safe_dump(data | updates) + "---\nDecision and rationale\n")
        return file

    def publish(self, kind, error=None, **updates):
        return self.cli("publish", kind, self.draft(kind, **updates), error=error)

    def contract(self):
        self.publish("contract-proposal")
        self.publish("contract-review")
        self.cli("validate", "--gate", "code")

    def test_approval_cycles(self):
        self.contract()
        self.publish("implementation-handoff")
        self.publish("implementation-review")
        self.cli("validate", "--gate", "deliver")
        (self.drafts / "mock.png").write_bytes(b"polish")
        self.assertIn("Cycle: 6", self.publish("product-approval"))
        self.assertEqual((self.history / "001-product-approval/mock.png").read_bytes(), b"design")
        self.cli("validate", "--gate", "deliver", error="Passing independent")
        self.contract()
        (self.history / "006-product-approval/mock.png").write_bytes(b"wrong")
        self.cli("validate", error="Approval asset differs")

    def test_committed_delivery_and_follow_up(self):
        self.contract()
        (self.repo / "source").write_text("updated")
        self.publish("implementation-handoff", error="Uncommitted")
        self.git(self.repo, "add", "source")
        self.publish("implementation-handoff", error="Uncommitted")
        self.git(self.repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "export")
        self.publish("implementation-handoff")
        self.publish("implementation-review")
        self.assertIn(self.git(self.repo, "rev-parse", "HEAD"), self.cli("validate", "--gate", "deliver"))
        self.cli("validate", "--gate", "code", error="Accepted contract")
        self.git(self.repo, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-qm", "changed head")
        self.cli("validate", "--gate", "deliver", error="Checkout differs")
        self.publish("follow-up")
        self.cli("validate", "--gate", "deliver", error="Passing independent")
        self.cli("validate", "--gate", "code")
        self.publish("implementation-handoff")
        self.publish("implementation-review")
        self.cli("validate", "--gate", "deliver")
        self.repo.rename(self.root / "retired")
        self.cli("validate")

    def test_legacy_dirty_review_readable_only(self):
        self.contract()
        self.publish("implementation-handoff")
        self.publish("implementation-review")
        (self.repo / "extra").write_text("legacy")
        sys.path.insert(0, str(RUN / "scripts"))
        self.addCleanup(sys.path.pop, 0)
        import handoff
        for path in sorted(self.history.iterdir())[3:]:
            header, body = handoff.parse(path.read_bytes())
            header["published"].pop("heads", None)
            target = header["published"] if "candidate" in header["published"] else header
            target["candidate"] = handoff.snapshot(self.checkouts)
            path.write_text("---\n" + yaml.safe_dump(header) + "---\n" + body)
        self.cli("validate")
        self.cli("validate", "--gate", "deliver", error="Uncommitted")
        self.publish("follow-up")

    def test_numbering_and_stale_draft(self):
        self.publish("contract-proposal", after=0, error="Stale")
        self.publish("contract-proposal")
        file = self.history / "002-contract-proposal.md"
        file.rename(self.history / "003-contract-proposal.md")
        self.cli("validate", error="History gap")

    def test_independence_and_revisions(self):
        self.publish("contract-proposal", author="reviewer", error="expected implementer")
        self.publish("contract-proposal")
        self.publish("contract-review", session="implementer-id", error="another role")
        self.publish("contract-review", sha256="wrong", error="digest")
        self.publish("contract-review", decision="CHANGES_REQUESTED")
        self.cli("validate", "--gate", "code", error="Accepted contract")
        self.publish("implementation-handoff", error="Invalid transition")
        self.contract()

    def test_checkout_and_evidence(self):
        self.contract()
        self.publish("implementation-handoff")
        self.publish("implementation-review", candidate="wrong", error="Wrong candidate")
        (self.repo / "new").write_text("later")
        self.publish("implementation-review", error="Checkout differs")
        (self.repo / "new").unlink()
        self.publish("implementation-review")
        (self.root / "worktrees/front/source").write_text("later")
        self.cli("validate", "--gate", "deliver", error="Uncommitted")
        (self.task / "evidence/log").unlink()
        self.cli("validate", error="Missing or unsafe")

    def test_block_and_retry(self):
        self.contract()
        self.publish("implementation-handoff")
        blocked = [{"id": "A", "result": "BLOCKED", "observed": "No bench", "evidence": None}]
        self.publish("implementation-review", results=blocked, error="Passing review")
        self.publish("implementation-review", acceptance="BLOCKED", results=blocked)
        self.cli("validate", "--gate", "deliver", error="Passing independent")
        self.publish("implementation-review")
        self.cli("validate", "--gate", "deliver")

    def test_fix_requires_fresh_handoff(self):
        self.contract()
        self.publish("implementation-handoff")
        self.publish("implementation-review", acceptance="FAIL", open_blockers=["F1"])
        self.publish("implementation-review", error="Invalid transition")
        self.publish("implementation-handoff", addressed=["F1"])
        self.cli("validate", "--gate", "deliver", error="Passing independent")
        self.publish("implementation-review", open_blockers=["F1"], error="no blockers")
        self.publish("implementation-review")
        self.cli("validate", "--gate", "deliver")
