# Change an implementation

Result — the required behaviour or design, verified at the affected boundary.
When needed: fix, create, refactor or stabilize an implementation.
The model sets the goal; the actual implementation checks feasibility and transition cost.

1. Establish the result, the owner and the applicable commitments. For a gap,
   [context](shared/context.md) helps; a known narrow edit starts with the owner.
   If the work will outlive the context — keep it in a [case](../cases/README.md) with a done criterion.
2. Before a local edit understand the cause and the target responsibility.
   Code boundaries are set by the [architecture](../standards/architecture.md); take a significant choice
   through [design](decision-design.md). Choose the minimal complete step.
   If you change content or presentation for the user, apply the criteria
   of [material](content.md) to the affected part; for any visible change, name the affected
   adjacent screens, terms and states and check them yourself.
   Compatibility and temporary duplication need a proven consumer, state
   or risk, and a removal condition.
3. Make the change at the owner of the contract, following its instructions; preserve other people's work.
   If splitting is permitted — assign areas and results; the lead checks compatibility.
4. Check the changed contract and the affected boundaries by the [verification method](shared/verification.md).
5. Update the related documents. A useful finding can be kept through [learning](shared/learning.md).
6. [Finalize](shared/finalize.md). Continue an assigned commit, integration and rollout
   through [delivery](delivery.md) in the chosen area.

| Work | Basis and check |
| --- | --- |
| Fix | The broken expectation and the cause; reproduction or sufficient evidence of the failure; the neighbouring contract is preserved |
| New capability | The consumer's useful path, significant failures and boundaries, agreed owners |
| Refactoring | The subject model and real difficulties, including preserved signals; the external contract is preserved, the difficulty is removed |
| Stabilization | A specific class of failures or a limit; the cause and the needed limit are checked under relevant conditions |

A similar episode does not prove a repeat of the cause. If reproduction is unavailable — name
the reason and the alternative proof; without them do not promise the failure is removed.
A test checks the contract, it does not mirror the implementation; keep the owner's mandatory checks.
