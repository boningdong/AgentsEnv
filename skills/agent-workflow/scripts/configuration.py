"""Versioned workspace files. Sections are flat in memory and grouped on disk."""

import re
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlparse

import yaml

VERSION = 3
FILES = {
    "workspace.yml": ("project", "source", "tickets"),
    "knowledge/index.yml": ("overview", "development", "architecture", "materials"),
    "operations/index.yml": ("capabilities",),
    "evaluation/index.yml": ("rubrics", "verification"),
    "permissions.yml": ("permissions",),
}
SECTIONS = [key for keys in list(FILES.values())[1:] for key in keys]
FIELDS = ("references", "supplements", "gaps")
TOPIC_DIRS = {key: Path(name).parent for name, keys in FILES.items() for key in keys}


def empty_sections():
    return {key: {field: [] for field in FIELDS} for key in SECTIONS}


def mapping(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"{label}: expected exactly {', '.join(keys)}.")


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected nonempty text.")


def resolve(link, root, repo):
    """Return a local path, or None for an external URL."""
    text(link, "Reference")
    prefix, _, suffix = link.partition(":")
    if prefix in {"http", "https"} and urlparse(link).netloc:
        return None
    if Path(link).is_absolute():
        return Path(link)
    bases = {"repo": repo, "workspace": root / ".agent-workspace", "support": root / "support"}
    if (
        prefix not in bases
        or not suffix
        or Path(suffix).is_absolute()
        or ".." in Path(suffix).parts
    ):
        raise ValueError(
            f"Use repo:, workspace:, support:, an absolute path or an HTTP URL: {link}"
        )
    return bases[prefix] / suffix


def supplement_path(link):
    text(link, "Supplement")
    name = link.removeprefix("workspace:")
    if (
        not link.startswith("workspace:")
        or not re.fullmatch(
            r"(?:(?:knowledge|operations|evaluation)/)?[a-z0-9][a-z0-9_-]*\.md", name
        )
        or Path(name).stem == "readme"
    ):
        raise ValueError(f"Expected a workspace Markdown topic link: {link}")
    return name


def validate_sections(data, legacy=False):
    for key in SECTIONS:
        section = data[key]
        mapping(section, FIELDS, key)
        for field, values in section.items():
            if not isinstance(values, list):
                raise TypeError(f"{key}.{field}: expected a list.")
            for value in values:
                text(value, f"{key}.{field}")
        for link in section["references"]:
            resolve(link, Path("."), Path("."))
        if not legacy:
            for link in section["supplements"]:
                supplement_path(link)


def validate(data, legacy=False):
    mapping(data, [*FILES["workspace.yml"], *SECTIONS, "checks"], "Workspace")
    mapping(data["project"], ("name", "description"), "Project")
    text(data["project"]["name"], "Name")
    if not isinstance(data["project"]["description"], str):
        raise TypeError("Description must be text.")
    source = data["source"]
    modes = {"link": ["target"], "clone": ["url"], "new": []}
    if not isinstance(source, dict) or source.get("mode") not in modes:
        raise ValueError("Choose link, clone or new.")
    mapping(source, ["mode", "path", *modes[source["mode"]]], "Source")
    for value in source.values():
        text(value, "Source")
    name = source["path"]
    if (
        name.startswith(".")
        or "/" in name
        or name.lower() in {"support", "worktrees", "readme.md", "agents.md", "claude.md"}
    ):
        raise ValueError("Choose an unused checkout folder name.")
    if source["mode"] == "link" and not Path(source["target"]).is_absolute():
        raise ValueError("Link targets must be absolute.")
    if source["mode"] == "clone":
        github_repo(source["url"])
    tickets = data["tickets"]
    if tickets != {"type": "local"}:
        mapping(tickets, ("type", "repo"), "Tickets")
        if tickets["type"] != "github" or github_repo(tickets["repo"]) != tickets["repo"]:
            raise ValueError("Expected GitHub owner/repo.")
    validate_sections(data, legacy)
    if not isinstance(data["checks"], list):
        raise TypeError("Expected a list of checks.")
    for check in data["checks"]:
        mapping(check, ("status", "when", "procedure", "evidence"), "Check")
        for value in check.values():
            text(value, "Check")
        if check["status"] not in {"required", "optional", "unavailable"}:
            raise ValueError("Unknown check status.")
    if not data["checks"] and not any(data["verification"].values()):
        raise ValueError("Add a check, verification instructions or an explicit verification gap.")


