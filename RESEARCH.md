# What makes a log useful?

The goal is to resume work without reconstructing an entire conversation. The checks below measure warning signs. They do not grade a person's productivity.

## Put the current answer first

[Liu et al., Lost in the Middle](https://arxiv.org/abs/2307.03172) found that model performance on retrieval tasks varied with where evidence appeared in long inputs. This motivates a short current section with dated evidence. The paper does not establish a universal character limit or measure human reading speed. The defaults here are editing budgets.

[LongMemEval](https://arxiv.org/abs/2410.10813) separates extraction, reasoning across sessions, time, updates and knowing when to abstain. A recent file modification can coexist with obsolete facts. Use the date of the underlying verification. When new evidence covers one item, say which one. Keep contradictions available for review.

Try these checks on the garden example before and after editing.

| Question | Supported answer | Failure |
| --- | --- | --- |
| Which delivery date should I use? | Jan 5, based on the daily receipt. | Returning the older Jan 8 estimate. |
| What is still open? | Check the bed after frost. | Ordering the seeds again. |
| Were the seeds planted? | Unknown. | Treating delivery as planting. |

For a real evaluation, prepare questions and evidence in advance. Compare the same questions on the old and revised notes. Count supported answers, unsupported claims, correct abstentions and time to locate evidence. Repeat on a later day. A shorter file alone is insufficient evidence of improvement.

## Keep identity through cleanup

[Obsidian links](https://obsidian.md/help/links) can target headings and blocks. A task can have a stable block ID and indented evidence. Counting checkboxes alone misses edits, owner changes and lost details. Test that moving a completed record is allowed and dropping its evidence fails. Keep a single editable queue.

[Tasks](https://community.obsidian.md/plugins/obsidian-tasks-plugin) already provides filtering and recurring tasks. [Linter](https://community.obsidian.md/plugins/obsidian-linter) covers Markdown formatting. Use them for those needs. The optional workflow profile adds a cross-file check of dated summaries, daily gaps and task preservation. Use the Markdown profile if the folder convention would add more work than the checks save.

## Separate capture from recovery

[Obsidian's backup guidance](https://obsidian.md/help/backup) explains why synchronization and local file recovery have limits. A backup test should restore a previous version to a separate directory, compare its bytes and leave the live notes untouched. [Git fsck](https://git-scm.com/docs/git-fsck) checks stored objects. It cannot tell whether all intended files were included. [Git update-ref](https://git-scm.com/docs/git-update-ref) can reject a change when the prior reference has moved.

Keep machine paths, backup credentials, real examples and private logs outside any shared distribution. An attached drive can still be lost or modified. Keep an independent offline copy where the stakes warrant it.
