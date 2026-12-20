"""Exercise the two review loops in a standalone task directory."""

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/handoff.py"


class HandoffTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.task = Path(tmp.name) / "task"
        self.history = self.task / "history"
        self.history.mkdir(parents=True)
        self.base = {"base": "rev1", "checkout": str(Path(tmp.name) / "project")}
        self.result = {"id": "A", "result": "PASS", "observed": "1ms", "evidence": "trace.csv"}
        self.propose()

    def publish(self, suffix, **fields):
        number = len(list(self.history.iterdir())) + 1
        path = self.history / f"{number:03}-{suffix}"
        raw = yaml.safe_dump({"date": "2026-12-19", **fields})
        if path.suffix == ".md":
            raw = f"---\n{raw}---\nTiming per board guide.\n"
        path.write_text(raw)
        return path.relative_to(self.task).as_posix()

    def gate(self, name, error=None):
        run = subprocess.run(
            [sys.executable, SCRIPT, self.task, "--gate", name],
            capture_output=True,
            text=True,
            check=False,
        )
        if error:
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(error, run.stderr)
        else:
            self.assertEqual(run.returncode, 0, run.stderr)

    def propose(self):
        self.proposal = self.publish(
            "contract-proposal.md",
            author="implementer",
            next="reviewer",
            requirement="Fix timing",
            criteria="Board guide",
            **self.base,
            checks=[{"id": "A", "expected": "1ms", "procedure": "Measure", "evidence": "Trace"}],
        )

    def decide(self, decision="ACCEPT"):
        self.review = self.publish(
            "contract-review.md",
            author="reviewer",
            next="implementer",
            proposal=self.proposal,
            decision=decision,
            sha256=hashlib.sha256((self.task / self.proposal).read_bytes()).hexdigest(),
        )

    def submit(self, **changes):
        fields = dict(
            author="implementer",
            next="reviewer",
            review=self.review,
            candidate="build7",
            reproduce="Run on bench",
            addressed=[],
            results=[self.result],
            **self.base,
        )
        self.handoff = self.publish("implementation-handoff.yaml", **(fields | changes))

    def verdict(self, **changes):
        fields = {
            "author": "reviewer",
            "next": "coordinator",
            "handoff": self.handoff,
            "candidate": "build7",
            "code_quality": "PASS",
            "acceptance": "PASS",
            "results": [self.result],
            "open_blockers": [],
        }
        self.publish("implementation-review.md", **(fields | changes))

    def test_contract_revision_and_hash(self):
        self.gate("record")
        self.decide("CHANGES_REQUESTED")
        self.gate("code", "needs changes")
        self.propose()
        self.gate("code", "Latest entry")
        self.decide()
        self.gate("code")
        with (self.task / self.proposal).open("a") as out:
            out.write("Changed\n")
        self.gate("code", "Stale proposal hash")

    def test_wrong_checkout_or_base(self):
        self.decide()
        self.submit(checkout="/elsewhere")
        self.gate("record", "Wrong checkout")
        self.submit(base="rev2")
        self.gate("record", "Wrong base")

    def test_blocked_then_rechecked(self):
        self.decide()
        self.submit()
        blocked = dict(self.result, result="BLOCKED", observed="No bench", evidence="Retry Friday")
        self.verdict(acceptance="BLOCKED", results=[blocked], open_blockers=["B"])
        self.gate("record")
        self.gate("deliver", "Delivery requires")
        self.verdict(results=[blocked])
        self.gate("deliver", "Delivery requires")
        self.verdict()
        self.gate("deliver")

    def test_fix_requires_fresh_review(self):
        self.decide()
        self.submit()
        self.verdict(acceptance="FAIL", open_blockers=["F1"])
        self.gate("deliver", "Delivery requires")
        previous = self.handoff
        self.submit(candidate="build8", addressed=["F1"])
        self.gate("record")
        self.gate("deliver", "Latest entry")
        self.verdict(handoff=previous)
        self.gate("deliver", "Stale handoff")
        self.verdict()
        self.gate("deliver", "Wrong candidate")
        self.verdict(candidate="build8", results=[dict(self.result, id="B")])
        self.gate("deliver", "cover the contract")
        self.verdict(candidate="build8")
        self.gate("deliver")