def github_repo(value):
    text(value, "GitHub repository")
    match = re.fullmatch(
        r"(?:(?:https://github\.com/|git@github\.com:))?([\w.-]+)/([\w.-]+)/?", value
    )
    if match:
        owner, repo = match.groups()
        repo = repo.removesuffix(".git")
        if owner.strip(".") and repo.strip("."):
            return f"{owner}/{repo}"
    raise ValueError("Use owner/repo, a GitHub HTTPS URL or git@github.com:owner/repo.git.")


def prepare_topics(root, data):
    """Turn draft additions into links and append to registered topic files only."""
    files = {}
    originals = {}
    for key in SECTIONS:
        entries = data[key]["supplements"]
        links = []
        for entry in entries:
            if isinstance(entry, str) and entry.startswith("workspace:"):
                supplement_path(entry)
                if entry not in links:
                    links.append(entry)
                continue
            if isinstance(entry, dict):
                mapping(entry, ("topic", "text"), key)
                topic, note = entry["topic"], entry["text"]
            else:
                topic, note = key, entry
            text(note, key)
            text(topic, "Topic")
            if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", topic):
                raise ValueError("Use a lowercase topic slug, e.g. ui-acceptance.")
            link = f"workspace:{TOPIC_DIRS[key] / (topic + '.md')}"
            name = supplement_path(link)
            path = root / ".agent-workspace" / name
            if name not in files:
                if path.is_symlink() or (path.exists() and link not in entries):
                    raise ValueError(f"Cannot append to unregistered or linked file: {path}")
                if link in entries and not path.is_file():
                    raise ValueError(f"Restore missing supplement before editing: {path}")
                originals[name] = path.read_bytes() if path.exists() else None
                files[name] = originals[name] or f"# {topic.replace('-', ' ').title()}\n".encode()
            body = files[name].decode()
            if f"\n{note}\n" not in f"\n{body}\n":
                files[name] = (
                    body + ("\n" if body.endswith("\n") else "\n\n") + note + "\n"
                ).encode()
            if link not in links:
                links.append(link)
        data[key]["supplements"] = links
    return files, originals


def encode(root, data):
    data = deepcopy(data)
    files, originals = prepare_topics(root, data)
    validate(data)
    for name, keys in FILES.items():
        doc = {"version": VERSION, **{key: data[key] for key in keys}}
        if name == "evaluation/index.yml":
            doc["checks"] = data["checks"]
        files[name] = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True).encode()
    return files, originals, data


def migrate(old, root):
    mapping(
        old, ("version", "source", "tickets", "checks", "references", "notes"), "Legacy settings"
    )
    data = {**empty_sections(), "project": {"name": old["source"]["path"], "description": ""}}
    for key in ("source", "tickets", "checks"):
        data[key] = old[key]
    for item in old["references"]:
        location = item["location"]
        if not location.startswith(("http:", "https:", "repo:", "workspace:", "support:")):
            location = str(root / location)
        data["materials"]["references"].append(location)
        data["materials"]["supplements"].append(f"{item['name']}: {location}")
    data["overview"]["supplements"].extend(old["notes"])
    return data


def load(root, files):
    first = yaml.safe_load(files["workspace.yml"])
    version = first.get("version") if isinstance(first, dict) else None
    if version == 1:
        if len(files) != 1:
            raise ValueError("Legacy configuration conflicts with existing indexes.")
        data = migrate(first, root)
    else:
        data = {}
        for name, keys in FILES.items():
            if name not in files:
                raise ValueError(f"Missing .agent-workspace/{name}. Restore it before continuing.")
            doc = yaml.safe_load(files[name])
            fields = [*keys, "checks"] if name == "evaluation/index.yml" else keys
            mapping(doc, ["version", *fields], name)
            if version not in (2, VERSION) or doc.pop("version") != version:
                raise ValueError(f"Unsupported version in {name}.")
            data.update(doc)
    validate(data, legacy=version != VERSION)
    if version != VERSION:
        for key in SECTIONS:
            data[key]["supplements"] = [
                {"topic": key, "text": note} for note in data[key]["supplements"]
            ]
    return data


def merge(data, suggestions):
    """Allow additions only. A draft cannot redirect a checkout or remove existing rules."""
    if not isinstance(suggestions, dict) or set(suggestions) - {*SECTIONS, "checks"}:
        raise ValueError("Unknown suggestion section.")
    for key, section in suggestions.items():
        if key == "checks":
            section = {"checks": section}
        elif not isinstance(section, dict) or set(section) - set(FIELDS):
            raise ValueError(f"Invalid fields in {key}.")
        for field, entries in section.items():
            if not isinstance(entries, list):
                raise TypeError(f"{key}.{field} must be a list.")
            target = data["checks"] if key == "checks" else data[key][field]
            for entry in entries:
                if entry not in target:
                    target.append(entry)
