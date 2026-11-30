# Investigate a state and perform an operation

Result — the established outcome of a request, a diagnosis or a chosen operation.
When needed: a request, a failure, a question about an environment's state or an assigned operation.
Commands and technical contracts are available from the owner through the [project](../project.md)
and the part's entry; there is no environments tool yet.

1. Establish the object, time, environment and question. Separate a person's words from a confirmed
   event; establish the identity of the case and the [scope of action](shared/authority.md).
2. Start by reading the state and the known evidence. Link the consumer's action
   to logs, metrics, receipts and the saved state. Similarity does not prove
   the same environment or subject; unavailable data limits the conclusion.
3. Compare causes and get a distinguishing observation. Close the unknown with
   [research](research.md), a significant choice — with [design](decision-design.md),
   a fix — with [engineering](engineering.md). An operational outcome and a systemic fix
   are different results.
4. If an outdated instruction can change the effect, read its
   accepted revision: `git fetch origin`, `git show origin/main:PATH`.
   Confirm separately the applicability of the instruction, the revision of the executed tool
   and the actual target environment: the workspace version and a fresh text do not prove it.
   On a mismatch get a compatible tool within authority or stop
   the dependent operation; keep working changes.
   For the chosen operation prepare the exact candidate, preconditions, impact,
   limit, confirmation and recovery; check the candidate by [verification](shared/verification.md),
   including the owner's dry run. If approval is needed — stop at preparation until it comes.
5. Perform the permitted action with the owner's command, keep the attempt and read
   the result back (read-back). Recover an unknown outcome through
   [authority and retry](shared/authority.md#unknown-outcome-and-retry).
6. Report what is established, done and unknown. Perform an assigned sending of a reply or
   a change of an external status through [delivery](delivery.md); then [finalize](shared/finalize.md).

A request can end with an explanation or a fix of the case without revising the architecture.

## Incident

If a user path is broken, there is one goal — restore it. The set of changes
is frozen: new features and process improvements come after. Record each action and its outcome
in the log of a [case](../cases/README.md). Determine status and completion
by the user metric. Authority and unknown outcome — by [authority](shared/authority.md).
