# Join the work on the project

Result — a working copy, a running product and the participant's first task.

1. Get access to the repository named in the [project](../project.md) and clone it.
   All the code and the workspace are in it.
2. Install the programs from `prerequisites` in `workspace.json` and Python 3.11+;
   for GitHub work — `gh` with `gh auth login`. `./tools/workspace doctor` shows what is missing.
3. From the root run `./tools/workspace verify --product <id>` for the product from `workspace.json`.
   Run parts by their entries ([parts](../projects/README.md)).
4. Open the root in Claude Code or Codex: the agent starts with `AGENTS.md`, a part's entry is its `AGENTS.md`.
   Codex applies `.codex/config.toml` only in a trusted project: mark the folder as trusted
   on first launch, otherwise the isolation does not turn on ([configuration](../tools/agent-configuration.md)).
   Keep personal settings in the ignored `.local/` and `.claude/settings.local.json`.
5. Take a task from the board named in the [project](../project.md): assign yourself,
   move it to in progress. What we build — [knowledge](../knowledge/README.md), the current goal —
   [direction](../direction.md).
6. Deliver the change by [delivery](delivery.md#from-branch-to-main): a short branch, `./tools/workspace verify`, a PR.
