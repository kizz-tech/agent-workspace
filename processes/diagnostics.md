# Find silent failures and regressions

Result — confirmed losses of a user outcome, their likely causes and the next step for each.
When needed: check whether users lose results while alerts and error trackers stay quiet,
or whether a release made things worse. Start a known request or a current incident with [operations](operations.md).

If only diagnostics are assigned, stay read-only within [authority](shared/authority.md): do not repeat
user operations, change data or settings, or enable alerts and scheduled checks.

## Find deviations

1. Establish the environment, running versions, time window and expected outcome.
   Account for delayed data. For a regression compare the periods before and after the actual rollout
   with a similar volume and mix of requests and equal time to complete.
2. For an overview walk the main user paths from entry to the delivered result, including background work
   and external dependencies. For one function check its path and shared dependencies.
   Go deeper where there is a risk, a mismatch or a gap that can hide harm.
3. Reconcile telemetry and logs with the owner of the outcome — the system that stores the final state.
   Check the reverse direction too: accepted work that has no result and no error event.

| Signal | What to check |
| --- | --- |
| Possible loss of money or data, or an auth breach | Investigate from the very first case. If harm continues, tell the owner and go to the [incident](operations.md#incident) route |
| A lost response or a reported error | Acceptance, saved state and availability to the user, matched by operation identity; closeness in time is not enough |
| A growing queue or latency | Wait time separately from execution time; the share completed on time among all accepted work; the age of the oldest item |
| Events disappeared or changed sharply | Source freshness, delivery, event version and filters, tested on a known operation |

## Check the cause and choose the action

1. Separate a confirmed failure from an expected refusal, a cancellation, a recovery and an unknown outcome.
   Join observations of one operation; never sum overlapping client and server counters.
2. Find the last confirmed stage and the first broken one. Compare with a successful attempt
   in the same conditions to [distinguish causes](research.md). Coincidence with a release does not prove causality.
3. Report the period, coverage and gaps. Put money, auth and data risks first, then rank by scale,
   severity and recurrence. For each finding separate confirmed harm from assumptions; name the grounds,
   owner, next step and check. With no deviations, limit the conclusion to the checked paths.
4. If a fix is assigned, continue with [engineering](engineering.md); for speed or peak load — with
   [optimization](optimization.md). After an assigned rollout [verify](shared/verification.md) the same user outcome.
