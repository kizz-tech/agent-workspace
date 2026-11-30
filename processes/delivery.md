# Hand over and deliver a result

Result — the chosen candidate with the needed recipient, in a confirmed state.
When needed: a commit, integration, handover, publication or environment change is assigned.

1. Establish the addressee, the candidate and the completion boundary. Take the rules of the channel, environment and check
   from the owner: for code — in the part's `AGENTS.md` and the [section below](#from-branch-to-main), otherwise through the [project](../project.md).
2. Finish the substantive work, including fixing an instruction that the change
   made wrong. Its handover is part of the permitted delivery of the current result.
   Pin the candidate — a revision, a digest or a list
   of files — and check exactly that ([verification](shared/verification.md), including the owner's dry run).
   The check failed — return to the owner's work: for code — [engineering](engineering.md).
3. If the delivery changes data or a contract with consumers, or its effect is irreversible —
   determine dependencies, compatibility, state preservation, observation, stopping
   and real recovery; do not promise a rollback for an irreversible effect. Ordinary delivery
   without data or contract changes does not need this step.
4. Perform the delivery within [authority](shared/authority.md). A needed approval applies
   to the unchanged verified candidate. On an unknown outcome — reconcile by
   [authority](shared/authority.md#unknown-outcome-and-retry).
5. Confirm the state with the recipient: revision, publication, availability or behaviour;
   a rollout — by the part's entry.
   If the result is only partly received by several owners — keep the completed part
   and the acceptable next step.
6. Complete the assigned follow-up: observation, a request, a release note or sending.
   [Finalization](shared/finalize.md) keeps the fact, the limits and the continuation.

Name the outcome by [evidence](../standards/evidence.md#verifiability); check the status of a PR or another
external object separately.

## From branch to main

Only this section sets the order of repository changes. Parts and their checks — `workspace.json`.
Direct push to `main`, rewriting its history and force push are forbidden.

1. From a fresh `main` create a short branch `<author>/<task>`: one task — one branch,
   it lives hours, not weeks. Parallel work — each in its own working copy (`git worktree add`).
2. Read the part's entry. Change your part; do not touch a neighbour's contract ([contracts](../projects/README.md#contracts)).
3. Run `./tools/workspace verify`: affected parts, their consumers and part boundaries;
   one part — `./tools/workspace run <id> verify`, documents — `./tools/workspace check`.
4. Create a PR: `gh pr create --base main` — what changed and why, what remains,
   a link to the task (`Closes #N`). Commits — by the [standard](../standards/commits.md).
5. Wait for green CI and merge with a squash merge: `gh pr merge N --squash`.

| What changes | Who merges |
| --- | --- |
| Part code, knowledge, cases | The author after green CI |
| Part contracts, `workspace.json`, CI, standards, processes, decisions | The owner after review |
