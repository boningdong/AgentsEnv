# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Validate the latest engineering exchange without changing ticket records."""

import argparse
import hashlib
import re
import sys
from pathlib import Path

import yaml

TEMPLATES = Path(__file__).resolve().parents[1] / "assets/templates"
PROPOSAL = "contract-proposal.md"
REVIEW = "contract-review.md"
HANDOFF = "implementation-handoff.yaml"
FINAL = "implementation-review.md"
VERDICTS = ("PASS", "FAIL", "BLOCKED")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path, template=False):
    raw = path.read_text()
    if path.suffix == ".md":
        start, raw, body = raw.split("---\n", 2)
        require(not start and body.strip(), f"{path}: expected YAML header and decision text")
        require(
            template or not re.search(r"^<[^>\n]+>$", body, re.MULTILINE),
            f"{path}: replace template text",
        )
    return yaml.safe_load(raw)


def match(value, shape, label):
    if isinstance(shape, dict):
        require(
            isinstance(value, dict) and value.keys() == shape.keys(),
            f"{label}: expected fields {', '.join(shape)}",
        )
        for key, child in shape.items():
            match(value[key], child, f"{label}.{key}")
    elif isinstance(shape, list):
        require(isinstance(value, list) and (value or not shape), f"{label}: invalid list")
        for item in value:
            match(item, shape[0] if shape else "<ID>", label)
    elif shape.startswith("<"):
        require(
            isinstance(value, str) and value.strip() and not value.strip().startswith("<"),
            f"{label}: supply a value",
        )
    else:
        require(value == shape, f"{label}: expected {shape}")


def check_ids(rows):
    ids = {row["id"] for row in rows}
    require(len(ids) == len(rows), "Duplicate check ID")
    return ids


def validate(task, gate):
    entries = {}
    for path in (task / "history").iterdir():
        found = re.fullmatch(r"(\d+)-(.+)", path.name)
        require(found, f"Unnumbered history entry: {path}")
        number = int(found[1])
        require(number not in entries, "Duplicate history number")
        entries[number] = (found[2], path)
    require(entries, "Empty history")
    records = {}
    for number in sorted(entries, reverse=True):
        kind, path = entries[number]
        if kind == "product-approval":
            break
        require(kind in (PROPOSAL, REVIEW, HANDOFF, FINAL), f"Unexpected entry: {path}")
        if kind == FINAL and HANDOFF in records:
            continue
        if kind not in records:
            records[kind] = path
        if kind == PROPOSAL:
            break
    require(PROPOSAL in records, "Missing current contract proposal")
    latest = entries[max(entries)][0]
    expected = {"code": REVIEW, "deliver": FINAL}.get(gate, latest)
    require(latest == expected, f"Latest entry must be {expected}")
    order = (PROPOSAL, REVIEW, HANDOFF, FINAL)
    chain = order[: order.index(latest) + 1]
    require(list(reversed(records)) == list(chain), "Missing or stale handoff in review chain")
    data = {}
    for kind in chain:
        shape = read(TEMPLATES / ("contract.md" if kind == PROPOSAL else kind), True)
        data[kind] = read(records[kind])
        match(data[kind], shape, kind)
    ids = check_ids(data[PROPOSAL]["checks"])
    if REVIEW in data:
        review = data[REVIEW]
        require(review["proposal"] == f"history/{records[PROPOSAL].name}", "Wrong proposal")
        proposal = records[PROPOSAL].read_bytes()
        require(review["sha256"] == hashlib.sha256(proposal).hexdigest(), "Stale proposal hash")
        require(review["decision"] in ("ACCEPT", "CHANGES_REQUESTED"), "Invalid decision")
        if gate == "code" or HANDOFF in data:
            require(review["decision"] == "ACCEPT", "Contract needs changes")
            require((task / "contract.md").read_bytes() == proposal, "Working contract changed")
    if HANDOFF in data:
        handoff = data[HANDOFF]
        require(handoff["review"] == f"history/{records[REVIEW].name}", "Wrong contract review")
        require(handoff["base"] == read(task / "review-state.yaml")["base"], "Wrong base")
        require(Path(handoff["checkout"]).resolve() == task.parents[1], "Wrong checkout")
    for kind in (HANDOFF, FINAL):
        if kind in data:
            rows = data[kind]["results"]
            require(check_ids(rows) == ids, f"{kind}: results must cover the contract exactly")
            require(all(row["result"] in VERDICTS for row in rows), "Invalid result")
    if FINAL in data:
        final = data[FINAL]
        require(final["handoff"] == f"history/{records[HANDOFF].name}", "Stale handoff")
        require(final["candidate"] == handoff["candidate"], "Wrong candidate")
        verdicts = (final["code_quality"], final["acceptance"])
        require(all(v in VERDICTS for v in verdicts), "Invalid verdict")
        if gate == "deliver" or verdicts == ("PASS", "PASS"):
            require(
                verdicts == ("PASS", "PASS")
                and not final["open_blockers"]
                and all(row["result"] == "PASS" for row in final["results"]),
                "Delivery requires passing evidence and no open blockers",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("--gate", choices=["record", "code", "deliver"], default="record")
    args = parser.parse_args()
    try:
        validate(args.task.resolve(), args.gate)
    except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
        sys.exit(f"Invalid handoff: {exc}")
    print(f"Validated {args.gate} records. Verify actual evidence and approvals separately.")
