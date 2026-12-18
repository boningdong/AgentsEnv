# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Preview, confirm or update a workspace in chat or a terminal."""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path

import yaml
from configuration import FIELDS, SECTIONS, empty_sections, encode, github_repo, load, merge
from workspace import checkout, discover, missing_links, save, snapshot

NO_CHECKS = "Verification not defined. Agree on checks before coding."


def ask(label, default=""):
    while True:
        value = input(f"{label}{f' [{default}]' if default else ''}: ").strip() or default
        if value:
            return value


def choose(label, options):
    print(f"\n{label}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    while True:
        choice = ask("Choice")
        if choice in map(str, range(1, len(options) + 1)):
            return int(choice) - 1


def project(args):
    if not (args.link or args.clone or args.new):
        if args.preview or args.apply:
            raise ValueError("Choose --link PATH, --clone OWNER/REPO or --new NAME.")
        mode = choose(
            "Project",
            [
                "Link an existing checkout (same files)",
                "Clone from GitHub (separate copy)",
                "Start a new Git project",
            ],
        )
        if mode == 0:
            args.link = ask("Checkout path")
        elif mode == 1:
            args.clone = ask("GitHub URL or owner/repo")
        else:
            args.new = ask("Project name")
            args.description = ask("Brief description")
    if args.link:
        path = checkout(args.link)
        source = {"mode": "link", "target": str(path), "path": path.name}
    elif args.clone:
        repo = github_repo(args.clone)
        url = args.clone if ":" in args.clone else f"https://github.com/{repo}.git"
        source = {"mode": "clone", "url": url, "path": repo.split("/")[1]}
    else:
        source = {"mode": "new", "path": args.new}
    source["path"] = args.folder or source["path"]
    return {
        **empty_sections(),
        "project": {"name": args.new or source["path"], "description": args.description or ""},
        "source": source,
        "tickets": {"type": "local"},
        "checks": [],
    }


def proposal(root, args, previous):
    if previous:
        if args.new or args.clone or args.link or args.folder:
            raise ValueError(
                "This workspace already has a source. Omit source options to update it."
            )
        data = load(root, previous)
        if args.description:
            data["project"]["description"] = args.description
    else:
        data = project(args)
    if args.tickets:
        data["tickets"] = (
            {"type": "local"}
            if args.tickets == "local"
            else {"type": "github", "repo": github_repo(args.tickets)}
        )
    source = data["source"]
    path = Path(source.get("target", root / source["path"]))
    if path.is_dir() and (not previous or args.refresh):
        merge(data, discover(path))
    if args.suggestions:
        merge(data, yaml.safe_load(args.suggestions.read_text()))
    return data


def edit_checks():
    status = choose("Check", ["Required", "Optional", "Required but unavailable"])
    return {
        "status": ("required", "optional", "unavailable")[status],
        "when": ask("When?", "every change"),
        "procedure": ask("Procedure or missing prerequisite and retry steps"),
        "evidence": ask("Required evidence"),
    }


def edit(data):
    action = choose(
        "Review",
        [
            "Save",
            "Edit a section",
            "Edit checks",
            "Change ticket source",
            "Change project description",
            "Cancel",
        ],
    )
    if action in (0, 5):
        return "save" if action == 0 else "cancel"
    if action == 3:
        value = ask("GitHub owner/repo or local")
        data["tickets"] = (
            {"type": "local"}
            if value == "local"
            else {"type": "github", "repo": github_repo(value)}
        )
    elif action == 4:
        data["project"]["description"] = ask("Description")
    else:
        if action == 1:
            section = SECTIONS[choose("Section", SECTIONS)]
            field = FIELDS[choose("Information", FIELDS)]
            entries = data[section][field]
            prompt = (
                "Reference (repo:, support:, workspace:, absolute path or URL)"
                if field == "references"
                else "Text"
            )
        else:
            entries = data["checks"]
        op = choose("Entries", ["Add", "Remove"]) if entries else 0
        if op == 0:
            entries.append(edit_checks() if action == 2 else ask(prompt))
        else:
            entries.pop(choose("Remove which entry?", entries))
    return "edit"


def preview(root, data, previous):
    verification = data["verification"]
    gaps = verification["gaps"]
    if data["checks"] or verification["supplements"] or verification["references"]:
        if NO_CHECKS in gaps:
            gaps.remove(NO_CHECKS)
    elif not gaps:
        gaps.append(NO_CHECKS)
    files, originals, data = encode(root, data)
    source = data["source"]
    repo = Path(source.get("target", root / source["path"]))
    print(f"\nWorkspace: {root}")
    print(f"Project: {data['project']['name']} {data['project']['description']}")
    print(
        f"Source: {source['mode']} {source.get('target', source.get('url', ''))} → {root / source['path']}"
    )
    print(f"Tickets: {data['tickets'].get('repo', 'local')}")
    print("Creates support/ and worktrees/ and adds missing README guides.")
    print("Adds missing AGENTS.md and CLAUDE.md at the workspace root.")
    for key in SECTIONS:
        for field, values in data[key].items():
            for value in values:
                print(f"{key} · {field}: {value}")
    for check in data["checks"]:
        print(
            f"{check['status']} ({check['when']}): {check['procedure']} — evidence: {check['evidence']}"
        )
    if repo.is_dir():
        for link in missing_links(root, data, repo, files):
            print(f"Unresolved reference: {link}")
    before = {**previous, **originals}
    changed = [name for name, content in files.items() if before.get(name) != content]
    for name in originals:
        if name in changed:
            print(f"{name} additions:\n{files[name][len(originals[name] or b'') :].decode()}")
    print("Settings to write:", ", ".join(changed) or "none")
    digest = hashlib.sha256(str(root).encode())
    for name, content in files.items():
        digest.update(name.encode())
        digest.update(hashlib.sha256(before.get(name) or b"").digest())
        digest.update(content)
    return digest.hexdigest(), files, originals, data


def main(args):
    root = args.workspace.expanduser().resolve()
    previous = snapshot(root)
    data = proposal(root, args, previous)
    ask_evaluation = not (args.preview or args.apply)
    while True:
        try:
            token, files, originals, prepared = preview(root, data, previous)
        except (TypeError, ValueError) as error:
            if args.preview or args.apply:
                raise
            print(error)
            token = None
        if args.preview:
            print(f"Preview ID: {token}")
            return
        if args.apply:
            if token != args.apply:
                raise ValueError("The proposal changed. Preview it again.")
            break
        if ask_evaluation and token:
            ask_evaluation = False
            answer = input(
                "What project criteria or evidence should reviewers also require? "
                "You can add more later (Enter for no additions): "
            ).strip()
            if answer:
                merge(data, {"rubrics": {"supplements": [answer]}})
                continue
        try:
            action = edit(data)
        except ValueError as error:
            print(error)
            continue
        if action == "cancel":
            return
        if action == "save" and token:
            break
    print(f"Saved {save(root, prepared, previous, files, originals)}")
    if data["source"]["mode"] == "new":
        print("Create the first commit before starting a ticket.")
    if data["source"]["mode"] == "clone" and not previous:
        print("Scan the new checkout with setup --refresh to add project references.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--link")
    source.add_argument("--clone")
    source.add_argument("--new")
    parser.add_argument("--folder")
    parser.add_argument("--description")
    parser.add_argument("--tickets", help="local or GitHub owner/repo")
    parser.add_argument("--suggestions", type=Path)
    parser.add_argument("--refresh", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true")
    mode.add_argument("--apply", metavar="PREVIEW_ID")
    try:
        main(parser.parse_args())
    except (EOFError, KeyboardInterrupt):
        sys.exit("Canceled.")
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        subprocess.CalledProcessError,
        yaml.YAMLError,
    ) as error:
        sys.exit(f"Setup failed: {error}")
