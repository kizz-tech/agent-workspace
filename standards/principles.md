# Principles

When needed: code, a process or material is created or changed and a boundary has to be chosen.
A principle sets a question before a change, not a mandatory stage of every task.

| Principle | Question and answer | Wrong application |
| --- | --- | --- |
| Single responsibility | Whose change will touch this part? A part has one reason to change | A file for every function or line of thought |
| Information hiding | What does the consumer need to know? Input, result and boundaries; mechanism and storage stay with the owner | Splitting modules by the order of steps |
| Dependency on a contract | What does the policy depend on? On its own contract, not on HTTP, ORM, SDK or a container | Forbidding all concrete dependencies, including stable ones |
| Substitutability | Does the new implementation keep the contract? Substitution does not change the expected behaviour | Treating matching signatures as full compatibility |
| Narrow interface | What does the client need? The interface follows its need, not the supplier's capabilities | An interface for every call without its own boundary |
| DRY | How many edits does one change of meaning require? Knowledge has one address | Merging similar text with different reasons to change |
| KISS | Is the whole simpler to understand, change and operate? Simplicity is not the number of lines | Merging different states for the sake of fewer fields |
| YAGNI | Is the capability needed now? Without a consumer it gets no mechanism | Postponing a necessary invariant or an irreversible risk |
| A record for the next work | Will it help later? A constraining choice — a [decision](../decisions/README.md), a transferable conclusion — [knowledge](../knowledge/README.md) | A record after every step without a next reader |

The first five rows are SOLID: they are useful where they isolate a real reason for change.
A new layer, interface, document or tool is justified by a consumer,
a responsibility or a proven risk, not by uniformity.

Code design is set by the [architecture](architecture.md); a new application starts
with a [new project](../processes/new-project.md), a significant choice — with [design](../processes/decision-design.md).
