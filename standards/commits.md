# Commits and the final squash message

When needed: the agent records work, prepares a PR or integrates it through squash.
The contract applies to this repository's history; old published history is not rewritten.

## Message

Format — [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

```text
<type>[(scope)][!]: <short result in the imperative mood in English>

<what changed and why>

[BREAKING CHANGE: incompatibility and the consumer's transition]
[Refs: link to the task or PR]
```

`feat` — new behaviour; `fix` — a defect fix; `perf` — confirmed
performance work; `refactor` — a change of design that keeps
behaviour. `docs`, `test`, `build`, `ci`, `style`, `chore`, `revert` are chosen by
actual responsibility. A behaviour change is not hidden under `chore`/`refactor`.
Scope — an optional name of the subject area in lowercase without spaces. The header target is 72 characters,
the limit is 100, no period at the end. History gives a vocabulary, it does not cancel this contract.

One goal must allow independent review and rollback. Tests, fixtures and
the necessary documentation go with the goal; independent changes are split.
The number of files by itself does not determine the size of a goal.

A significant change of behaviour, contract or operation has a body:
the former problem/need → the result → the reason for the approach. A significant boundary,
migration, feature flag or limitation is stated if it affects the consumer.
For a small mechanical edit a header is enough. Empty template sections,
a list of files, a work log and a duplicating changelog are not required.

An incompatibility is marked both with `!` and with a `BREAKING CHANGE:` footer with the consequences and
the transition. Checks and their limits are recorded in the PR; in a commit — when they
explain a lasting decision. Authorship, tests, rollout and benefit are not invented.

## Squash check

The final message is written anew from the effective change **current base →
the result of merging base and head**, not by combining the branch's commit messages.
`base...head` and the list of PR commits may contain work already merged through squash.

Before the merge the agent checks two directions: every claim is supported by
changes/checks; every significant change is represented in the message.
It points to the supporting places and explicitly excluded old history. Mentioning
an area again is acceptable if the current diff changes it again and the message
explains exactly the new increment. Format and matching paths do not prove meaning.

The check is tied to the exact base, head, the final tree/diff and the text. A change of
any of them requires a new reconciliation. On merge, pass an explicit subject/body
and the head-match condition; afterwards read the actual parent, tree and message.
A mismatch is not called a successful check and is not fixed by rewriting history.
On merge set the final text explicitly and read the delivered commit.

After a squash a new task starts from a fresh `main`. A stacked branch
requires a separate check of the current increment; rebasing someone else's branch is not implied.

## For a release

The message keeps technical facts, the reason and the boundaries, so that the release author can
explain the benefit without guessing. Release facts are taken from the diff between the accepted
source and the accepted target revisions. The `feat` type, a merge and the commit text by
themselves do not prove a feature is available in an environment. Already accepted
changes are not released again; checks, infrastructure work and the user result are described
according to their real meaning.
