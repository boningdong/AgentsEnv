# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Read-only identity and usage checks for one recorded resource."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))
from records import require, validate


def query(*args):
    return subprocess.check_output(args, text=True).strip()


def check(task, data, key, live=query):
    validate("resources", data)
    item = data["resources"][key]
    require(item["status"] not in ("removed", "absent"), "Already cleaned")
    require(not item["consumers"], "Active consumers")
    if item["owner"] != task.name:
        require(data["batch"] and item["owner"] == data["batch"] and data["members"]
                and all(member["finished"] is True for member in data["members"]),
                "Unknown owner or unfinished batch")
    kind, location, identity = item["kind"], item["location"], item["identity"]
    if kind in ("image", "container"):
        require(live("docker", "context", "show") == location, "Docker context changed")
        info = json.loads(live("docker", kind, "inspect", identity))[0]
        require(info["Id"] == identity and
                (info["Config"]["Labels"] or {}).get("agent-workflow.owner") == item["owner"],
                "Docker ownership changed")
        if kind == "image":
            require(not live("docker", "ps", "-aq", "--filter", f"ancestor={identity}"),
                    "Image still in use")
            require(len(info.get("RepoTags") or []) <= 1, "Multiple image tags")
        return
    path = Path(location)
    require(path.is_absolute() and path.resolve(strict=True) == path, "Unsafe path")
    require(not task.is_relative_to(path) and not path.is_relative_to(task.parent),
            "Protected records")
    stat = path.stat()
    require(identity == f"{stat.st_dev}:{stat.st_ino}", "Filesystem identity changed")
    if kind == "output":
        root = Path(item["root"])
        require(root.is_absolute() and root.resolve(strict=True) == root and root != Path("/")
                and root != path and path.is_relative_to(root), "Outside output root")
        require(".git" not in path.parts and ".agent-workspace" not in path.relative_to(root).parts
                and not (path / ".git").exists(), "Protected output path")
        return
    require(path.is_dir() and (path / ".git").is_file(), "Expected linked worktree")
    git = ("git", "-C", str(path))
    require(Path(live(*git, "rev-parse", "--show-toplevel")).resolve() == path,
            "Wrong worktree")
    require(Path(live(*git, "rev-parse", "--path-format=absolute", "--git-common-dir")).resolve()
            == Path(item["common_dir"]), "Repository changed")
    require(not live(*git, "status", "--porcelain", "--ignored", "-uall", "--ignore-submodules=none"),
            "Worktree has local or ignored files")
    require(live(*git, "for-each-ref", "--contains=HEAD", "--format=%(refname)", "refs/heads"),
            "No local branch preserves HEAD")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("key")
    args = parser.parse_args()
    try:
        task = args.task.resolve()
        manifest = task / "resources.yml"
        require(task.parent.name == "job-records" and task.parent.parent.name == ".agent-workspace"
                and not manifest.is_symlink(), "Unsafe task record")
        check(task, yaml.safe_load(manifest.read_text()), args.key)
        print("Identity checks passed; verify permissions, ownership and current usage before removal.")
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError,
            yaml.YAMLError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Retain resource: {exc}")
