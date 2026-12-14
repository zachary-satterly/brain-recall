# Brain Recall

Use Obsidian to remember what changed, what to do next, and where to find the evidence. Follow the steps below on your own or give them to an AI assistant.

## Ask a question

The vault contains only what you save. A connector lets your assistant check a source such as email, a calendar or GitHub.

1. Read the relevant note first.
2. If the answer is missing or could have changed, check the source with permission.
3. Give the answer and the source date. If you cannot check, say what is unknown.
4. With permission, save only the useful change and a source link. Omit private details.

For example, use the project note for the meeting decision. Check the calendar for the next meeting time.

Brain Recall does not connect to accounts or import data. Your assistant needs separate access.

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
    B --> Q{Missing or out of date?}
    Q -->|Yes| S[Check a permitted source]
    X[Email, calendar or GitHub] -->|Connector| S
    S --> C[Answer or do the work]
    Q -->|No| C
    C -->|If approved| D[Record the result]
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
    S -->|Record scope| R[Source registry]
    R --> M[Health check]
    M -.-> F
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

**Check your sources.** List the sources you rely on in [SOURCES.md](example/SOURCES.md). Record each check in the daily note. See [how to check coverage](CHECKS.md#check-source-coverage).

```sh
python3 vault.py audit "../My notes" --health
```

This reports gaps in your records. It cannot test a live connection. Ask what changed, what is still open and what remains unknown. Check the answers against dated evidence.

The starter layout also supports checks for old project summaries, missing daily notes and task errors. Use `--details` to locate problems. Keep that output private.

The tools run locally. You manage the daily review, index and backups.

[Example notes](example) · [Check options](CHECKS.md) · [Research](RESEARCH.md)

## Credit

Andrej Karpathy’s [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) inspired the use of linked notes, an index and a log. Brain Recall adds the daily routine, starter files, audit tools and tests.
