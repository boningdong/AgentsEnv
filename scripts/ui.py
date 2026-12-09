"""Terminal UI primitives for the AgentsEnv setup tool.

A small, dependency-free layer over ANSI escape codes:

- Theme     : colour helpers that degrade to plain text.
- Output    : message helpers (info / success / warn / error / detail).
- run_spinner: a one-line spinner around a block of work.
- box       : a bordered summary panel.
- pick      : a full-screen, arrow-key multi/single select.

Everything degrades gracefully when stdout is not a TTY.
"""

from __future__ import annotations

import os
import re
import select
import shutil
import sys
import threading
import time
import tty
import termios
from dataclasses import dataclass
from typing import Callable, Iterable, Sequence

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
DIM = "\x1b[2m"

_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")

SPINNER = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

OK = "✓"
FAIL = "✗"
WARN = "!"
INFO = "›"
DOT = "·"


class TTYError(RuntimeError):
    """Raised when an interactive picker is requested without a TTY."""


class Cancelled(Exception):
    """Raised when the user aborts an interactive picker."""


# --------------------------------------------------------------------------
# Theme
# --------------------------------------------------------------------------
@dataclass
class Theme:
    color: bool = True

    def _wrap(self, code: str, text: str) -> str:
        return f"{code}{text}{RESET}" if self.color else text

    def bold(self, text: str) -> str:
        return self._wrap(BOLD, text)

    def dim(self, text: str) -> str:
        return self._wrap(DIM, text)

    def red(self, text: str) -> str:
        return self._wrap("\x1b[31m", text)

    def green(self, text: str) -> str:
        return self._wrap("\x1b[32m", text)

    def yellow(self, text: str) -> str:
        return self._wrap("\x1b[33m", text)

    def blue(self, text: str) -> str:
        return self._wrap("\x1b[34m", text)

    def magenta(self, text: str) -> str:
        return self._wrap("\x1b[35m", text)

    def cyan(self, text: str) -> str:
        return self._wrap("\x1b[36m", text)


def make_theme(no_color: bool = False, stream=None) -> Theme:
    stream = stream or sys.stdout
    if no_color or os.environ.get("NO_COLOR"):
        return Theme(color=False)
    return Theme(color=bool(getattr(stream, "isatty", lambda: False)()))


# --------------------------------------------------------------------------
# Width-aware text helpers
# --------------------------------------------------------------------------
def term_size() -> tuple[int, int]:
    return shutil.get_terminal_size((100, 24))


def visible_len(text: str) -> int:
    return len(_ANSI_RE.sub("", text))


def pad(text: str, width: int) -> str:
    return text + " " * max(0, width - visible_len(text))


def fit(text: str, width: int) -> str:
    """Truncate colour-aware text to ``width`` visible characters."""
    if width <= 0:
        return ""
    if visible_len(text) <= width:
        return text
    out: list[str] = []
    i = 0
    count = 0
    keep = max(1, width - 1)
    while i < len(text):
        match = _ANSI_RE.match(text, i)
        if match:
            out.append(match.group(0))
            i = match.end()
            continue
        if count >= keep:
            out.append("…")
            break
        out.append(text[i])
        i += 1
        count += 1
    if _ANSI_RE.search(text):
        out.append(RESET)
    return "".join(out)


