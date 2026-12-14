"""Read-only diagnostics for an opinionated subset of Obsidian Markdown."""

import re
from collections import Counter
from datetime import date, timedelta


def read(root, relative):
    path = root / relative
    if path.resolve() != path or not path.is_file():
        raise ValueError("Missing file or symlink")
    return path.read_text(encoding="utf-8")


def prose(text):
    """Yield lines outside fenced code examples."""
    fence = None
    for line in text.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if match:
            token = match[1]
            if not fence:
                fence = token
            elif token.startswith(fence) and not line[match.end() :].strip():
                fence = None
            continue
        if fence:
            continue
        yield line


def records(text):
    """A record includes all continuation lines. Preserve owner and open order."""
    owner = None
    result = []
    intro = False
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            intro = False
            owner = line[3:].strip()
            current = None
        elif line.startswith("### "):
            intro = True
            current = None
        elif intro and line[:1].isalpha() and not re.search(r"\[.\]", line):
            # A plain introduction belongs to the section, not the prior task.
            continue
        elif re.match(r"^- \[[ xX]\] ", line):
            if not owner:
                raise ValueError("Task without owner")
            intro = False
            current = [owner, line[3] == " ", [line]]
            result.append(current)
        elif line.strip() and line.startswith((" ", "\t")) and owner is not None:
            if re.match(r"\s+[-+*]\s+\[.\](?:\s|$)", line):
                raise ValueError(
                    "Nested checkboxes are unsupported. Use top-level tasks."
                )
            if current is None:
                raise ValueError("Orphan continuation")
            current[2].append(line)
        elif line.strip() and (owner is not None or re.match(r"\s*[-*+]\s+\[", line)):
            raise ValueError("Unsupported task syntax")
    if not result and not owner:
        raise ValueError("No task owner")
    return [(o, a, "\n".join(lines)) for o, a, lines in result]


def same_queue(before, after):
    a, b = records(before), records(after)
    return Counter(a) == Counter(b) and [x for x in a if x[1]] == [x for x in b if x[1]]


def inspect(root, today, days=14, max_chars=1200, max_age=7, details=False):
    root = root.resolve()
    for folder in ("daily", "projects", "tasks"):
        p = root / folder
        if not p.is_dir() or p.is_symlink():
            raise ValueError("Invalid vault layout")
    queue = records(read(root, "tasks/NEXT_ACTIONS.md"))
    ids = Counter()
    seen = set()
    mixed = 0
    for owner, active, body in queue:
        ids.update(re.findall(r"(?:^|\s)\^([\w-]+)(?=\s|$)", body.splitlines()[0]))
        if not active:
            seen.add(owner)
        elif owner in seen:
            mixed += 1
    missing = []
    counts = []
    unstamped = []
    for i in reversed(range(days)):
        day = str(today - timedelta(days=i))
        path = "daily/" + day + ".md"
        if not (root / path).exists():
            missing.append(day)
            continue
        t = "\n".join(prose(read(root, path)))
        counts.append(len(re.findall(r"(?m)^- \[(?![xX]\])[\w-]+\][ \t]+\S", t)))
        if not counts[-1]:
            unstamped.append(day)
    problems = Counter()
    by_project = {}

    def flag(issue):
        problems[issue] += 1
        if details:
            by_project.setdefault(p.stem, []).append(issue)

    total = 0
    for p in sorted((root / "projects").glob("*.md")):
        if p.name == "README.md":
            continue
        text = read(root, p.relative_to(root))
        meta = text.split("\n---", 1)[0] if text.startswith("---\n") else ""
        if re.search(
            r"(?m)^(?:status: *(?:archived|dormant|closed)|type: *(?:archive|review|project-context)) *$",
            meta,
        ):
            continue
        total += 1
        text = "\n".join(prose(text))
        parts = re.split(r"(?m)^## Now[ \t]*$", text)
        if len(parts) != 2:
            flag("missing_or_duplicate_now")
            continue
        block = re.split(r"(?m)^## ", parts[1], maxsplit=1)[0].strip()
        if len(block) > max_chars or len(block.splitlines()) > 15:
            flag("oversize")
        if not re.search(r"(?im)^[- *]*status\**:\**[ \t]*[^*\s]", block):
            flag("missing_status")
        dates = re.findall(
            r"(?im)^[- *]*last verified\**:\** *(\d{4}-\d\d-\d\d)(?![\w-])", block
        )
        try:
            if len(dates) != 1:
                raise ValueError
            age = (today - date.fromisoformat(dates[0])).days
            if age < 0 or age > max_age:
                flag("future" if age < 0 else "stale")
        except ValueError:
            flag("missing_or_invalid_date")
    if not total:
        problems["no_active_projects"] += 1
    return dict(
        **({"by_project": by_project} if details else {}),
        unstamped=unstamped,
        projects=total,
        issues=dict(problems),
        missing_daily=missing,
        peak_stamps=max(counts, default=0),
        open=sum(x[1] for x in queue),
        closed=sum(not x[1] for x in queue),
        open_after_closed=mixed,
        duplicate_ids=sum(n > 1 for n in ids.values()),
    )
