# Agent workspace

A template for a single Git repository in which a person sets tasks and AI coding agents
(Claude Code, Codex) do the work. The repository holds the product code together with what
the agent needs to work on it well: navigation, processes, standards, decisions, knowledge,
cases, record templates and a small CLI.

[README in Russian](README.ru.md)

## Who it is for

Developers and small teams who already work with coding agents and want the agent's context
to live in the repository — versioned, reviewed and shared — instead of in chat history,
personal memory or one long prompt.

## The idea

An agent starts every session without memory. What it knows about the project is what it can
read. So the repository is organised as the agent's working context: `AGENTS.md` is a short
map, and each kind of material has one owner — the current goal in `direction.md`, people and
environments in `project.md`, ways of working in `processes/`, shared contracts in `standards/`,
accepted choices in `decisions/`, lasting understanding of the subject in `knowledge/`, and work
that outlives one conversation in `cases/`. The agent reads only what the task needs and
follows links from there.

The texts are written for the agent: short, imperative, with conditions next to the rules.
They separate what is claimed from what is proven, an accepted decision from a proposal, and
an assigned action from one that still needs permission. A familiar small task stays small;
the routes are forks to use when needed, not mandatory stages.

Code lives in `projects/<id>` as parts of the same repository. `workspace.json` registers each
part with its check, and `./tools/workspace` checks the documents and links, finds the parts a
change affects, runs their checks and guards the boundaries between parts.

## Directory map

| Path | What it holds |
| --- | --- |
| `AGENTS.md` | The agent's entry: a map of addresses. `CLAUDE.md` imports it |
| `project.md` | Subject, participants, owners, environments, tools and access |
| `direction.md` | The current goal and the next complete step |
| `processes/` | Routes by result: engineering, research, decision design, delivery, operations and more; `shared/` holds common methods (context, authority, council, verification, finalization, learning) |
| `standards/` | Contracts: placement, language of instructions, evidence, principles, architecture, commits |
| `decisions/` | Accepted choices with scope, reason and the rejected alternative |
| `knowledge/` | Lasting subject understanding: one claim per note, hubs per area |
| `cases/` | Work that outlives one conversation: result, state, proof, next step |
| `templates/` | Forms for cases, knowledge, decisions, research, handoffs and others |
| `tools/` | The `workspace` CLI (Python 3.11+, no dependencies), its tests and reference |
| `projects/` | Code parts; here one minimal `example` part |
| `workspace.json` | Registry of parts, their checks and products |
| `.agents/skills/` | Workspace skills (`git-commit`, `council`); `.claude/skills` links to the same folder |
| `.claude/settings.json`, `.codex/config.toml` | What the agent may do and see in this repository |
| `work/`, `outputs/`, `.local/` | Temporary files, exports and personal data; kept out of Git |

## Two ways to use it

Skills say **how** to run a practice. The workspace holds **what is true** in your project across sessions (boundaries, decisions, failed attempts, checks). Start with a single skill in any existing repo, or adopt the full workspace when agents keep losing project context between sessions.

### Option 1 — Start with a skill (any existing repo)

The skills in `.agents/skills/` are self-contained and work outside the full workspace:

```sh
# Universal (Claude Code, Codex, Cursor, Antigravity via skills.sh)
npx skills add kizz-tech/agent-workspace --skill council

# Or install all skills from this repo
npx skills add kizz-tech/agent-workspace
```

In Claude Code, you can also install via the native plugin marketplace in one step:

```text
/plugin install council --marketplace kizz-tech/agent-workspace
# Or both skills together:
/plugin install agent-workspace-skills --marketplace kizz-tech/agent-workspace
```

### Option 2 — Full agent workspace

Requirements: Git and Python 3.11+ on macOS or Linux.

**New repository (greenfield):**

```sh
gh repo create my-workspace --template kizz-tech/agent-workspace --clone
# or: git clone https://github.com/kizz-tech/agent-workspace.git my-workspace
cd my-workspace
./tools/workspace doctor                  # prerequisites
./tools/workspace check                   # workspace.json, documents and links
./tools/workspace verify --product example
```

**Existing repository (brownfield):** keep your existing code layout; copy `AGENTS.md`, `CLAUDE.md`, `processes/`, `standards/`, `decisions/`, `knowledge/`, `cases/`, `.agents/skills/`, `tools/`, and `workspace.json` into your repo root, then register your existing code directory in `workspace.json` and `projects/README.md`.

Open the folder in Claude Code, Codex, or Antigravity. Claude Code reads `CLAUDE.md`, which imports
`AGENTS.md`; Codex reads `AGENTS.md` and applies `.codex/config.toml` once you mark the
project as trusted.

A first task can be the workspace itself, for example:

> Fill in project.md and direction.md for this project: <a few lines about it>.

or a change in code:

> Replace the example part with a small CLI that does <X>. Keep the checks passing.

## Adapting it to your project

1. Fill `project.md` and `direction.md` with real facts; leave unknown settings empty.
2. Replace `projects/example` with your code. Each part gets an `AGENTS.md` with purpose,
   launch and one check command, and an entry in `workspace.json` and `projects/README.md`.
   The order is in `processes/new-project.md`.
3. Set `prerequisites` in `workspace.json` to the programs your checks need.
4. Review `processes/delivery.md`: it assumes GitHub, short branches, PRs and squash merges.
   Change it if your flow differs.
5. Keep standards and processes that fit and edit the ones that do not; they are a starting
   point. `processes/instruction-design.md` describes how to change them.
6. As work goes, record decisions, knowledge and cases — `./tools/workspace new decision|knowledge|case`.

## Origin

Built and used by [kizz](https://kizz.me) on production projects.

## License

[MIT](LICENSE)
