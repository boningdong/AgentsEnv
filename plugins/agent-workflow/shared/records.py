# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Maintain mutable Coordinator records alongside immutable handoffs."""

import argparse
import fcntl
import os
import sys
import tempfile
from pathlib import Path

import yaml


def require(ok, message):
    if not ok:
        raise ValueError(message)


def defaults(kind):
    if kind == "resources":
        return dict(revision=0, batch=None, members=[], references=[], resources={})
    return dict(revision=0, request=None, mode="manual", retry_limit=2, retries={}, prs={})


def validate(kind, data):
    require(data.keys() == defaults(kind).keys(), "Unexpected or missing record fields")
    require(type(data["revision"]) is int and data["revision"] >= 0, "Invalid revision")
    if kind == "resources":
        require(isinstance(data["members"], list) and isinstance(data["references"], list),
                "Invalid batch details")
        for item in data["resources"].values():
            require(item["kind"] in ("worktree", "output", "container", "image"), "Unknown resource")
            require(item["status"] in ("active", "retained", "failed", "removed", "absent"),
                    "Unknown cleanup status")
            require(all(item[k] for k in ("identity", "location", "owner", "proof", "created")),
                    "Missing ownership information")
            require(isinstance(item["consumers"], list) and {"attempt", "reason"} <= item.keys(),
                    "Missing cleanup details")
        return
    require(data["mode"] in ("manual", "auto"), "Invalid merge mode")
    require(type(data["retry_limit"]) is int and data["retry_limit"] >= 0, "Invalid retry limit")
    require(all(type(n) is int and n >= 0 for n in data["retries"].values()), "Invalid counters")
    for pr in data["prs"].values():
        require(all(pr[k] for k in ("repo", "target", "branch", "candidate", "head")),
                "Incomplete PR identity")
        require({"url", "checks", "review", "feedback", "approval", "merged"} <= pr.keys(),
                "Missing PR state")


def ready(data, key, head):
    """Validate recorded readiness. The Coordinator must also enforce live server rules."""
    pr = data["prs"][key]
    require(data["request"] and pr["url"] and not pr["merged"], "Missing request or open PR")
    require(head == pr["head"], "Remote head changed")
    require(pr["checks"] == "pass" and pr["review"] == "pass" and pr["feedback"] == [],
            "Outstanding checks or review")
    if data["mode"] == "manual":
        require(pr["approval"] == head, "Manual approval required for this head")


def save(path, data):
    validate(path.stem, data)
    data["revision"] += 1
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / path.name
        staged.write_text(yaml.safe_dump(data, sort_keys=False))
        os.replace(staged, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("kind", choices=("landing", "resources"))
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("init")
    commands.add_parser("merged")
    commands.add_parser("save").add_argument("draft", type=Path)
    commands.add_parser("retry").add_argument("failure")
    gate = commands.add_parser("ready")
    gate.add_argument("key")
    gate.add_argument("head")
    args = parser.parse_args()
    task = args.task.resolve()
    require(task.parent.name == "job-records" and task.parent.parent.name == ".agent-workspace"
            and task.parent.is_dir(), "Expected workspace task path")
    if args.action == "init":
        task.mkdir(exist_ok=True)
    path = task / f"{args.kind}.yml"
    fd = os.open(task, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        require(not path.is_symlink(), "Linked record")
        if args.action == "init" and not path.exists():
            save(path, defaults(args.kind))
        current = yaml.safe_load(path.read_text())
        validate(args.kind, current)
        if args.action == "save":
            draft = yaml.safe_load(args.draft.read_text())
            validate(args.kind, draft)
            require(draft["revision"] == current["revision"], "Stale draft")
            if args.kind == "landing":
                require(draft["retries"] == current["retries"], "Use retry for counters")
                for key, old in current["prs"].items():
                    new = draft["prs"][key]
                    if old["merged"]:
                        require(old == new, "Cannot replace merged PR")
                    elif any(old[k] != new[k] for k in ("repo", "target", "branch", "url", "candidate", "head")):
                        new.update(approval=None, checks="pending", review="pending", merged=None)
            else:
                require(current["resources"].keys() <= draft["resources"].keys(), "Keep resource history")
                for key, old in current["resources"].items():
                    new = draft["resources"][key]
                    require(all(old.get(k) == new.get(k) for k in (
                        "kind", "identity", "location", "owner", "created", "root", "common_dir"
                    )), "Use a new resource key for a new allocation")
            save(path, draft)
        elif args.action in ("retry", "ready", "merged"):
            require(args.kind == "landing", "Expected landing record")
            if args.action == "merged":
                require(current["prs"] and all(pr["merged"] and pr["merged"]["head"] == pr["head"]
                        and pr["merged"]["commit"] and pr["merged"]["time"]
                        for pr in current["prs"].values()), "Merge incomplete")
            elif args.action == "ready":
                ready(current, args.key, args.head)
            else:
                count = current["retries"].get(args.failure, 0)
                require(count < current["retry_limit"], "Retry limit reached")
                current["retries"][args.failure] = count + 1
                save(path, current)
        print(path)
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, AttributeError, KeyError, TypeError, yaml.YAMLError) as exc:
        sys.exit(f"Invalid record: {exc}")
