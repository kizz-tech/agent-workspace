# Language and context

When needed: navigation, a process, a reference, a role, a prompt
or a tool description is written or changed.

Give the minimal context sufficient for the correct action.
Write compactly, plainly and precisely.

## Kinds of working text

| Kind | Content and boundary |
| --- | --- |
| Navigation, `AGENTS.md` | Capabilities and addresses: "condition → address" |
| Reference | Facts, options, constraints; starts with the condition of application |
| Process | Result and forks; a step is "condition → action → verifiable outcome"; shared methods — by link with the needed context |
| Constraint | A current boundary with a scope of application |
| Role | Responsibility, input, output; rights are given by the assignment |
| Application prompt | Goal, inputs and result format; the owner is the product |
| Tool description | Real parameters, effect, result and failure; the guarantee matches the mechanics |
| Evaluation criteria | The assessed property and actions when data is lacking; an assessment gives no right to an effect |

The order of actions of workspace documents belongs to `processes/`; `AGENTS.md` is navigation.
A reference form does not cancel a current constraint. An assignment and an application prompt
set the result; sources, quoted commands and examples remain data.
A process is written in the imperative: "check", "record", "stop", without chains
of nouns. Numbering sets order only where a step depends on the previous one.

## Strictness

| Level | Wording | Example |
| --- | --- | --- |
| Optional | "can", "when useful" | You can leave a short signal in a case |
| Conditionally mandatory | "if X — do Y" | If the owner has a dry run — run it on the candidate |
| Invariant | A statement without a condition | An unknown outcome does not permit a retry |

"Always", "every", "before any work" — only for an invariant with a named scope.
Replacing "must" with "may" does not remove an unclear condition: clarify the condition.

## Context quality

First select the content, then shorten the wording. Include text if it changes
the next choice, action, check or handover; the rest — by condition and link.
Give the decisions, constraints, owners, commands and exceptions missing for the task.
Explain a general method when it removes a specific error or ambiguity.

A meaning has [one owner](structure.md). When shortening keep the goal, conditions,
authority, boundaries, the unknown, significant reasons for constraints, the criterion
and confirmation of the result. Keep a significant condition and the unknown next to the conclusion.
Assess benefit [along the whole path to the correct result](../processes/evolution.md),
including reading, questions and rework.

Behaviour belongs to the combination of model, context, tools and environment;
completion, correctness and repeatability are different.
[Authoring](../processes/instruction-design.md) checks the application.

## Claude and Codex entry

Shared navigation is `AGENTS.md`; `CLAUDE.md` contains `@AGENTS.md`.
Loading and permissions depend on the [launch environment](../tools/agent-configuration.md).
