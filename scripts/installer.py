"""Turn the current environment state into link actions, then apply them.

The installer is deliberately small: it only creates symlinks into the
AgentsEnv repository and moves anything in the way to a timestamped backup.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from environments import EnvState, LinkStatus, inspect_link

# Installable units. One user-facing component may expand to several links:
# AGENTS.md is linked together with docs/ because AGENTS.md links into docs/.
COMPONENTS: dict[str, tuple[str, str]] = {
    "agents-md": (
        "AGENTS.md (+ docs)",
        "global rules, plus the docs/ they link to",
    ),
}

DEFAULT_COMPONENTS = ("agents-md",)


@dataclass
class Link:
    env: EnvState
    component: str
    label: str          # display name, e.g. "AGENTS.md" or "docs"
    target: Path
    source: Path
    status: LinkStatus

    @property
    def needs_change(self) -> bool:
        return self.status is not LinkStatus.OK

    @property
    def op(self) -> str:
        if self.status is LinkStatus.MISSING:
            return "create"
        if self.status is LinkStatus.OK:
            return "ok"
        return "relink"


def resolve(states: list[EnvState], components: list[str], repo_root: Path) -> list[Link]:
    """Expand the selected components into concrete links per environment."""
    links: list[Link] = []
    has_docs = (repo_root / "docs").is_dir()
    for env in states:
        if "agents-md" in components:
            links.append(
                Link(
                    env=env,
                    component="agents-md",
                    label=env.spec.agent_file,
                    target=env.root / env.spec.agent_file,
                    source=repo_root / "AGENTS.md",
                    status=env.agent_link,
                )
            )
            if has_docs:
                links.append(
                    Link(
                        env=env,
                        component="agents-md",
                        label="docs",
                        target=env.root / "docs",
                        source=repo_root / "docs",
                        status=env.docs_link,
                    )
                )
    return links


def _backup_path(target: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    candidate = target.with_name(f"{target.name}.bak-{stamp}")
    counter = 1
    while os.path.lexists(candidate):
        counter += 1
        candidate = target.with_name(f"{target.name}.bak-{stamp}-{counter}")
    return candidate


def apply(link: Link) -> Path | None:
    """Create the symlink, backing up whatever was at the target.

    Returns the backup path, if one was made.
    """
    target = link.target
    backup: Path | None = None

    target.parent.mkdir(parents=True, exist_ok=True)
    if os.path.lexists(target):
        backup = _backup_path(target)
        os.rename(target, backup)

    os.symlink(os.path.abspath(link.source), target)
    return backup


def verify(
    states: list[EnvState], components: list[str], repo_root: Path
) -> dict[str, list[str]]:
    """Re-inspect the given environments; return env key -> list of problems."""
    problems: dict[str, list[str]] = {}
    has_docs = (repo_root / "docs").is_dir()
    for env in states:
        issues: list[str] = []
        if "agents-md" in components:
            agent = inspect_link(env.root / env.spec.agent_file, repo_root / "AGENTS.md")
            if agent is not LinkStatus.OK:
                issues.append(f"{env.spec.agent_file} is {agent.value}")
            if has_docs:
                docs = inspect_link(env.root / "docs", repo_root / "docs")
                if docs is not LinkStatus.OK:
                    issues.append(f"docs is {docs.value}")
        if issues:
            problems[env.spec.key] = issues
    return problems
