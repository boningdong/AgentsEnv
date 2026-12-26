# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Publish and check one task's numbered engineering records."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import yaml

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
APPROVAL, PROPOSAL, DECISION, BUILD, REVIEW = (
    "product-approval",
    "contract-proposal",
    "contract-review",
    "implementation-handoff",
    "implementation-review",
)
FOLLOW_UP = "follow-up"
KINDS = (APPROVAL, PROPOSAL, DECISION, BUILD, REVIEW, FOLLOW_UP)
VERDICTS = ("PASS", "FAIL", "BLOCKED")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(raw):
    start, header, body = raw.decode().split("---\n", 2)
    require(not start and body.strip(), "Expected Markdown with YAML frontmatter")
    return yaml.safe_load(header), body


def check(value, shape, label):
    if isinstance(shape, dict):
        require(
            isinstance(value, dict) and value.keys() == shape.keys(),
            f"{label}: expected {', '.join(shape)}",
        )
        for key, child in shape.items():
            if key == "evidence" and value.get("result") == "BLOCKED" and value[key] is None:
                continue
            check(value[key], child, f"{label}.{key}")
    elif isinstance(shape, list):
        require(isinstance(value, list) and (value or not shape), f"{label}: invalid list")
        for item in value:
            check(item, shape[0] if shape else "<string>", label)
    elif isinstance(shape, int):
        require(type(value) is int and value >= 0, f"{label}: expected a sequence number")
    elif shape.startswith("<"):
        require(
            isinstance(value, str) and value.strip() and not value.startswith("<"),
            f"{label}: replace placeholder",
        )
    else:
        require(value == shape, f"{label}: expected {shape}")


def local_file(root, name):
    path = root / name
    require(
        not Path(name).is_absolute()
        and ".." not in Path(name).parts
        and path.resolve().is_relative_to(root.resolve())
        and path.is_file(),
        f"Missing or unsafe file: {name}",
    )
    return path


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE).stdout


