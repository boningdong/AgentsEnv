#!/usr/bin/env python3
"""AgentsEnv setup: link this repository into local agent environments.

Flow: scan environments -> pick environments -> pick components ->
plan -> apply -> verify -> summary.

Run ``./setup --help`` for options.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import environments
import installer
from environments import EnvState
from ui import (
    FAIL,
    OK,
    Choice,
    Output,
    TTYError,
    Theme,
    box,
    make_theme,
    pad,
    pick,
    run_spinner,
    wrap,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
EXIT_OK = 0
EXIT_FAIL = 1
EXIT_USAGE = 2
EXIT_CANCEL = 130


class UsageError(Exception):
    pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="setup",
        description=(
            "Link this repository's AGENTS.md and docs/ into the global config\n"
            "directory of each supported agent CLI.\n\n"
            "Stages: scan environments -> select environments -> select components\n"
            "        -> plan -> install -> verify and summarize"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "output symbols:\n"
            "  ✓ success or verified      ✗ failure\n"
            "  ! warning                  › informational note\n"
            "  + link will be created     ~ backup existing path, then relink\n"
            "  link states: linked, partial, copy, other link, broken link,\n"
            "               not installed\n"
            "\n"
            "exit codes:\n"
            "  0    success\n"
            "  1    a link could not be written, or verification failed\n"
            "  2    usage error, missing AGENTS.md, or no terminal\n"
            "  130  cancelled\n"
            "\n"
            "examples:\n"
            "  ./setup                          interactive setup\n"
            "  ./setup --list                   show what was detected\n"
            "  ./setup --dry-run                show the plan, change nothing\n"
            "  ./setup --env codex,claude --yes apply without prompts\n"
        ),
    )
    parser.add_argument(
        "--env",
        metavar="KEYS",
        help="comma-separated environments (opencode,codex,claude,deepseek,pi)",
    )
    parser.add_argument(
        "--components",
        metavar="KEYS",
        default=None,
        help="comma-separated components (default: agents-md)",
    )
    parser.add_argument(
        "--all-detected",
        action="store_true",
        help="select every detected environment",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="accept defaults; never prompt",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the plan without touching the filesystem",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print the scanned environments and exit",
    )
    parser.add_argument(
        "--repo",
        metavar="PATH",
        help="repository to link from (default: the one containing this script)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="show per-link detail and resolved paths",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="disable ANSI colours",
    )
    return parser


# --------------------------------------------------------------------------
# Scan
# --------------------------------------------------------------------------
def print_table(theme: Theme, states: list[EnvState]) -> None:
    name_w = max(len(state.spec.name) for state in states)
    root_w = max(len(state.display_root) for state in states)
    print()
    print(
        "  "
        + theme.bold(pad("ENV", name_w))
        + "  "
        + theme.bold(pad("CONFIG DIR", root_w))
        + "  "
        + theme.bold(pad("BIN", 4))
        + theme.bold("STATE")
    )
    for state in states:
        label, kind = environments.summarize(state)
        marker = {"ok": theme.green, "warn": theme.yellow, "bad": theme.red}.get(
            kind, theme.dim
        )
        binary = theme.green(OK) if state.binary_path else theme.dim("-")
        print(
            "  "
            + pad(state.spec.name, name_w)
            + "  "
            + theme.dim(pad(state.display_root, root_w))
            + "  "
            + pad(binary, 4)
            + marker(label)
        )
    print()


# --------------------------------------------------------------------------
# Selection
# --------------------------------------------------------------------------
def env_choices(states: list[EnvState]) -> list[Choice]:
    choices = []
    for state in states:
        state_text, kind = environments.summarize(state)
        meta = state.display_root if state.dir_exists else state.display_root + " (new)"
        choices.append(
            Choice(
                key=state.spec.key,
                label=state.spec.name,
                meta=meta,
                state=state_text,
                state_kind=kind,
            )
        )
    return choices


def repo_label(args) -> str:
    return str(Path(args.repo).expanduser().resolve()) if args.repo else str(REPO_ROOT)


def choose_environments(
    args, theme: Theme, states: list[EnvState]
) -> list[EnvState]:
    by_key = {state.spec.key: state for state in states}

    if args.env:
        keys = [part.strip() for part in args.env.split(",") if part.strip()]
        unknown = [key for key in keys if key not in by_key]
        if unknown:
            raise UsageError(f"unknown environment(s): {', '.join(unknown)}")
        return [by_key[key] for key in keys]

    if args.yes or args.all_detected:
        chosen = [state for state in states if state.detected]
        if not chosen:
            raise UsageError("no agent environments detected; pass --env")
        return chosen

    detected = [state for state in states if state.detected]
    picked = pick(
        theme,
        "Select environments",
        env_choices(states),
        banner=f"AgentsEnv setup  {repo_label(args)}",
        subtitle=f"{len(detected)} detected",
        multi=True,
        preselected=[state.spec.key for state in detected],
    )
    if picked is None:
        raise KeyboardInterrupt
    return [by_key[key] for key in picked]


def choose_components(args, theme: Theme) -> list[str]:
    if args.components:
        keys = [part.strip() for part in args.components.split(",") if part.strip()]
        unknown = [key for key in keys if key not in installer.COMPONENTS]
        if unknown:
            raise UsageError(f"unknown component(s): {', '.join(unknown)}")
        return keys

    if args.yes or args.dry_run:
        return list(installer.DEFAULT_COMPONENTS)

    choices = [
        Choice(
            key=key,
            label=title,
            meta=detail,
            state="",
            state_kind="muted",
        )
        for key, (title, detail) in installer.COMPONENTS.items()
    ]
    picked = pick(
        theme,
        "Select what to install",
        choices,
        banner=f"AgentsEnv setup  {repo_label(args)}",
        multi=True,
        preselected=installer.DEFAULT_COMPONENTS,
    )
    if picked is None:
        raise KeyboardInterrupt
    return picked


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------
def print_plan(theme: Theme, links: list[installer.Link], verbose: bool) -> None:
    name_w = max((len(link.env.spec.name) for link in links), default=6)
    label_w = max((len(link.label) for link in links), default=6)
    print()
    print("  " + theme.bold("Plan"))
    changes = 0
    for link in links:
        if not link.needs_change:
            if verbose:
                print(
                    "    "
                    + theme.dim(
                        f"{pad(link.env.spec.name, name_w)}  {pad(link.label, label_w)}  "
                        "already linked"
                    )
                )
            continue
        changes += 1
        marker = theme.cyan("+") if link.op == "create" else theme.yellow("~")
        print(
            "    "
            + f"{marker} {pad(link.env.spec.name, name_w)}  {pad(link.label, label_w)}  "
            + f"{link.op:<7} {theme.dim(str(link.target))}"
        )
    if not changes:
        print("    " + theme.dim("nothing to change"))


def print_summary(
    theme: Theme,
    *,
    envs: list[EnvState],
    links: list[installer.Link],
    backups: int,
    failures: list[str],
    dry_run: bool,
) -> None:
    changed = [link for link in links if link.needs_change]
    print()
    if dry_run:
        title = "Dry run complete"
        body = [
            theme.cyan(f"→ {len(changed)} change(s) planned across {len(envs)} environment(s)"),
            theme.dim("No files were modified."),
            theme.dim("Re-run without --dry-run to apply."),
        ]
    elif failures:
        title = "Setup incomplete"
        problem_lines: list[str] = []
        for problem in failures:
            problem_lines.extend("  " + line for line in wrap(problem, 64))
        body = [
            theme.red(f"{FAIL} {len(failures)} problem(s) need attention"),
            *problem_lines,
            theme.dim("Re-run after fixing the errors above."),
        ]
    else:
        title = "Setup complete"
        body = [
            theme.green(
                f"{OK} {len(envs)} environment(s) configured"
                f" · {len(changed)} link(s) · {backups} backup(s)"
            ),
            theme.dim("Restart any running agent session to pick up the change."),
        ]
    print(box(theme, title, body))


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def run(args) -> int:
    repo = Path(args.repo).expanduser().resolve() if args.repo else REPO_ROOT
    theme: Theme = args.theme
    out = Output(theme, verbose=args.verbose)

    if not (repo / "AGENTS.md").is_file():
        out.error(f"no AGENTS.md found in {repo}")
        return EXIT_USAGE

    out.banner(repo)

    states: list[EnvState] = run_spinner(
        theme,
        "Scanning agent environments",
        lambda: environments.scan(repo),
        enabled=out.interactive,
    )

    detected = [state for state in states if state.detected]
    print(f"  {theme.green(OK)} Found {len(detected)} of {len(states)} agent environments")
    for state in states:
        out.detail(f"{state.spec.name}: {state.display_root}")

    if args.list:
        print_table(theme, states)
        return EXIT_OK

    chosen = choose_environments(args, theme, states)
    if not chosen:
        raise UsageError("no environments selected")
    print("  " + theme.green(OK) + " Environments  " + ", ".join(s.spec.name for s in chosen))

    components = choose_components(args, theme)
    if not components:
        raise UsageError("no components selected")
    titles = [installer.COMPONENTS[key][0] for key in components]
    print("  " + theme.green(OK) + " Components    " + ", ".join(titles))
    if "agents-md" in components and not (repo / "docs").is_dir():
        print(
            "  "
            + theme.yellow("!")
            + " AGENTS.md references docs/ but the repo has no docs/ directory; "
            + "only AGENTS.md will be linked"
        )

    links = installer.resolve(chosen, components, repo)
    print_plan(theme, links, out.verbose)

    if args.dry_run:
        print_summary(
            theme, envs=chosen, links=links, backups=0, failures=[], dry_run=True
        )
        return EXIT_OK

    changes = [link for link in links if link.needs_change]
    failures: list[str] = []
    backups = 0
    name_w = max(len(link.env.spec.name) for link in links)
    label_w = max(len(link.label) for link in links)

    if changes:
        print()
        print(
            "  "
            + theme.bold(
                f"Installing {len(changes)} link(s) into {len(chosen)} environment(s)"
            )
        )
        for link in links:
            if not link.needs_change:
                continue
            try:
                backup = installer.apply(link)
            except OSError as exc:
                failures.append(f"{link.env.spec.name}/{link.label}: {exc}")
                print(
                    "    "
                    + theme.red(FAIL)
                    + f" {pad(link.env.spec.name, name_w)}  {pad(link.label, label_w)}  "
                    + theme.red(str(exc))
                )
                continue
            note = "created" if link.op == "create" else "relinked"
            suffix = ""
            if backup is not None:
                backups += 1
                suffix = "  " + theme.dim(f"backup {backup.name}")
                out.detail(f"{link.target} -> {link.source} (backup {backup})")
            print(
                "    "
                + theme.green(OK)
                + f" {pad(link.env.spec.name, name_w)}  {pad(link.label, label_w)}  "
                + note
                + suffix
            )
    else:
        print()
        print("  " + theme.cyan("›") + " All selected environments are already linked")

    problems = installer.verify(chosen, components, repo)
    docs_exists = (repo / "docs").is_dir()
    print()
    print("  " + theme.bold(f"Verifying {len(chosen)} environment(s)"))
    for state in chosen:
        issues = problems.get(state.spec.key, [])
        linked_names = ", ".join(
            [state.spec.agent_file] + (["docs"] if docs_exists else [])
        )
        if issues:
            failures.extend(f"{state.spec.name}: {issue}" for issue in issues)
            print(
                "    "
                + theme.red(FAIL)
                + f" {pad(state.spec.name, name_w)}  "
                + theme.red("; ".join(issues))
            )
        else:
            print(
                "    "
                + theme.green(OK)
                + f" {pad(state.spec.name, name_w)}  "
                + theme.dim(linked_names)
            )

    print_summary(
        theme,
        envs=chosen,
        links=links,
        backups=backups,
        failures=failures,
        dry_run=False,
    )
    return EXIT_FAIL if failures else EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.theme = make_theme(args.no_color)

    try:
        return run(args)
    except KeyboardInterrupt:
        print("\n  Cancelled.")
        return EXIT_CANCEL
    except UsageError as exc:
        print(f"  {args.theme.red('✗')} {exc}")
        return EXIT_USAGE
    except TTYError as exc:
        print(f"  {args.theme.red('✗')} {exc}")
        print(
            "  "
            + args.theme.dim(
                "Pass --env KEY[,KEY] and --components to run non-interactively."
            )
        )
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
