"""Which agent environments exist on this machine, and how they are wired.

An "agent environment" is one CLI agent's global configuration directory:
the place it reads global instructions from. This module only knows how to
*find* and *inspect* them; changing them lives in ``installer.py``.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class LinkStatus(Enum):
    OK = "ok"          # correct symlink to this repo
    MISSING = "missing"  # nothing at the target path
    COPY = "copy"      # real file/dir, not a link
    OTHER = "other"    # symlink somewhere else
    BROKEN = "broken"  # dangling symlink


@dataclass(frozen=True)
class EnvSpec:
    key: str
    name: str
    agent_file: str          # filename the agent reads at its config root
    config_dirs: tuple[str, ...]  # candidates, first existing wins
    binary: str              # executable used for detection


SPECS: tuple[EnvSpec, ...] = (
    EnvSpec("opencode", "opencode", "AGENTS.md", ("~/.config/opencode",), "opencode"),
    EnvSpec("codex", "codex", "AGENTS.md", ("~/.codex",), "codex"),
    EnvSpec("claude", "claude", "CLAUDE.md", ("~/.claude",), "claude"),
    EnvSpec("deepseek", "deepseek", "AGENTS.md", ("~/.deepseek", "~/.config/deepseek"), "deepseek"),
    EnvSpec("pi", "pi", "AGENTS.md", ("~/.pi/agent",), "pi"),
)


@dataclass
class EnvState:
    spec: EnvSpec
    root: Path
    dir_exists: bool
    binary_path: str | None
    agent_link: LinkStatus
    docs_link: LinkStatus

    @property
    def detected(self) -> bool:
        return self.dir_exists or bool(self.binary_path)

    @property
    def display_root(self) -> str:
        home = str(Path.home())
        path = str(self.root)
        if path == home:
            return "~"
        if path.startswith(home + os.sep):
            return "~" + path[len(home):]
        return path

    @property
    def is_fully_linked(self) -> bool:
        return self.agent_link is LinkStatus.OK and self.docs_link is LinkStatus.OK


def inspect_link(target: Path, source: Path) -> LinkStatus:
    """Classify what currently sits at ``target`` relative to ``source``."""
    if not os.path.lexists(target):
        return LinkStatus.MISSING
    if target.is_symlink():
        if not os.path.exists(target):
            return LinkStatus.BROKEN
        try:
            resolved = target.resolve()
        except OSError:
            return LinkStatus.BROKEN
        return LinkStatus.OK if resolved == source.resolve() else LinkStatus.OTHER
    return LinkStatus.COPY


def _pick_root(spec: EnvSpec) -> tuple[Path, bool]:
    candidates = [_expand(path) for path in spec.config_dirs]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate, True
    return candidates[0], False


def _expand(raw: str) -> Path:
    """Expand ~ and env vars, honouring XDG_CONFIG_HOME for ~/.config."""
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg and raw.startswith("~/.config/"):
        raw = os.path.join(xdg, raw[len("~/.config/"):])
    return Path(os.path.expandvars(raw)).expanduser()


def scan(repo_root: Path) -> list[EnvState]:
    """Inspect every known environment without modifying anything."""
    states: list[EnvState] = []
    for spec in SPECS:
        root, exists = _pick_root(spec)
        states.append(
            EnvState(
                spec=spec,
                root=root,
                dir_exists=exists,
                binary_path=shutil.which(spec.binary),
                agent_link=inspect_link(root / spec.agent_file, repo_root / "AGENTS.md"),
                docs_link=inspect_link(root / "docs", repo_root / "docs"),
            )
        )
    return states


def summarize(state: EnvState) -> tuple[str, str]:
    """Human label + colour kind for the picker's status column."""
    if not state.detected:
        return "not installed", "muted"
    if not state.dir_exists:
        return "binary only", "warn"

    statuses = (state.agent_link, state.docs_link)
    if all(status is LinkStatus.OK for status in statuses):
        return "linked", "ok"
    if any(status is LinkStatus.BROKEN for status in statuses):
        return "broken link", "bad"
    if any(status is LinkStatus.OTHER for status in statuses):
        return "other link", "warn"
    if any(status is LinkStatus.COPY for status in statuses):
        return "copy, not link", "warn"
    if any(status is LinkStatus.OK for status in statuses):
        return "partial", "warn"
    return "not linked", "warn"