def snapshot(checkouts, initial=False, committed_heads=None):
    """Fingerprint HEAD, tracked changes and nonignored untracked files in each checkout."""
    snapshots = {}
    for entry in checkouts:
        repo = Path(entry["path"])
        require(
            repo.is_absolute()
            and repo.is_dir()
            and Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").strip())).resolve()
            == repo.resolve(),
            f"Invalid checkout: {repo}",
        )
        require(str(repo.resolve()) not in snapshots, "Duplicate checkout")
        head = git(repo, "rev-parse", "HEAD").decode().strip()
        if committed_heads is not None:
            status = git(repo, "status", "--porcelain=v1", "-z", "-uall", "--ignore-submodules=none")
            require(
                not status or (status == b"?? .agent-workspace\0" and (repo / ".agent-workspace").is_symlink()),
                f"Uncommitted changes in {repo}; isolate unrelated work and commit task changes",
            )
            committed_heads[str(repo.resolve())] = head
        if initial:
            require(head == entry["base"], "Base differs from HEAD")
        else:
            git(repo, "merge-base", "--is-ancestor", entry["base"], head)
        diff = git(repo, "diff", "--binary", "--no-ext-diff", "--no-textconv", head, "--")
        extra = {}
        for name in git(repo, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
            if not name or name == b".agent-workspace":
                continue
            file = repo / os.fsdecode(name)
            require(file.is_symlink() or file.is_file(), f"Unsupported untracked path: {file}")
            content = os.fsencode(os.readlink(file)) if file.is_symlink() else file.read_bytes()
            extra[os.fsdecode(name)] = [file.lstat().st_mode, digest(content)]
        snapshots[str(repo.resolve())] = [head, digest(diff), extra]
    return digest(json.dumps(snapshots, sort_keys=True).encode())


def next_steps(kind, record):
    if kind == APPROVAL:
        return [PROPOSAL]
    if kind == PROPOSAL:
        return [DECISION]
    if kind == DECISION:
        return [BUILD, PROPOSAL] if record["decision"] == "ACCEPT" else [PROPOSAL]
    if kind == BUILD:
        return [REVIEW]
    if kind == FOLLOW_UP:
        return [BUILD, PROPOSAL]
    verdicts = (record["code_quality"], record["acceptance"])
    if "FAIL" in verdicts:
        return [BUILD, PROPOSAL]
    if "BLOCKED" in verdicts:
        return [REVIEW, BUILD, PROPOSAL]
    return [FOLLOW_UP]


class Exchange:
    def __init__(self, task):
        self.task = task
        self.count = self.cycle = 0
        self.allowed = [APPROVAL]
        self.roles = {}
        self.record = {}
        self.candidate = None
        self.heads = {}
        self.last_hash = None
        self.last_path = None

    def advance(self, kind, record, body, publishing=False):
        shape, _ = parse((TEMPLATES / f"{kind}.md").read_bytes())
        check(record, shape, kind)
        require(not re.search(r"^<[^>\n]+>$", body, re.MULTILINE), "Replace template text")
        require(record["after"] == self.count, "Stale draft: check status before publishing")
        require(kind == APPROVAL or kind in self.allowed, f"Invalid transition: {kind}")
        role = record["author"]
        session = record["session"].strip()
        require(
            self.roles.setdefault(session, role) == role, "Session already used by another role"
        )
        if kind in (APPROVAL, PROPOSAL, FOLLOW_UP):
            self.heads = {}
            self.candidate = None
        if kind == APPROVAL:
            self.cycle = self.count + 1
        elif kind == PROPOSAL:
            self.checkouts = record["checkouts"]
            self.ids = {row["id"] for row in record["checks"]}
            require(len(self.ids) == len(record["checks"]), "Duplicate check ID")
            if publishing:
                snapshot(self.checkouts, initial=True)
        elif kind == DECISION:
            require(record["decision"] in ("ACCEPT", "CHANGES_REQUESTED"), "Invalid decision")
            require(record["sha256"] == self.last_hash, "Wrong proposal digest")
        elif kind in (BUILD, REVIEW):
            rows = record["results"]
            require(
                len(rows) == len(self.ids) and {row["id"] for row in rows} == self.ids,
                "Results must cover each contract check exactly once",
            )
            for row in rows:
                require(row["result"] in VERDICTS, "Invalid check result")
                if row["evidence"] is not None:
                    local_file(self.task / "evidence", row["evidence"])
            if kind == BUILD:
                if publishing:
                    self.heads = {}
                    self.candidate = snapshot(self.checkouts, committed_heads=self.heads)
            else:
                require(record["candidate"] == self.candidate, "Wrong candidate")
                verdicts = (record["code_quality"], record["acceptance"])
                require(all(v in VERDICTS for v in verdicts), "Invalid verdict")
                if verdicts == ("PASS", "PASS"):
                    require(
                        not record["open_blockers"] and all(r["result"] == "PASS" for r in rows),
                        "Passing review requires passing checks and no blockers",
                    )
                if publishing and verdicts != ("BLOCKED", "BLOCKED"):
                    self.verify_checkout()
        self.allowed = next_steps(kind, record)
        self.count += 1
        self.record = record
        self.kind = kind

    def verify_checkout(self, delivery=False):
        heads = {} if delivery else None
        require(self.candidate == snapshot(self.checkouts, committed_heads=heads), "Checkout differs from candidate")
        if delivery:
            require(not self.heads or self.heads == heads, "Recorded commits differ")
            self.heads = heads

    def gate(self, gate):
        if gate == "code":
            require(BUILD in self.allowed, "Accepted contract required")
            if self.kind == DECISION:
                snapshot(self.checkouts, initial=True)
        elif gate == "deliver":
            require(FOLLOW_UP in self.allowed, "Passing independent review required")
            self.verify_checkout(delivery=True)

    def replay(self):
        history = self.task / "history"
        if not history.exists():
            return
        entries = {}
        for path in history.iterdir():
            match = re.fullmatch(r"(\d+)-([a-z-]+)(\.md)?", path.name)
            require(match and match[2] in KINDS, f"Unexpected entry: {path.name}")
            number, kind = int(match[1]), match[2]
            require(number not in entries and not path.is_symlink(), "Duplicate or linked entry")
            require(path.name == filename(number, kind), f"Invalid filename: {path.name}")
            entries[number] = kind, path
        for number in sorted(entries):
            require(number == self.count + 1, "History gap")
            kind, path = entries[number]
            entry = path / "approval.md" if kind == APPROVAL else path
            raw = entry.read_bytes()
            record, body = parse(raw)
            meta = record.pop("published")
            require(meta["previous"] == self.last_path, "Wrong predecessor")
            if kind == BUILD:
                self.candidate = meta["candidate"]
                self.heads = meta.get("heads", {})
            self.advance(kind, record, body)
            require(meta["cycle"] == self.cycle, "Wrong cycle")
            if kind == APPROVAL:
                names = ["product-spec.md", *record["assets"]]
                for name in names:
                    require(
                        digest(local_file(path, name).read_bytes()) == meta["files"][name],
                        f"Approval asset differs: {name}",
                    )
            self.last_path = str(entry.relative_to(self.task))
            self.last_hash = digest(raw)

    def status(self):
        print(f"After: {self.count} | Cycle: {self.cycle} | Latest: {self.last_path}")
        if self.count:
            print(f"SHA-256: {self.last_hash}")
            for field in ("decision", "code_quality", "acceptance", "open_blockers"):
                if field in self.record:
                    print(f"{field}: {self.record[field]}")
        if self.candidate:
            print(f"Candidate: {self.candidate}")
        for repo, head in self.heads.items():
            print(f"HEAD: {head} {repo}")
        print("Next:", "Coordinator: check delivery or publish follow-up" if FOLLOW_UP in self.allowed
              else ", ".join(self.allowed))


def filename(number, kind):
    return f"{number:03}-{kind}" + ("" if kind == APPROVAL else ".md")


def publish(state, kind, draft):
    record, body = parse(draft.read_bytes())
    state.advance(kind, record, body, publishing=True)
    history = state.task / "history"
    target = history / filename(state.count, kind)
    meta = {
        "cycle": state.cycle,
        "date": datetime.now().astimezone().isoformat(),
        "previous": state.last_path,
    }
    if kind == BUILD:
        meta["candidate"] = state.candidate
        meta["heads"] = state.heads
    with tempfile.TemporaryDirectory(dir=state.task) as tmp:
        staged = Path(tmp) / target.name
        entry = staged
        if kind == APPROVAL:
            staged.mkdir()
            entry = staged / "approval.md"
            meta["files"] = {}
            for name in ["product-spec.md", *record["assets"]]:
                require(
                    Path(name).name == name
                    and name.lower() != "approval.md"
                    and name not in meta["files"],
                    "Use unique sibling asset filenames",
                )
                source = local_file(draft.parent, name)
                shutil.copyfile(source, staged / name)
                meta["files"][name] = digest((staged / name).read_bytes())
        record["published"] = meta
        header = yaml.safe_dump(record, sort_keys=False, allow_unicode=True)
        raw = f"---\n{header}---\n{body}".encode()
        entry.write_bytes(raw)
        require(not os.path.lexists(target), "History entry already exists")
        staged.rename(target)
        state.last_path = f"history/{entry.relative_to(tmp)}"
        state.last_hash = digest(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    validate = commands.add_parser("validate")
    validate.add_argument("--gate", choices=("code", "deliver"))
    add = commands.add_parser("publish")
    add.add_argument("kind", choices=KINDS)
    add.add_argument("draft", type=Path)
    args = parser.parse_args()
    task = args.task.resolve()
    require(
        task.parent.name == "job-records" and task.parent.parent.name == ".agent-workspace",
        "Expected WORKSPACE/.agent-workspace/job-records/TASK",
    )
    publishing = args.command == "publish"
    if publishing:
        require(task.parent.parent.is_dir(), "Missing workspace")
        for folder in ("history", "drafts", "evidence"):
            (task / folder).mkdir(parents=True, exist_ok=True)
    for folder in ("history", "evidence", "drafts"):
        require(not (task / folder).is_symlink(), f"Linked {folder} is unsafe")
    fd = os.open(task, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX if publishing else fcntl.LOCK_SH)
        state = Exchange(task)
        state.replay()
        if publishing:
            publish(state, args.kind, args.draft.resolve())
        elif args.command == "validate":
            require(state.count, "Empty history")
            state.gate(args.gate)
        state.status()
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        yaml.YAMLError,
        subprocess.CalledProcessError,
    ) as exc:
        sys.exit(f"Invalid handoff: {exc}")
