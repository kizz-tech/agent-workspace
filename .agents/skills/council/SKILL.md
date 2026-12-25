---
name: council
description: "Read-only tradeoff council (2+ independent loss lenses, preferably different model families) for architectural and product deliberation. Run proactively on foundational/costly-to-reverse choices where a meaning or guarantee changes (even with one visible option) or clear tradeoff forks in UX, product, or architecture; on product/UX choices with unset priority, deliver a Decision Card before coding instead of deciding for the user. Skip routine edits, compatible extensions, and peripheral code behind stable contracts."
---

# Council (tradeoff deliberation)

A council works with tradeoffs: independently surface what each option sacrifices, eliminate unacceptable losses, and choose consciously what you are willing to live with. When human rework, repeated clarifications, or later refactoring cost far more than extra model calls, a small read-only council pays for itself.

## When to run

Run on explicit request, or proactively in two cases:
1. **Foundational / costly-to-reverse choice (even if only one option is currently visible — participants search for a stronger alternative):** a **meaning or guarantee** changes and reversal is costly (domain or module boundaries, data ownership, invariants, shared contracts, external effects, security, money, agent rules, or major product bets); compatible extensions do not qualify.
2. **Clear tradeoff fork:** two viable options with distinct losses that a cheap check or source cannot separate, where getting it wrong risks costly reversal, repeated user clarifications, or substantial rework.

Skip routine edits, clear bugs, executing a settled plan, and peripheral implementation behind a stable contract (when behavior, failure/retry guarantees, and reversibility are preserved). State the trigger reason in one line.

## Decision contour: technical vs product/UX

- **Technical (backend, architecture, data, infra under settled product intent):** sharpens autonomous execution — the lead picks the coherent option within known priorities.
- **Product / user-facing (product logic, UX, UI, copy, feature boundaries — including any technical change altering visible user behavior or constraints):**
  - one participant explicitly checks **fit with the whole product** (which adjacent screen, flow, term, or state this breaks or duplicates);
  - execute directly requested changes and cases with an accepted precedent autonomously; if scenario meaning changes and owner priority is unset, bring a **Decision Card before coding**; if the fork is visual taste, hierarchy, or copy, prefer a **fast mock/prototype without integration**;
  - if owner priority is unset, do not decide for the human — bring a recommendation and one question on acceptable loss. Visual acceptance applies to visible changes.

## Protocol

1. **Neutral factual brief:** goal, constraints, current options, revision/SHA, and exact file paths (for UX, include adjacent screens, entry points, terms, and edge states). Permit targeted verification of raw source files and explicitly invite participants to challenge the framing itself.
2. **Lenses, roster & limits:** default **2 independent read-only participants, 1 round**. Assign every participant a **distinct loss axis (lens)** tailored to the fork — it specifies *which loss to search for first*, not *which side to defend* ("no real difference on my axis" and agreeing on the same option are valid outcomes). Default pairs (not a closed list):
   - *architecture / technical:* (a) boundaries, invariants, and guarantees vs (b) full cost of implementation, verification, migration, and the next change;
   - *product / UX:* (a) user goal and primary flow vs (b) fit with the whole product and simplification.
   Prefer different model families when your client supports cross-provider delegation to reduce shared blind spots; with a single model family, run the exact same protocol. Add a 3rd participant for a separate risk axis; 4 rarely on systemic irreversible choices. No edits, no further delegation, stay within granted permissions. A delegated executor does not launch a council itself — it returns the fork to the lead. If a participant fails, report the incomplete council — never present one pass as a council.
3. **Participant contract (`<=250 words`, parallel before exchange):**
   - position + **conscious sacrifice** (what we live with);
   - rejected option + **main risk or acceptable-loss boundary**;
   - **what the brief, framing, or assigned axes missed** (or "nothing");
   - **refutation condition** (what would overturn this position).
4. **Compare & optional Round 2:** if Round 1 is unanimous across opposing lenses, check whether both relied on the same unverified premise. Open one short targeted second round (dropping model labels) only on an objection that could change the choice. Resolve facts with evidence, priorities with their owner; no voting, averaging, or Frankenstein compromises. Explicitly name which surfaced loss confirmed or changed the decision.
5. **Two output formats:**
   - **Technical (4 lines):** roster, choice, conscious sacrifice, rejected losses & open risks (keep a full objection log only for heavy choices or ADRs).
   - **Product / UX (Decision Card <=1 screen):** (1) lead recommendation + 1 question on acceptable loss; (2) 2–3 clean options (*user-visible effect* / *conscious sacrifice* / *platform impact*); (3) rejected losses. Debate details on request.
6. Return the conclusion to the main work; implementation and verification keep their own proof.
