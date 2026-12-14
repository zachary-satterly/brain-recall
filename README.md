# Brain Recall

Use Obsidian to remember what changed, what to do next, and where to find the evidence. Follow the steps below on your own or give them to an AI assistant.

## Daily routine

1. Open the project note. Read only `## Now` and the related task.
2. Do the work. Check the result.
3. Add one line to the daily note for each outcome. Include the source and any blocker.
4. Update the project status and the task list. Keep old evidence under `## History`.
5. At the end of the day, review decisions and update the index. Back up the vault separately.

If you cannot verify a fact, mark it as unknown. Keep private data out of shared notes.

```mermaid
flowchart TD
    A[You or your AI assistant] --> B[Read relevant notes]
    B --> C[Do the work]
    C --> D[Record the result]
    D --> E[Daily notes]
    E --> F[Daily review]
    F --> G[Projects]
    F --> H[Decisions]
    F --> I[Tasks]
    F --> J[Knowledge]
    G --> K[Update the index]
    H --> K
    I --> K
    J --> K
    K --> B
    M[Health check] -.-> F
    F --> L[Separate backup]
```

## Optional tools

Use Python 3.10 or later. Run these commands from the repository folder.

**Start a new vault.** Choose a folder that does not exist. Open it in Obsidian and read `HOME.md`.

```sh
python3 vault.py init "../My notes"
python3 vault.py audit "../My notes"
```

**Check an existing vault.** Replace the path with your vault folder. This check finds empty notes and possible link errors. It does not edit files.

```sh
python3 vault.py audit "/path/to/notes" --profile markdown
```

The starter layout also supports checks for old project summaries, missing daily notes and task errors. Use `--details` to locate problems. Keep that output private.

The tools run locally. You manage the daily review, index and backups.

[Example notes](example) · [Check options](CHECKS.md) · [Research](RESEARCH.md)

## Credit

Andrej Karpathy’s [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) inspired the use of linked notes, an index and a log. Brain Recall adds the daily routine, starter files, audit tools and tests.