def wrap(text: str, width: int) -> list[str]:
    """Word-wrap plain (uncoloured) text to ``width`` characters."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= width:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def rule(width: int | None = None) -> str:
    width = width or term_size()[0]
    return "─" * max(10, width - 4)


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------
class Output:
    """Structured console messages used outside the full-screen pickers."""

    def __init__(self, theme: Theme, verbose: bool = False):
        self.theme = theme
        self.verbose = verbose
        self.stream = sys.stdout

    @property
    def interactive(self) -> bool:
        return sys.stdin.isatty() and self.stream.isatty()

    def write(self, text: str = "") -> None:
        self.stream.write(text + "\n")
        self.stream.flush()

    def banner(self, repo) -> None:
        t = self.theme
        self.write()
        self.write("  " + t.bold("AgentsEnv setup") + "  " + t.dim(str(repo)))
        self.write()

    def success(self, message: str) -> None:
        self.write(f"  {self.theme.green(OK)} {message}")

    def info(self, message: str) -> None:
        self.write(f"  {self.theme.cyan(INFO)} {message}")

    def warn(self, message: str) -> None:
        self.write(f"  {self.theme.yellow(WARN)} {message}")

    def error(self, message: str) -> None:
        self.write(f"  {self.theme.red(FAIL)} {message}")

    def detail(self, message: str) -> None:
        if self.verbose:
            self.write("      " + self.theme.dim(f"{DOT} {message}"))

    def blank(self) -> None:
        self.write()


def run_spinner(
    theme: Theme,
    message: str,
    fn: Callable[[], object],
    enabled: bool = True,
) -> object:
    """Run ``fn`` while animating a single status line.

    The line is only drawn if the work takes longer than ~150 ms, so fast
    scans do not flash.
    """
    if not enabled:
        return fn()

    stop = threading.Event()
    started = time.monotonic()

    def spin() -> None:
        index = 0
        while not stop.wait(0.08):
            if time.monotonic() - started < 0.15:
                continue
            frame = theme.cyan(SPINNER[index % len(SPINNER)])
            sys.stdout.write(f"\r\x1b[2K  {frame} {message}")
            sys.stdout.flush()
            index += 1

    thread = threading.Thread(target=spin, daemon=True)
    thread.start()
    try:
        return fn()
    finally:
        stop.set()
        thread.join()
        if time.monotonic() - started >= 0.15:
            sys.stdout.write("\r\x1b[2K")
            sys.stdout.flush()


# --------------------------------------------------------------------------
# Summary box
# --------------------------------------------------------------------------
def box(theme: Theme, title: str, lines: Sequence[str]) -> str:
    """Render a bordered panel; caller prints the result."""
    title_w = visible_len(title)
    width = max([visible_len(line) for line in lines] + [title_w + 1, 40])
    width = min(width, max(30, term_size()[0] - 4))

    top = (
        theme.dim("┌─ ")
        + theme.bold(title)
        + " "
        + theme.dim("─" * max(1, width - title_w - 1))
        + theme.dim("┐")
    )
    body = [
        theme.dim("│ ")
        + pad(fit(line, width), width)
        + theme.dim(" │")
        for line in lines
    ]
    bottom = theme.dim("└" + "─" * (width + 2) + "┘")
    return "\n".join(["  " + top] + ["  " + line for line in body] + ["  " + bottom])


# --------------------------------------------------------------------------
# Picker
# --------------------------------------------------------------------------
STATE_STYLES = {
    "ok": (OK, "green"),
    "warn": (WARN, "yellow"),
    "bad": (FAIL, "red"),
    "info": (INFO, "cyan"),
    "muted": (DOT, "dim"),
}


@dataclass
class Choice:
    key: str
    label: str
    meta: str = ""
    state: str = ""
    state_kind: str = "muted"


def _read_key(fd: int, timeout: float | None = None) -> str | None:
    if timeout is not None:
        ready, _, _ = select.select([fd], [], [], timeout)
        if not ready:
            return None
    first = os.read(fd, 1)
    if not first:
        return "esc"
    if first == b"\x1b":
        sequence = first
        while True:
            ready, _, _ = select.select([fd], [], [], 0.01)
            if not ready:
                break
            chunk = os.read(fd, 1)
            if not chunk:
                break
            sequence += chunk
            if len(sequence) > 8:
                break
        if sequence == b"\x1b":
            return "esc"
        # Unknown sequences (mouse, focus events, ...) are ignored rather
        # than treated as a cancel.
        return {
            b"\x1b[A": "up",
            b"\x1b[B": "down",
            b"\x1bOA": "up",
            b"\x1bOB": "down",
            b"\x1b[H": "home",
            b"\x1b[F": "end",
            b"\x1b[1~": "home",
            b"\x1b[4~": "end",
            b"\x1b[5~": "pgup",
            b"\x1b[6~": "pgdn",
        }.get(sequence, "")
    if first in (b"\r", b"\n"):
        return "enter"
    if first == b" ":
        return "space"
    if first == b"\x03":
        raise KeyboardInterrupt
    try:
        return first.decode()
    except UnicodeDecodeError:
        return ""


def _state_markup(theme: Theme, choice: Choice) -> str:
    glyph, style = STATE_STYLES.get(choice.state_kind, STATE_STYLES["muted"])
    text = f"{glyph} {choice.state}" if choice.state else ""
    return getattr(theme, style)(text)


def _picker_frame(
    theme: Theme,
    banner: str,
    title: str,
    subtitle: str,
    choices: Sequence[Choice],
    selected: set[str],
    cursor: int,
    offset: int,
    multi: bool,
    error: str,
) -> list[str]:
    width, height = term_size()
    label_w = min(max((visible_len(c.label) for c in choices), default=0), 22)
    meta_w = min(max((visible_len(c.meta) for c in choices), default=0), 34)

    lines: list[str] = [""]
    if banner:
        lines.append("  " + theme.dim(banner))
        lines.append("")
    title_index = len(lines)
    lines.append("  " + theme.bold(title) + ("   " + theme.dim(subtitle) if subtitle else ""))
    lines.append("  " + theme.dim(rule(width)))
    lines.append("")

    room = max(3, height - len(lines) - 5)
    body_height = min(max(len(choices), 3), room)
    if len(choices) > body_height:
        lines[title_index] += theme.dim(f"  {cursor + 1}/{len(choices)}")

    visible = choices[offset : offset + body_height]
    for index, choice in enumerate(visible, start=offset):
        is_cursor = index == cursor
        is_selected = choice.key in selected
        cursor_cell = theme.magenta("❯") if is_cursor else " "
        if multi:
            box_cell = theme.green("◉") if is_selected else theme.dim("○")
        else:
            box_cell = theme.green("●") if is_selected else theme.dim("○")

        label = pad(choice.label, label_w)
        if is_cursor:
            label = theme.bold(label)

        cells = [f"  {cursor_cell} {box_cell} {label}"]
        if width >= 78:
            cells.append("  " + theme.dim(pad(choice.meta, meta_w)))
        if width >= 58:
            cells.append("  " + _state_markup(theme, choice))
        lines.append(fit("".join(cells).rstrip(), width))

    remaining = body_height - len(visible)
    lines.extend([""] * max(0, remaining))

    lines.append("  " + theme.dim(rule(width)))
    if error:
        lines.append("  " + theme.yellow(f"{WARN} {error}"))
    elif multi:
        lines.append(
            "  "
            + theme.dim("↑/↓ move   space toggle   a all   enter confirm   q quit")
        )
    else:
        lines.append("  " + theme.dim("↑/↓ move   enter select   q quit"))

    count = len(selected)
    if multi:
        lines.append("  " + theme.cyan(f"{count} selected"))
    return lines


def pick(
    theme: Theme,
    title: str,
    choices: Sequence[Choice],
    *,
    banner: str = "",
    subtitle: str = "",
    multi: bool = True,
    preselected: Iterable[str] = (),
    min_select: int = 1,
) -> list[str] | None:
    """Full-screen picker; returns selected keys, or None if cancelled."""
    if not choices:
        return []
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise TTYError("interactive selection needs a terminal")

    keys = [choice.key for choice in choices]
    selected = {key for key in preselected if key in keys}
    if not multi:
        selected = {keys[0]}

    cursor = 0
    for index, key in enumerate(keys):
        if key in selected:
            cursor = index
            break

    error = ""
    fd = sys.stdin.fileno()
    previous = termios.tcgetattr(fd)
    result: list[str] | None = None

    try:
        tty.setcbreak(fd)
        sys.stdout.write("\x1b[?1049h\x1b[?25l")
        sys.stdout.flush()

        _, height = term_size()
        page = max(1, height - 10)

        while True:
            offset = 0
            if len(choices) > page:
                offset = max(0, min(cursor - page // 2, len(choices) - page))

            frame = _picker_frame(
                theme, banner, title, subtitle, choices, selected, cursor, offset, multi, error
            )
            sys.stdout.write("\x1b[H" + "\n".join(frame) + "\x1b[J")
            sys.stdout.flush()

            key = _read_key(fd, 0.4)
            if key is None:
                continue
            error = ""

            if key in ("up", "k"):
                cursor = (cursor - 1) % len(choices)
            elif key in ("down", "j"):
                cursor = (cursor + 1) % len(choices)
            elif key == "home":
                cursor = 0
            elif key == "end":
                cursor = len(choices) - 1
            elif key == "pgup":
                cursor = max(0, cursor - page)
            elif key == "pgdn":
                cursor = min(len(choices) - 1, cursor + page)
            elif key == "space":
                if multi:
                    current = choices[cursor].key
                    selected.symmetric_difference_update({current})
                else:
                    result = [choices[cursor].key]
                    break
            elif key == "a" and multi:
                if len(selected) == len(choices):
                    selected.clear()
                else:
                    selected = set(keys)
            elif key == "enter":
                if len(selected) >= min_select:
                    result = [key for key in keys if key in selected]
                    break
                error = "Select at least one item."
            elif key in ("q", "esc"):
                result = None
                break
    finally:
        sys.stdout.write("\x1b[?25h\x1b[?1049l")
        sys.stdout.flush()
        termios.tcsetattr(fd, termios.TCSADRAIN, previous)

    return result
