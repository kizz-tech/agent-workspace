# Speed up a user path and smooth peak load

Result — a measured improvement for the user with preserved behaviour and a known cost.
When needed: a user-visible path is slow, or load peaks create queues and failures.
Start a current incident with [operations](operations.md). If only an audit is assigned, stop at priorities
and a check plan. Implement by the [engineering](engineering.md) process within [authority](shared/authority.md).

## Find where time is lost

1. Trace the path end to end: from the user's action to the visible result, through every service,
   queue and dependency. Separate waiting from work and own latency from external latency.
   Find what coincides at the peak and who waits longest.
2. Recheck earlier conclusions with fresh measurements and separate confirmed causes from hypotheses
   by [research](research.md).
3. Rank bottlenecks by affected users, frequency, size of the loss and confidence in the cause.
   [Compare options](decision-design.md), including keeping the current behaviour: expected gain,
   who gets worse, resource cost, maintenance and reversibility.

## Measure before editing

1. Before editing pick both the benefit metric and the regression guardrails. For speed, use p50 and p95
   from action to result; for peak load — the peak, the age of the oldest item and the time to drain the queue.
   Guardrails include errors, timeouts, unfinished operations and resource use.
2. Set the minimum useful gain and the acceptable loss for each affected group.
3. Build an isolated environment with synthetic data and simulated external dependencies. Check its addresses
   before starting load: it must not reach production or paid services.
4. Measure the baseline at normal load and realistic peak load. Take the request mix and data sizes from
   production observations or name the model's assumptions. Limit duration and resources; confirm the load
   actually generated. If the target scale is unreachable, name the achieved one and the limit of the conclusion.

## Compare one change at a time

1. Change one thing per comparison series. Restore the same data, settings and load, alternate
   old and new runs, and separate cold starts from warm ones where it matters.
2. Compare accepted and completed operations, the benefit metric and the guardrails.
   Measure who wins and who loses, by how much and how often.
3. Keep a change only when behaviour holds, the gain exceeds the noise between runs and the minimum set
   above, and losses stay within the limit. Otherwise remove it. If peak load was not reproduced, mark it unverified.
4. Measure several kept changes together against the original version under mixed load.
   Never sum separate improvement percentages.

## Conclude

Report per path: what changed, before and after with units and load, side effects, what was kept and why.
Include failed attempts and the unverified; keep versions, commands and spread for a repeat; remove the test environment.

Fewer queries alone do not prove a faster user experience. Confirm a production effect only by measuring
in production after an assigned [delivery](delivery.md).
