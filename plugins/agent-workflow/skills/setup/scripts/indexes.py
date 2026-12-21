"""Derive document catalogs from visible Markdown, without following references."""

import os
import tempfile
from pathlib import Path

import yaml
from markdown_it import MarkdownIt

TOPICS = ("knowledge", "evaluation")
PARSER = MarkdownIt("commonmark")


def documents(folder):
    for path in sorted(folder.iterdir()):
        if path.name.startswith(".") or path.is_symlink():
            continue
        if path.is_dir():
            yield from documents(path)
        elif path.is_file() and path.suffix.lower() == ".md" and path.name.lower() != "readme.md":
            yield path


def describe(root, path):
    source = path.read_text(encoding="utf-8")
    if source.startswith("---\n"):
        _, separator, body = source[4:].partition("\n---\n")
        if separator:
            source = body
    title = summary = ""
    headings = []
    tokens = PARSER.parse(source)
    for index, token in enumerate(tokens):
        if token.level or token.type not in ("heading_open", "paragraph_open"):
            continue
        content = " ".join(tokens[index + 1].content.split())
        if token.type == "heading_open":
            if token.tag == "h1" and not title:
                title = content
            else:
                headings.append(content)
        elif not summary:
            summary = content[:300]
    return {
        "path": path.relative_to(root).as_posix(),
        "title": title or path.stem,
        "summary": summary,
        "headings": headings,
    }


def catalogs(root):
    result = {}
    for topic in TOPICS:
        items = [describe(root, path) for path in documents(root / topic)]
        path = root / ".agent-workspace/indexes" / f"{topic}.yml"
        result[path] = yaml.safe_dump(items, allow_unicode=True, sort_keys=False, width=1000)
    return result


def update(root, *, check_only=False):
    for path, content in catalogs(root).items():
        if path.is_file() and path.read_bytes() == content.encode():
            continue
        if check_only:
            raise ValueError(f"Missing or stale index: {path}. Run refresh.")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as draft:
            try:
                draft.write(content.encode())
                draft.flush()
                os.replace(draft.name, path)
            finally:
                Path(draft.name).unlink(missing_ok=True)
        print(f"Indexed {path.stem}: {path}")
