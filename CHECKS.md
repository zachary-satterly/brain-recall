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
