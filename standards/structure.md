# Placement and responsibility

When needed: material, a project or a tool is created, moved or split.

One meaning has one address of change. Other entries lead to it by links.

| Material | Owner |
| --- | --- |
| The current goal | `direction.md` |
| Subject, owners, environments and tools | `project.md` |
| Navigation | `AGENTS.md`, `processes/README.md` |
| The way to get a result | `processes/`; shared methods — `processes/shared/` |
| Contract of placement, text, evidence, principles and architecture | `standards/` |
| Subject understanding | `knowledge/<area>[-<claim>].md`; grounds without a case — `knowledge/sources/` |
| A significant accepted choice | `decisions/<slug>.md` |
| Work, its state, research, sources and observations | `cases/<slug>/README.md`, materials next to it |
| Workspace mechanics and their reference | `tools/`; entry — `AGENTS.md` and `project.md` |
| Code, its checks and documentation of the actual design | A part in `projects/<id>` |
| Record forms | `templates/` |
| Temporary and private | `work/`, `.local/` |
| Archives, exports, receipts and personal reports | `outputs/`; transferable understanding from them — in knowledge |

## Change boundary

An atom is an independently changeable responsibility: a file, a chapter or a section.
Split material if its pieces have a different reason to change, result, reader,
lifetime or access. A shared method has actual consumers.
A short answer and the details of one topic are updated together.

Levels unfold each other: entry (`AGENTS.md`) → route → process → shared method →
standard. A rule is formulated at its owner; at the place of application a condition and a link remain.
A process names the condition for calling a shared method and passes the needed context;
the algorithm belongs to the method. A change reconciles the owner with the real links
and tools. A historical version is marked historical. A short observation
needs only a section of a case or a topic; a second registry is not needed.

## Standard and documentation

A standard sets how to build: the contract, the default choice and the boundaries. Documentation
describes how it actually is: the actual design, commands, deviations
from the standard and their reasons. Documentation links to the standard and decisions, it does not
retell them; a standard does not describe the state of a specific project.
A deviation from the standard is a project decision or open work, not a retroactive edit
of the standard. The grounds of a standard's choice are a [decision](../decisions/README.md)
and research in a [case](../cases/README.md). The workspace's documentation is the `tools/` reference,
`README.md` is the landing page.

What builds, rolls out or checks code lives with the part; everything else — in `knowledge/`,
`decisions/`, `cases/`, `processes/`, `standards/`.

## Workspace and projects

The workspace and the code live in one Git.
The dependency points from the workspace to the parts: part code does not read `cases/`, `knowledge/`,
`decisions/`, `tools/`. A part is built from its own folder and reads a neighbour only through its contract;
`./tools/workspace boundaries` keeps this. Operations in environments with personal access
(deploy, tokens) live in `tools/`; they may read part code, but not the other way round.

A part's entry is `AGENTS.md`: purpose, launch and one check command. This command
is registered in `workspace.json` and runs through `./tools/workspace run ID verify`.
Parts are grouped into products (`products` in `workspace.json`):
a product is checked with `./tools/workspace verify --product ID`, and a product with a declared launch
is brought up locally with `./tools/workspace up ID`. Shared code of parts is only a declared library
`packages/<id>`; while there are no libraries, `boundaries` does not let shipped code and builds reach a neighbour.
The order of change is shared — [delivery](../processes/delivery.md#from-branch-to-main).

A clean clone has no `work/`, `outputs/` and dependencies. A document names such files with a path in code,
not a Markdown link; `check` rejects such links everywhere except `sources/`.
Tracked code can be linked with an ordinary link.

## Personal and shared

| Shared, in the workspace Git | Personal, outside Git |
| --- | --- |
| Texts, part code, `tools/`, `workspace.json` | `.local/`: access, tokens, logs, personal notes |
| `.claude/settings.json`, `.agents/skills/`, `.claude/skills/`, `.codex/config.toml`, `.codex/rules/` | `.claude/settings.local.json`, `~/.claude/`, other local data of `.codex/` |
| | `work/`, `outputs/`, part dependencies |

Shared is what is accepted into `main`, the order — [delivery](../processes/delivery.md#from-branch-to-main).
There are no personal branches and no personal version of shared texts; sensitive material stays outside Git, because
read access is to the whole repository at once.

A method keeps one owner; a project-specific difference sits next to its subject and links to the method.
Applicable constraints stay available at the owner of the action.

## Discovery

The tree gives an entry by subject, links — connections, search — additional grounds.
An applicable constraint is available directly from the topic, the route and the owner of the operation
before the dependent action. A zero search result does not prove absence of a constraint.
Accepted material is read from `origin/main` without merging with the working branch. The source and freshness
of the reading do not prove applicability to a local tool or target environment.

An index is derived from the texts, leads to the exact place and shows freshness and coverage.
A subfolder, a generator or semantic search are justified by the needed result and the cost of maintenance.
