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

## Verification depth

Choose the depth by the risk of the change and the owner's contract. When several rows apply,
combine their requirements. Check a stable candidate once; reuse proof only for the same input
and conditions. Do not count skipped or deferred checks as passed: name them in the outcome.

| Change | What to check |
| --- | --- |
| Operational change to a single record | Before writing — the record, its owner and the expected effect; after — read the result back |
| Text or a minor edit without data or contract impact | The meaning where it is used; the applicable test or lint |
| Ordinary code change | Tests of the affected behaviour; the part's full check once |
| Money, auth, migrations or a public contract | Everything for an ordinary change, plus independent review and a run in an isolated environment close to production |
| Production release | The changed scenario in production after the rollout, within [authority](authority.md) |

## Choosing and changing tests

Test the contract and a plausible regression that the existing checks would miss.
Take the expected result from the requirement, not from the implementation; place the test
at the boundary where the failure is visible. For a narrow reversible edit an existing check may be enough.

- If a narrow edit breaks many tests, compare the affected boundary with the former contract.
  Update an expectation only for an agreed change of behaviour.
- Before deleting or weakening a test, establish which failure it catches and what will catch it instead.
  Valid reasons are an obsolete contract, a duplicate or no useful protection.
- If in doubt whether a test protects anything, break the contract on purpose in a safe copy:
  the test must fail for the expected reason. If it still passes, fix it or prove it redundant.
- If a test is flaky or times out, find the cause. A green retry does not prove a fix.

## Independent code review

Get a review from someone who did not write the change before marking a PR ready. If an error can affect
money, auth, data, migrations, concurrency or a public contract, do it even outside a PR.
An executor that may not delegate hands the need for review to the lead.

1. Give the reviewer the requirement, constraints, exact candidate and a question about an invariant
   or a failure. Do not suggest the expected answer.
2. Accept a finding when it has a reproduction or proof of a contract violation with a consequence.
   If it cannot be run, trace the path through the code and name the limit. Check a hypothesis before acting on it.
3. Report the candidate, the question and the disposition of each finding: confirmed, rejected or unverified.
   With no findings, name the reviewed scope and its limit; this does not prove the absence of defects.
4. After a fix recheck the affected boundary. Repeat the whole review only for a new risk.
