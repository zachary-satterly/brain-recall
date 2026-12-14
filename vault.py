"""Brain Recall. Start a Markdown vault or audit existing notes without changing them."""

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
import sources
import workflow

MARKER = ".vault-layout.json"
SKIP = {"node_modules", "__pycache__", "venv", "vendor"}
QUEUE = "tasks/NEXT_ACTIONS.md"


def starter(day):
    """Only record events that actually occurred during initialization."""
    return {
        "HOME.md": f"""# Home

Start with [[projects/Getting started]]. Keep the next action in
[[tasks/NEXT_ACTIONS]]. See [[daily/{day}]] for the first entry.

See [[SOURCES]] to track the sources you check.

## The daily habit

Write one line for each outcome that changes what you would do next.
Use a dated file in daily and a short tag such as `- [me] Sent the draft.`
Keep older evidence below the current summary. Update the verification
date only when you have checked a fact. A day off needs no invented entry.
""",
        "projects/Getting started.md": f"""# Getting started

## Now

- **Status:** The starter files were created.
- **Next:** Pick a real project and record the first useful outcome.
- **Last verified:** {day}
- **Evidence:** [[daily/{day}]]

## History

When you add another project, copy the Now heading and fields.
Use a fresh date and a real source. Move old summaries here.
""",
        QUEUE: """# Next actions

## Me

- [ ] Add a project note and link it from [[HOME]] ^first-project
""",
        f"daily/{day}.md": f"""# {day}

- [brain-recall] Created the starting notes and [[tasks/NEXT_ACTIONS]].
""",
        "SOURCES.md": sources.TEMPLATE,
        MARKER: json.dumps({"version": 1, "created": str(day)}) + "\n",
    }


def initialize(root, day, preview=False):
    if root.exists() or root.is_symlink():
        raise ValueError("Destination exists. Use audit or choose a new folder.")
    if not root.parent.is_dir():
        raise ValueError("Choose an existing parent directory.")
    files = starter(day)
    if preview:
        print("Would create a new folder with these files:")
        print(*files, sep="\n")
        return
    root.mkdir(mode=0o700)
    created = []
    try:
        for name, text in files.items():
            path = root / name
            if path.parent != root:
                path.parent.mkdir()
                created.append((path.parent, None))
            with path.open("x", encoding="utf-8") as out:
                created.append((path, text))
                out.write(text)
    except BaseException:
        # Leave partial or concurrently changed notes for inspection.
        for path, expected in reversed(created):
            try:
                if expected is None:
                    path.rmdir()
                elif (
                    not path.is_symlink()
                    and path.read_text(encoding="utf-8") == expected
                ):
                    path.unlink()
            except (OSError, UnicodeError):
                pass
        try:
            root.rmdir()
        except OSError:
            print(
                "Setup stopped. Inspect the incomplete folder before retrying.",
                file=sys.stderr,
            )
        raise
    print(
        "Created five notes and a layout marker. Open the folder in Obsidian and start at HOME.md."
    )


