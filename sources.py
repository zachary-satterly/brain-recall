"""Evaluate a small, manually maintained record of source checks."""

import re
from collections import Counter
from datetime import date

import workflow

HEADER = "| Source | Result | Checked | Max days |"
RULE = "| --- | --- | --- | --- |"
TEMPLATE = f"""# Source checks

List the sources you rely on. Use a short label. Do not include account details.
Use unknown until you check the source. Use failed if the last attempt failed.
Use checked only after you read the source and record the scope in that day's note.
In the daily note, write `- [source] Label — What you checked`. Match the label below.
Use YYYY-MM-DD for dates. Use a dash for an unknown date.
Max days is the oldest acceptable check. Use 0 for today only.

{HEADER}
{RULE}
"""


def assess(root, today, details=False):
    path = root / "SOURCES.md"
    if not path.exists() and not path.is_symlink():
        return {"coverage": "missing", "listed": 0}
    lines = workflow.read(root, "SOURCES.md").splitlines()
    if HEADER not in lines:
        raise ValueError("Missing source table.")
    table = [line.strip() for line in lines[lines.index(HEADER) :] if line.strip()]
    if any(not row.startswith("|") for row in table):
        raise ValueError("Keep only source rows below the table header.")
    if table[:2] != [HEADER, RULE]:
        raise ValueError("Use the four-column table in SOURCES.md.")
    counts = Counter()
    names = {}
    seen = set()
    evidence = {}
    for row in table[2:]:
        cells = [part.strip() for part in row[1:-1].split("|")]
        if not row.endswith("|") or len(cells) != 4:
            raise ValueError("Invalid row in SOURCES.md.")
        name, state, stamp, limit = cells
        if not name or name.casefold() in seen:
            raise ValueError("Missing or duplicate source label.")
        seen.add(name.casefold())
        if state not in {"checked", "unknown", "failed"}:
            raise ValueError("Invalid source result.")
        if not re.fullmatch(r"[0-9]{1,3}", limit):
            raise ValueError("Max days must be an integer from 0 to 999.")
        if state == "unknown":
            if stamp != "-":
                raise ValueError("Use a dash for an unknown date.")
        else:
            try:
                day = date.fromisoformat(stamp)
            except ValueError:
                raise ValueError("Invalid check date in SOURCES.md.") from None
            if stamp != day.isoformat():
                raise ValueError("Use YYYY-MM-DD in SOURCES.md.")
            age = (today - day).days
            if age < 0:
                state = "future"
            elif state == "checked":
                if age > int(limit):
                    state = "stale"
                else:
                    if stamp not in evidence:
                        note = f"daily/{stamp}.md"
                        evidence[stamp] = set()
                        if (root / note).exists():
                            for line in workflow.prose(workflow.read(root, note)):
                                label, sep, scope = line.partition(" — ")
                                if (
                                    sep
                                    and scope.strip()
                                    and label.startswith("- [source] ")
                                ):
                                    evidence[stamp].add(label[11:].strip().casefold())
                    if name.casefold() not in evidence[stamp]:
                        state = "unconfirmed"
        counts[state] += 1
        names[name] = state
    result = {"listed": len(names), "counts": dict(counts)}
    result["coverage"] = (
        "empty"
        if not names
        else "current"
        if counts["checked"] == len(names)
        else "review"
    )
    if details:
        result["by_source"] = names
    return result
