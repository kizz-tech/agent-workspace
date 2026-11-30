---
name: git-commit
description: Create or split commits of this repository by the actual diff, prepare a message or check a squash delivery.
---

# Commits

The message contract is the [standard](../../../standards/commits.md). History gives the subject's vocabulary, but does not cancel it.

For a commit: find the root of the needed repository, read the status, the working and staged diff, add only your own files and hunks to the index. Write the message from the staged diff, check the work in proportion to the change, commit without interactive modes and read the resulting commit. Report: hash, header, check, what is left in the tree.

Split independent goals into separate commits. Do not capture someone else's unfinished work; if mixed work cannot be split safely — stop and say so. Without an assignment do not amend, rebase, rewrite history or push. The skill itself gives no right to commit or merge: that follows from the task.

For a final squash write the message anew from the effective diff against the current base, check both directions (every claim is supported, every significant change is named) and check the delivered commit. The order of PR handover is [delivery](../../../processes/delivery.md#from-branch-to-main).
