# Design and choose a solution

Result — a justified choice, its cost and the next complete step towards the target design.
Fits technical, product, organizational and creative choices.
A small reversible choice needs only a few sentences in the current work.

1. Establish the needed result, the recipient, the reason for change and the applicable constraints.
   Separate the requested means from the goal; do not lower a mandatory quality when comparing.
   Distinguish current and known near-term commitments from assumptions about the future.
   Compare preparing for an assumption with the cost of a late change; a clear boundary may be enough.
2. Build a working target model of the affected whole: concepts, responsibility, links,
   invariants and failures. Check feasibility and transition cost against the actual design.
   The model is sufficient when the next step does not create a wrong boundary.
3. Compare viable options, including keeping, simplifying or removing: useful
   outcome, clarity, maintenance, transition and reversibility.
   [Principles](../standards/principles.md) give questions; a sum of techniques does not prove the quality of the whole.
   For code apply the [architecture standard](../standards/architecture.md).
4. Find the unknown that can change the choice. Close it by reading the owner of the fact,
   [research](research.md), a bounded probe or a [council](shared/council.md).
   Check a significant risk with the strongest objection and a distinguishing failure scenario.
   If evidence changes concepts, a boundary or the original expectation — revise the model
   and the dependent choice. Name a change of requirements explicitly; keep current commitments.
   Hand a dispute about priority to the owner of the priority.
5. Record the choice, reason, strongest alternative, cost, uncertainty and revision condition.
   Make a long-term commitment a [decision](../decisions/README.md) with a basis for acceptance.
6. If the choice was called by another route — return the choice to it and finish here: implementation,
   verification and finalization are done by that route. Otherwise, if implementation is assigned, perform
   the permitted complete step by its route (code — [engineering](engineering.md))
   and [verification](shared/verification.md).
   An assignment to design does not by itself include implementation. A transitional construct needs
   a real consumer, a preserved contract and a removal condition; a probe — a limit and a stop condition.
7. Compare expected and actual; make a useful conclusion available to the [next work](shared/learning.md).
   Assess separately the quality of the choice given the information at the time, the fulfilment of the contract
   and the actual benefit: a lucky outcome does not justify a blind risk, a failure does not prove
   a reasonable choice wrong. [Finalize](shared/finalize.md).

Finish research for a choice when new plausible answers do not change the acceptable
next step and check; a probe — at a distinguishing observation, a limit or loss of connection
to the question. No acceptable option — refine the choice or name the obstacle; continue independent
work. Do not close work with a known violation of the result.
