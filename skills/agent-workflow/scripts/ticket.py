# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Inspect a workspace or start a ticket in a linked Git worktree."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml
from configuration import load
from workspace import missing_links, snapshot


def git(path, *args):
    return subprocess.run(
        ["git", "-C", str(path), *args], check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


def workspace(path):
    current = (path or Path.cwd()).expanduser().resolve()
    for root in [current] if path else [current, *current.parents]:
        config = root / ".agent-workspace/workspace.yml"
        if config.is_file():
            return root, load(root, snapshot(root))
    raise ValueError("Workspace not found. Supply --workspace ROOT or run setup.")


def status(root, data):
    print(f"Workspace: {root}")
    print(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    for link in missing_links(root, data, root / data["source"]["path"]):
        print(f"Unresolved reference: {link}")
    for tracker in sorted(root.glob(".agent-workspace/batches/*/tracker.md")):
        print(f"Batch: {tracker}")
    for task in sorted(root.glob("worktrees/*/.agent-workspace/*")):
        if task.is_dir():
            entries = sorted((task / "history").glob("[0-9]*-*"))
            print(f"Task: {task}")
            print(f"Latest: {entries[-1].name if entries else 'no history'}")
            state = task / "review-state.yaml"
            if state.is_file():
                print(state.read_text())


def start(root, data, ticket, request, base):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", ticket) or not request.strip():
        raise ValueError("Use a short lowercase ticket ID and a nonempty request.")
    source = data["source"]
    repo = root / source["path"]
    if (
        repo.parent != root
        or Path(git(repo, "rev-parse", "--show-toplevel")).resolve() != repo.resolve()
    ):
        raise ValueError("Source checkout does not match the workspace. Rerun setup.")
    if source["mode"] == "link" and repo.resolve() != Path(source["target"]):
        raise ValueError("The checkout link changed. Rerun setup.")
    tree = root / "worktrees" / ticket
    task = tree / ".agent-workspace" / ticket
    if tree.parent.is_symlink() or tree.is_symlink():
        raise ValueError("Expected local worktree directories.")
    if tree.exists():
        if (task / "review-state.yaml").is_file() and (
            git(tree, "rev-parse", "--path-format=absolute", "--git-common-dir")
            == git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
        ):
            print(f"Existing ticket. Check its request and history before resuming: {task}")
            return
        raise ValueError(f"Path already in use: {tree}")
    commit = git(repo, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}")
    if git(repo, "ls-tree", "--name-only", commit, "--", ".agent-workspace"):
        raise ValueError("The base already tracks .agent-workspace; choose a clean base.")
    git(repo, "worktree", "add", "-b", f"agent/{ticket}", str(tree), commit)
    (task / "history").mkdir(parents=True)
    (task.parent / ".gitignore").write_text("*\n")
    template = Path(__file__).resolve().parents[1] / "assets/templates/review-state.yaml"
    state = yaml.safe_load(template.read_text())
    state.update(request=request, base=commit)
    with (task / "review-state.yaml").open("x") as out:
        yaml.safe_dump(state, out, sort_keys=False)
    print(f"Worktree: {tree}\nTask: {task}\nBase: {commit}")
    for link in missing_links(root, data, tree):
        print(f"Unresolved ticket reference: {link}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    new = actions.add_parser("start")
    new.add_argument("ticket")
    new.add_argument("--request", required=True)
    new.add_argument("--base", default="HEAD")
    args = parser.parse_args()
    try:
        root, data = workspace(args.workspace)
        if args.action == "status":
            status(root, data)
        else:
            start(root, data, args.ticket, args.request, args.base)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        yaml.YAMLError,
        subprocess.CalledProcessError,
    ) as error:
        sys.exit(f"Ticket command failed: {error}")
