# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7", "markdown-it-py>=3,<5"]
# ///
"""Preview, initialize, check or refresh an agent-workflow workspace."""

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from indexes import TOPICS, update

GUIDES = Path(__file__).resolve().parents[1] / "assets/guides"
CONFIG = ".agent-workspace/workspace.yml"
DIRS = (
    *TOPICS,
    "support",
    "worktrees",
    ".agent-workspace",
    ".agent-workspace/indexes",
    ".agent-workspace/job-records",
)
FILES = {
    "README.md": "root.md",
    "AGENTS.md": "agents-guide.md",
    "CLAUDE.md": "claude-guide.md",
    "permissions.md": "permissions.md",
    **{f"{name}/README.md": f"{name}.md" for name in (*TOPICS, "support")},
}
INDEXES = [f".agent-workspace/indexes/{topic}.yml" for topic in TOPICS]
RESERVED = {name.lower() for name in (*DIRS, *FILES)}


def git(*args, cwd=None):
    return subprocess.run(
        ["git", *args], check=True, cwd=cwd, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


def checkout(path):
    if (
        not path.is_dir()
        or Path(git("rev-parse", "--show-toplevel", cwd=path)).resolve() != path.resolve()
    ):
        raise ValueError(f"Expected a Git checkout root: {path}")


def layout(root, *, required=False):
    if root.exists() and not root.is_dir():
        raise ValueError(f"Expected a workspace directory: {root}")
    for name in (*DIRS, *FILES, CONFIG, *INDEXES):
        path = root / name
        if path.is_symlink() or (
            path.exists() and not (path.is_dir() if name in DIRS else path.is_file())
        ):
            raise ValueError(f"Unsafe workspace path: {path}")
        if required and name not in INDEXES and not path.exists():
            raise ValueError(f"Missing {path}. Restore it or run repair for missing guides.")


def valid_name(name):
    if (
        not isinstance(name, str)
        or not name.strip()
        or name.startswith(".")
        or Path(name).name != name
        or name.lower() in RESERVED
    ):
        raise ValueError(f"Invalid or reserved repository folder: {name!r}")


def repositories(root, config):
    if (
        not isinstance(config, dict)
        or set(config) != {"version", "description", "repositories"}
        or config["version"] != 1
        or not isinstance(config["description"], str)
        or not isinstance(config["repositories"], list)
        or not config["repositories"]
    ):
        raise ValueError(f"Invalid or unsupported {CONFIG}")
    names = set()
    for repo in config["repositories"]:
        if not isinstance(repo, dict) or set(repo) not in ({"path"}, {"path", "target"}):
            raise ValueError("Expected repository path and optional link target")
        name = repo["path"]
        valid_name(name)
        if name.casefold() in names:
            raise ValueError(f"Duplicate repository: {name}")
        names.add(name.casefold())
        path = root / name
        if "target" in repo:
            if not path.is_symlink() or str(path.resolve()) != repo["target"]:
                raise ValueError(f"Repository link changed: {path}")
        elif path.is_symlink():
            raise ValueError(f"Expected a local checkout: {path}")
        checkout(path)
    return names


def plan(root, args, existing):
    config = existing or {"version": 1, "description": args.description or "", "repositories": []}
    names = {repo["path"].casefold() for repo in config["repositories"]}
    actions = []
    if args.description is not None:
        config["description"] = args.description
    for mode in ("link", "clone", "new"):
        for value in getattr(args, mode):
            if mode == "link":
                source = Path(value).expanduser().resolve(strict=True)
                checkout(source)
                if root.is_relative_to(source):
                    raise ValueError("Choose a workspace outside the source checkout.")
                name = source.name
            elif mode == "clone":
                match = re.fullmatch(
                    r"(?:(?:https://github\.com/|git@github\.com:))?([\w.-]+)/([\w.-]+)/?", value
                )
                if not match or not match[1].strip("."):
                    raise ValueError("Use a GitHub URL or owner/repository.")
                name = match[2].removesuffix(".git")
                source = value if ":" in value else f"https://github.com/{match[1]}/{name}.git"
            else:
                name, source = value, None
            valid_name(name)
            dest = root / name
            repo = {"path": name}
            if mode == "link" and dest != source:
                repo["target"] = str(source)
            if repo in config["repositories"] and mode == "link":
                continue
            if name.casefold() in names or (os.path.lexists(dest) and dest != source):
                raise ValueError(f"Repository destination already in use: {dest}")
            names.add(name.casefold())
            config["repositories"].append(repo)
            if dest != source:
                actions.append((mode, source, dest))
    if not names:
        raise ValueError("Specify at least one --link PATH, --clone OWNER/REPO or --new NAME.")
    return config, actions


def provision(root, config, actions, original):
    root.mkdir(parents=True, exist_ok=True)
    created = []
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staging = Path(tmp)
        for mode, source, dest in actions:
            path = staging / dest.name
            if mode == "link":
                path.symlink_to(source, target_is_directory=True)
            elif mode == "clone":
                git("clone", "--", str(source), str(path))
            else:
                git("init", "-q", str(path))
        try:
            for _, _, dest in actions:
                if os.path.lexists(dest):
                    raise ValueError(f"Repository destination already in use: {dest}")
                (staging / dest.name).rename(dest)
                created.append(dest)
            repositories(root, config)
            guides(root)
            target = root / CONFIG
            if (
                target.is_symlink()
                or (target.read_bytes() if target.exists() else None) != original
            ):
                raise ValueError("Workspace changed during setup. Preview again.")
            if original is None or yaml.safe_load(original) != config:
                draft = staging / ".config"
                draft.write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True))
                draft.replace(target)
        except (OSError, ValueError, subprocess.CalledProcessError, KeyboardInterrupt):
            for dest in created:
                dest.rename(staging / dest.name)
            raise


