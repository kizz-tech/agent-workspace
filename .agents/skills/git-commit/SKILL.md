---
name: git-commit
description: Create or split commits by the actual diff, prepare a Conventional Commits message, or verify a squash delivery without mixing unrelated work.
---

# Commits

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) (`<type>[(scope)][!]: <short imperative summary in English>`, target <=72 chars, no trailing period). If the repository defines `standards/commits.md` or `processes/delivery.md`, follow those contracts.

For a commit: find the root of the needed repository, read the status, working diff, and staged diff, and add only your own files and hunks to the index. Write the message from the staged diff (add a short body for significant behavior/contract changes: former problem -> result -> reason), check the work in proportion to the change, commit without interactive modes, and read back the resulting commit. Report: hash, header, check, and what remains in the tree.

Split independent goals into separate commits. Do not capture someone else's unfinished work; if mixed work cannot be split safely — stop and say so. Without an explicit assignment do not amend, rebase, rewrite history, or push. The skill itself gives no right to commit or merge: that follows from the task.

For a final squash, write the message anew from the effective diff (`base..head`), check both directions (every claim is supported by the diff/checks, every significant change is named), and read the delivered commit after merging.
