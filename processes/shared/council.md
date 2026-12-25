# Run a council (tradeoff deliberation)

The canonical standalone protocol lives in [the `council` skill](../../.agents/skills/council/SKILL.md).
Read and follow it directly — this note defines only how it plugs into the rest of this workspace:

- **Input:** pass the decision context and options from [design](../decision-design.md).
- **Boundaries:** keep all participants read-only and within [authority](authority.md); never allow a delegated executor to spawn a nested council.
- **Output:** return the technical summary or Product/UX Decision Card to the calling route; implementation and [verification](verification.md) keep their own proof.
