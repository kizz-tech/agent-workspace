# Code parts

Part code lives here, in the same Git as the workspace.
There are no submodules or nested Git. Links between parts are set by public contracts; location
does not make a part central. Read the part's entry (`AGENTS.md`) first, then choose its check.

| Part | Purpose | Entry |
| --- | --- | --- |
| `example` | A minimal example part: one function and its test; replace it with real code | [AGENTS.md](example/AGENTS.md) |

## Contracts

A neighbour is read only through its published contract.
Add a row when one part starts consuming another.

| Supplier | Consumer | Contract | Rule |
| --- | --- | --- | --- |

## Add a part

1. Create `projects/<id>` with `AGENTS.md`, a minimal skeleton and its own `verify` check.
2. Add the part to `workspace.json` with its check.
3. Record the person responsible in the [project](../project.md), the part and its contract — here.

Order — [new project](../processes/new-project.md), the part boundary — [structure](../standards/structure.md#workspace-and-projects).
