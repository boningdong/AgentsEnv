"""Read-only discovery and confirmed workspace writes."""

import os
import subprocess
import tempfile
from pathlib import Path

from configuration import FILES, SECTIONS, github_repo, resolve

GUIDES = Path(__file__).resolve().parents[1] / "assets/guides"
FOLDERS = (
    ".agent-workspace",
    ".agent-workspace/knowledge",
    ".agent-workspace/operations",
    ".agent-workspace/evaluation",
    "support",
    "worktrees",
)


def git(*args, cwd=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


def checkout(value):
    path = Path(value).expanduser().resolve(strict=True)
    if not path.is_dir() or Path(git("rev-parse", "--show-toplevel", cwd=path)).resolve() != path:
        raise ValueError("Select the root of a Git checkout.")
    return path


def origin(path):
    if "origin" not in git("remote", cwd=path).splitlines():
        return None
    try:
        return github_repo(git("config", "--get", "remote.origin.url", cwd=path))
    except ValueError:
        return None


def discover(path):
    """Suggest references, never infer a mandatory check from a filename."""
    sources = {
        "overview": ["README.md", "AGENTS.md", "CLAUDE.md"],
        "development": ["CONTRIBUTING.md", "docs/coding-standards.md", ".editorconfig"],
        "architecture": ["ARCHITECTURE.md", "docs/architecture*.md"],
        "capabilities": ["Makefile", "package.json", "pyproject.toml", "harness/*/README.md"],
        "rubrics": ["docs/templates/*review*.md", ".github/pull_request_template.md"],
        "verification": [".github/workflows/*.yml", ".github/workflows/*.yaml", "docs/testing.md"],
    }
    return {
        key: {
            "references": [
                f"repo:{p.relative_to(path)}"
                for pattern in patterns
                for p in sorted(path.glob(pattern))
                if p.is_file()
            ]
        }
        for key, patterns in sources.items()
    }


def snapshot(root):
    files = {}
    for folder in FOLDERS:
        path = root / folder
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError(f"Expected a local workspace directory: {path}")
    for name in FILES:
        path = root / ".agent-workspace" / name
        if path.is_symlink():
            raise ValueError(f"Cannot replace a linked index: {path}")
        if path.exists():
            files[name] = path.read_bytes()
    if files and "workspace.yml" not in files:
        raise ValueError("Found indexes without workspace.yml; restore the original settings.")
    return files


def missing_links(root, data, repo, pending=()):
    for key in SECTIONS:
        for link in data[key]["supplements"]:
            if (
                isinstance(link, str)
                and link.removeprefix("workspace:") not in pending
                and not resolve(link, root, repo).is_file()
            ):
                yield f"{key}: {link}"
        for link in data[key]["references"]:
            path = resolve(link, root, repo)
            if path is not None and not path.exists():
                yield f"{key}: {link}"


def prepare(root, source, existing):
    target = root / source["path"]
    if source["mode"] == "link":
        original = checkout(source["target"])
        if root.is_relative_to(original):
            raise ValueError("Choose a workspace outside the linked checkout.")
        if not os.path.lexists(target):
            target.symlink_to(original, target_is_directory=True)
        if not target.is_symlink() or target.resolve() != original:
            raise ValueError(f"Destination already in use: {target}")
    elif os.path.lexists(target):
        if target.is_symlink() or not existing:
            raise ValueError(f"Destination already in use: {target}")
        checkout(target)
        if source["mode"] == "clone" and origin(target) != github_repo(source["url"]):
            raise ValueError("Existing checkout has a different origin.")
    else:
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            staged = Path(tmp) / "checkout"
            if source["mode"] == "clone":
                git("clone", "--", source["url"], str(staged))
            else:
                git("init", "-q", str(staged))
            if os.path.lexists(target):
                raise ValueError(f"Destination already in use: {target}")
            staged.rename(target)
    return target


def write_guides(root):
    for filename in ("AGENTS.md", "CLAUDE.md"):
        path = root / filename
        if os.path.lexists(path):
            print(f"Preserved {path}. Check that it routes requests to agent-workflow.")
            continue
        with path.open("x") as out:
            out.write((GUIDES / filename).read_text())
    for folder in ("", *FOLDERS):
        path = root / folder / "README.md"
        if not os.path.lexists(path):
            name = "settings" if folder == ".agent-workspace" else Path(folder).name or "root"
            template = GUIDES / f"{name}.md"
            with path.open("x") as out:
                out.write(template.read_text())


def commit_files(root, files, previous, originals):
    if snapshot(root) != previous:
        raise ValueError("Settings changed during setup. Reopen the wizard.")
    base = root / ".agent-workspace"
    for name, original in originals.items():
        path = base / name
        if path.is_symlink() or (path.read_bytes() if path.exists() else None) != original:
            raise ValueError(f"Supplement changed during setup: {name}. Preview again.")
    previous = {**previous, **originals}
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        written = []
        try:
            for name, content in files.items():
                if previous.get(name) == content:
                    continue
                draft = Path(tmp) / "draft"
                draft.write_bytes(content)
                draft.replace(base / name)
                written.append(name)
        except (OSError, KeyboardInterrupt):
            for name in written:
                if previous.get(name) is not None:
                    (base / name).write_bytes(previous[name])
                else:
                    (base / name).unlink()
            raise


def save(root, data, previous, files, originals):
    if snapshot(root) != previous:
        raise ValueError("Settings changed during setup. Reopen the wizard.")
    root.mkdir(parents=True, exist_ok=True)
    target = prepare(root, data["source"], bool(previous))
    for folder in FOLDERS:
        (root / folder).mkdir(exist_ok=True)
    write_guides(root)
    commit_files(root, files, previous, originals)
    for link in missing_links(root, data, target):
        print(f"Unresolved reference: {link}")
    return root / ".agent-workspace/workspace.yml"
