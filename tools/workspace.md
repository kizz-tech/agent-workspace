# Workspace commands

When needed: check the repository, find material, create a record, find the affected
parts or run their check.

Requires Python 3.11+ on macOS or Linux and Git. No packages need to be installed.
There is one entry — `./tools/workspace`, from the root; another root is set with `--workspace PATH`.
Output is JSON, except `search`; for it `--json` gives JSON.
Exit code 1 means `ok: false` or an error; `up` passes through the exit code of the command it ran.

```sh
./tools/workspace check
./tools/workspace drift
./tools/workspace doctor
./tools/workspace status
./tools/workspace search 'reason for the choice' --scope decisions
./tools/workspace run example verify
./tools/workspace changed
./tools/workspace verify
./tools/workspace verify --product example
./tools/workspace boundaries
./tools/workspace new decision delivery-method --title 'Delivery method'
```

## `workspace.json`

Schema — `workspace/v5`. Root: `name`, `prerequisites`, `checks`, `parts`, `products`, `environments`.
Part: `id`, `path` (only `projects/<id>`), `checks`, `consumers`, `prerequisites`; an optional
`verify` list sets the checks for the overall verification:

```json
{"id": "web", "path": "projects/web", "consumers": [],
 "checks": {"verify": {"argv": ["pnpm", "verify"], "effect": "local"}}}
```

A check is an `argv` array and `effect: local`. This is a trusted contract, not a sandbox: assess
its content when adding it.

A product is the unit of local launch and check; a part is the unit of build and deploy.
`products`: `id`, `parts` (each part in exactly one product) and an optional `up`
(`part` and `argv` relative to that part's folder).

## State

`check` — the `workspace.json` schema, local Markdown links and anchors, paths of a specific computer.
A link target is a workspace document or a file tracked by Git; a link into `work/`, `outputs/`,
`.local/` or outside is an error, because a clean clone does not have them. `check` does not check part code.

When present, the following files also appear in `agent_config.checked`. Any entry in
`agent_config.failures` makes `check` fail. These checks run locally without starting an agent or server.

- `.codex/config.toml` must parse as TOML. Each MCP server needs a nonempty `command` or `url`.
  Each named agent needs a `config_file` pointing to a regular file inside `.codex/`.
- `.claude/settings.json` and `.claude-plugin/marketplace.json` must be JSON objects.
  Each local plugin skill path in the marketplace must contain a regular `SKILL.md` inside the repository.

`drift` looks for changed evidence in `knowledge/*.md`, excluding the index `README.md`.
It is advisory and exits 0 even when it finds stale notes or history is unavailable.
Outside a Git repository, before the first commit or in a shallow clone, it reports
`available: false` and a reason. It runs separately from `check`.

Use note-relative Markdown links or backticked repository paths, optionally with a line number.
For example, write `Recheck: abc1234` followed by a path such as `tools/parts.py:20`.
The revision must have 7–40 lowercase hex digits including a letter. Without one, the baseline
is the last commit that touched the note. Only exact tracked paths count. Markdown files
are ignored except for decisions explicitly cited on a `Recheck:` line.

`checked_notes` counts notes with a baseline and at least one tracked citation. `stale`
lists changed and deleted paths by comparing file contents at the baseline and `HEAD`.
Reverted edits disappear from the report. Review the claim before changing it.
`unresolved` lists unknown revisions, notes without a baseline and read errors.
`uncommitted_changes_present` flags local edits, which are outside the Git comparison.

`doctor` — Python and the programs from `prerequisites` and the first `argv` element of checks.
It does not check versions, credentials or installed dependencies.

`status` — HEAD, branch, changes and the entry of each part (`AGENTS.md` or `README.md`).

## Checking parts

`changed [BASE]` — the parts affected by the change since `BASE`, and all their transitive consumers
along the `consumers` edges. Changes to the registry, CI and shared settings of SDKs, packages, ESLint
or Prettier select all parts. The list of shared files is kept in `tools/parts.py`.
By default `BASE` is `origin/main` if known, otherwise `HEAD`.
A folder in `projects/` without a record in `workspace.json` is an error.

`verify [BASE]` runs `verify` (or the `verify` list) for them in the part's folder, then `boundaries`.
`verify --product ID` checks all parts of a product. The failure of one check does not cancel the others.

`run OWNER CHECK` runs one declared check; `run workspace tools` — the `tools/tests` tests.

`boundaries` — a part's code and its build do not reach into another part: relative paths to a neighbour,
`COPY ../` and `context: ..`. Importing a package by name (`@example/ui`) does not break the boundary.
It does not look at the `tools`, `tests`, `docs`, `deploy` folders.

## Search and records

`search QUERY` searches literal text in the workspace, without regex; `projects/` is not included.
Absence of a result does not prove absence of an obligation.

`new case|knowledge|decision SLUG --title '…'` copies a template from `templates/`.
Existing files are not overwritten; a decision starts as a proposal.
