# Verify a result

Result — proof of the needed claim with its scope and limits.
When needed: a result, a fix or a state is claimed. The meaning of proof
is set by the [evidence standard](../../standards/evidence.md).

1. Name the claim and the significant error the check will detect.
   Choose the method by the output: reproduction, a test, reconciliation with a source, a scenario walkthrough,
   viewing, a measurement or runtime observation.
2. Establish the object, version, input and conditions. Reuse a valid earlier proof;
   on a new input, a gap, a failure or a need for freshness check again.
3. Perform the check within [authority](authority.md). Before an external effect or a request
   for approval of a candidate: if the owner has a dry run — run it on the exact candidate,
   access and a preview do not replace it; no dry run — name that as a limit of the proof.
4. On a mismatch fix the cause and recheck the affected boundary.
   Widen the check by the detected risk or gap.
5. Record the outcome, the object and the unverified part. First recover an unknown outcome
   of an operation by [authority](authority.md#unknown-outcome-and-retry).

`workspace check` checks documents, `doctor` — prerequisites,
`workspace run OWNER CHECK` — the owner's chosen check;
their coverage is described in the [reference](../../tools/workspace.md).
Complement link connectivity with a walkthrough of the reachable exit, the return of control and stopping.