def links(text):
    """Recognize basic wiki links outside single-line code and fenced examples."""
    for line in workflow.prose(text):
        line = re.sub(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", "", line)
        for target in re.findall(r"(?<!\\)\[\[([^\[\]]+)\]\]", line):
            name = target.split("|")[0].split("#")[0].strip()
            if name and "://" not in name:
                yield name


def markdown(root, details):
    def fail(error):
        raise error

    paths = set()
    names = defaultdict(list)
    notes = []
    skipped = 0
    for base, dirs, files in os.walk(root, onerror=fail):
        folder = Path(base)
        keep = [
            d
            for d in dirs
            if not d.startswith(".") and d not in SKIP and not (folder / d).is_symlink()
        ]
        skipped += len(dirs) - len(keep)
        dirs[:] = sorted(keep)
        for name in sorted(files):
            path = folder / name
            if name.startswith(".") or path.is_symlink() or not path.is_file():
                skipped += 1
                continue
            rel = path.relative_to(root).as_posix()
            paths.add(rel)
            names[name].append(rel)
            if name.lower().endswith(".md"):
                notes.append(rel)
    if not notes:
        raise ValueError("No Markdown notes found in the visible folders.")
    findings = []
    empty = missing = ambiguous = 0
    for rel in notes:
        text = workflow.read(root, rel)
        if not text.strip():
            empty += 1
            findings.append([rel, "empty"])
        for target in links(text):
            candidates = set()
            for name in (target, target + ".md"):
                if "/" in target:
                    local = os.path.normpath(os.path.join(os.path.dirname(rel), name))
                    candidates.update({name, local} & paths)
                else:
                    candidates.update(names.get(name, []))
            if not candidates:
                missing += 1
                findings.append([rel, "unresolved", target])
            elif len(candidates) > 1:
                ambiguous += 1
                findings.append([rel, "ambiguous", target])
    report = {
        "notes": len(notes),
        "empty": empty,
        "unresolved": missing,
        "ambiguous": ambiguous,
        "skipped_entries": skipped,
    }
    if details:
        report["findings"] = sorted(findings)
    return report


def audit(args):
    if args.folder.is_symlink() or not args.folder.is_dir():
        raise ValueError("Choose a real directory containing notes.")
    root = args.folder.resolve()
    marker = root / MARKER
    profile = args.profile
    if profile == "auto":
        if marker.exists() or marker.is_symlink():
            profile = "both"
        elif (root / QUEUE).is_file() and all(
            (root / d).is_dir() for d in ("daily", "projects")
        ):
            profile = "workflow"
        else:
            profile = "markdown"
    result = {"profile": profile}
    review = False
    if profile in ("workflow", "both"):
        days = args.days or 14
        if marker.exists() or marker.is_symlink():
            data = json.loads(workflow.read(root, MARKER))
            if not isinstance(data, dict) or data.get("version") != 1:
                raise ValueError("Unsupported layout marker.")
            try:
                age = (args.today - date.fromisoformat(str(data.get("created")))).days
            except ValueError:
                raise ValueError("Invalid setup date in layout marker.") from None
            if not (root / "HOME.md").is_file() or (root / "HOME.md").is_symlink():
                raise ValueError("Starter HOME.md is missing or linked.")
            if age < 0:
                raise ValueError("Audit date precedes setup.")
            days = min(days, age + 1)
        w = workflow.inspect(
            root, args.today, days, args.max_chars, args.max_age, args.details
        )
        if args.previous_queue:
            before = workflow.read(Path.cwd(), args.previous_queue.absolute())
            w["queue_changed"] = not workflow.same_queue(
                before, workflow.read(root, QUEUE)
            )
        result["workflow"] = w
        review = any(
            w.get(key)
            for key in (
                "issues",
                "unstamped",
                "missing_daily",
                "open_after_closed",
                "duplicate_ids",
                "queue_changed",
            )
        )
    elif args.previous_queue or args.days is not None:
        raise ValueError(
            "Queue comparison and day windows require the workflow profile."
        )
    if profile in ("markdown", "both"):
        m = markdown(root, args.details)
        result["markdown"] = m
        review |= bool(m["empty"] or m["unresolved"] or m["ambiguous"])
    if args.health:
        coverage = sources.assess(root, args.today, args.details)
        result["sources"] = coverage
        review |= coverage["coverage"] != "current"
    result["review"] = review
    return result


def explain(result):
    print("Profile  " + result["profile"])
    print("Review needed" if result["review"] else "No findings in the selected checks")
    if "sources" in result:
        src = result["sources"]
        print(f"Recorded source checks  {src['coverage']} ({src['listed']} listed)")
        for status, count in sorted(src.get("counts", {}).items()):
            print(f"  {status}  {count}")
        for label, state in src.get("by_source", {}).items():
            print("  " + json.dumps(label, ensure_ascii=False) + "  " + state)
        if src["coverage"] != "current":
            print("Review SOURCES.md and the dated evidence. No accounts were queried.")
    if "markdown" in result:
        m = result["markdown"]
        print(
            f"Markdown  {m['notes']} notes, {m['empty']} empty, {m['unresolved']} unresolved links, "
            f"{m['ambiguous']} ambiguous links, {m['skipped_entries']} entries skipped"
        )
        if m["unresolved"] or m["ambiguous"]:
            print("Check the target spelling or use the full vault-relative note path.")
        for row in m.get("findings", []):
            print(
                "  " + " | ".join(json.dumps(item, ensure_ascii=False) for item in row)
            )
    if "workflow" in result:
        w = result["workflow"]
        print(f"Projects  {w['projects']} active")
        for key, count in w["issues"].items():
            print(f"  {key.replace('_', ' ')}  {count}")
        for name, issues in w.get("by_project", {}).items():
            print(
                "  " + json.dumps(name, ensure_ascii=False) + "  " + ", ".join(issues)
            )
        if w["issues"].get("stale"):
            print("Check the evidence before changing a verification date.")
        print(
            f"Tasks     {w['open']} open, {w['closed']} closed, {w['duplicate_ids']} duplicate IDs, "
            f"{w['open_after_closed']} open after completed"
        )
        if "queue_changed" in w:
            print(
                "Queue comparison  "
                + ("changed" if w["queue_changed"] else "preserved")
            )
        for key in ("missing_daily", "unstamped"):
            print(
                key.replace("_", " ").capitalize()
                + "  "
                + (", ".join(w[key]) or "none")
            )
    if result["review"] and not (
        "findings" in result.get("markdown", {})
        or "by_project" in result.get("workflow", {})
    ):
        print("Use --details locally to locate findings. Keep that output private.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create a new starter folder")
    init.add_argument("folder", type=Path)
    init.add_argument("--dry-run", action="store_true")
    check = commands.add_parser("audit", help="Read notes and report findings")
    check.add_argument("folder", type=Path)
    check.add_argument(
        "--profile", choices=["auto", "markdown", "workflow", "both"], default="auto"
    )
    check.add_argument("--today", type=date.fromisoformat, default=date.today())
    check.add_argument("--days", type=int)
    check.add_argument("--max-chars", type=int, default=1200)
    check.add_argument("--max-age", type=int, default=7)
    check.add_argument(
        "--details", action="store_true", help="Include private paths and targets"
    )
    check.add_argument(
        "--health",
        action="store_true",
        help="Include recorded source checks from SOURCES.md",
    )
    check.add_argument("--json", action="store_true")
    check.add_argument("--previous-queue", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            initialize(args.folder, date.today(), args.dry_run)
            return 0
        if (
            not 1 <= (14 if args.days is None else args.days) <= 366
            or args.max_chars < 1
            or args.max_age < 0
        ):
            parser.error("Invalid limits")
        result = audit(args)
    except (ValueError, OSError, RuntimeError, OverflowError) as error:
        message = (
            str(error)
            if type(error) is ValueError
            else "Cannot read or write the requested files."
        )
        print(message, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        explain(result)
    return int(result["review"])


if __name__ == "__main__":
    sys.exit(main())