def guides(root):
    for name in DIRS:
        (root / name).mkdir(exist_ok=True)
    for name, template in FILES.items():
        path = root / name
        if not path.exists():
            content = (GUIDES / template).read_text()
            with path.open("x") as out:
                out.write(content)
            print(f"Created {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "refresh", "validate", "repair"):
        sub = commands.add_parser(command)
        sub.add_argument("workspace", type=Path)
        if command == "init":
            for mode in ("link", "clone", "new"):
                sub.add_argument(f"--{mode}", action="append", default=[])
            sub.add_argument("--description")
            sub.add_argument("--apply", action="store_true", help="Write the confirmed plan")
    args = parser.parse_args()
    root = args.workspace.expanduser().resolve()
    if os.path.lexists(root / ".git"):
        raise ValueError("Select the outer workspace, not a Git checkout.")
    layout(root)
    target = root / CONFIG
    original = target.read_bytes() if target.exists() else None
    config = yaml.safe_load(original) if original is not None else None
    if original is not None:
        repositories(root, config)
        if not (root / "permissions.md").is_file():
            raise ValueError("Restore missing permissions.md before continuing.")
    elif args.command != "init" or (root / ".agent-workspace").exists():
        raise ValueError(
            f"Missing {CONFIG}. Restore existing settings or initialize a new workspace."
        )
    if args.command == "init":
        config, actions = plan(root, args, config)
        print(f"Workspace: {root}")
        print(yaml.safe_dump(config, sort_keys=False, allow_unicode=True))
        for mode, source, dest in actions:
            print(f"{mode}: {source or ''} → {dest}")
        print("Create missing folders:", ", ".join(DIRS))
        for name in FILES:
            print("Preserve" if (root / name).exists() else "Create", name)
        if not args.apply:
            print("Preview only. After confirmation, repeat with --apply.")
            return
        provision(root, config, actions, original)
    elif args.command == "repair":
        guides(root)
    layout(root, required=True)
    update(root, check_only=args.command == "validate")
    print(f"Workspace structure and indexes verified: {root}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, yaml.YAMLError) as exc:
        sys.exit(f"Workspace error: {exc}")
