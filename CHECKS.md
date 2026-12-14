# Choose what to check

| Profile | Scope |
| --- | --- |
| `markdown` | Visible Markdown notes throughout a folder, regardless of layout |
| `workflow` | Direct project notes, dated daily files and the owner queue in the starter layout |
| `both` | Both sets of checks |

The default detects the starter marker and runs both checks. An unmarked folder with the queue and project and daily folders selects the workflow checks. Other folders get the Markdown checks. Use an explicit profile in automation.

- **Projects.** Use one `## Now` heading, a status and a verification date as in the example. Store history below a separate level-two heading. Defaults are 15 lines, 1,200 characters and seven days. Adjust with `--max-chars` and `--max-age`. Plain frontmatter statuses closed, archived and dormant and types archive, review and project-context are skipped.
- **Daily notes.** The default window covers 14 days through today, bounded by the starter date. Use `--days` and `--today` to change it. A top-level bullet like `- [me] Received seeds.` records an outcome.
- **Tasks.** Use level-two owner headings, top-level checkboxes and indented details. Put completed tasks last for each owner. Optional block IDs belong on the checkbox line. Compare a saved queue with the current one using `--previous-queue /path/to/before.md`. The comparison checks owner, checkbox, wording, nonblank indented details, count and open order. It ignores blank lines, subheadings and completed order.

Use `--json` for machine-readable results. Exit 0 means the selected checks found no issues. Exit 1 means review the findings. Exit 2 means setup or inspection could not complete. If a write is interrupted, inspect any partial folder before retrying.

## Limits and privacy

Brain Recall uses a line-based parser. It matches case-sensitive wiki links, including common aliases and embeds. It checks target files only. Heading and block anchors, standard Markdown links, full YAML, nested tasks, custom checkbox states and Obsidian's exact link resolution are outside its scope. Hidden entries, linked files and folders, node_modules, vendor, venv and `__pycache__` are skipped by the Markdown scan. Use trusted local folders and avoid concurrent edits.

Default reports expose counts and dates. Detailed reports can include private paths and link text. Keep them local. An audit cannot prove that notes are true, a job ran, or backups are recoverable. Use an independent backup before reorganizing.

## Development

Run `python3 -B -m unittest -v` from this folder. See [research and evaluation](RESEARCH.md) for evidence, limitations and questions to try on real projects.

## Check source coverage

Run `python3 vault.py audit "/path/to/notes" --health`. Add `--details` to see each source label. The check reads local records only. A current result applies only to the listed sources and the scope you recorded. It cannot prove that an account is still accessible or that you captured every change.

1. For an existing vault, copy [the table](example/SOURCES.md) to `SOURCES.md` at the vault root. Replace the example rows. Use short labels without account details.
2. Start with `unknown` and a dash for the date. Set **Max days** to the oldest acceptable check. Use 0 for today only.
3. After an authorized read, add a line such as `- [source] Deliveries — Checked the garden delivery log for Jan 5.` to `daily/2026-01-05.md`. Use the actual label, date and scope. Update the row to `checked` with the same date. Record a failed attempt as `failed` with the attempt date.
4. Check the findings. A missing or empty list needs setup. A stale check needs new evidence. An unconfirmed check has no matching daily entry. Correct future dates. A failed or unknown source leaves a gap.

Keep one row per source. Leave the table last. The two header lines must match the example. Use the same label in the daily note. Keep sensitive details out of both files.

## Test recall in one minute

Ask your assistant what changed, what is still open and what it cannot verify. Check each answer against a dated source. If sources disagree, keep both dates and flag the conflict. If a real change is missing, add the outcome with permission. A clean report cannot replace this test.
