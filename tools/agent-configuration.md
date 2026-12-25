# Agent environment entry

When needed: the entry instructions, permissions or the set of capabilities of Claude Code, Codex
or Gemini / Antigravity change.

Shared navigation is `AGENTS.md`; `CLAUDE.md` imports it through `@AGENTS.md`. Everything needed to work
on the project lies in the repository. In Codex and Claude Code anything extra is turned off by configuration,
not by a text asking not to use it; Antigravity has no such repository configuration.

| | Codex | Claude Code | Gemini / Antigravity |
| --- | --- | --- | --- |
| Policy | `.codex/config.toml` | `.claude/settings.json` | no repository file; permissions are in the participant's settings |
| Global skills | the whole catalog is hidden | the participant's personal skills remain | not limited by the repository |
| Workspace skills | `.agents/skills` | `.claude/skills` — a relative link to `.agents/skills` | `.agents/skills`, read natively |
| Memory outside the workspace | `memories = false` | `autoMemoryEnabled: false` | not limited by the repository |
| Account connections | `apps`, `plugins = false` | `disableClaudeAiConnectors` | not limited by the repository |

Codex applies `.codex/config.toml` only in a trusted project.
A new MCP server is added to both clients — `.codex/config.toml` and `.mcp.json` — with an exact version.
If the team uses Antigravity, add it to `.agents/mcp_config.json` too.

Antigravity reads `AGENTS.md` natively, and `GEMINI.md` if there is one; this workspace does not need a second file.
Its [documentation](https://antigravity.google/docs/customization-discovery) (checked in December 2026) describes no
repository file equivalent to `.codex/config.toml` or `.claude/settings.json`. The restrictions below therefore
do not apply there: each participant sets permissions in their own client.
This covers the Antigravity app and CLI. The older standalone Gemini CLI loads only `GEMINI.md` by default
and has its own `.gemini/settings.json`; this workspace does not configure it.

`.claude/settings.json` also asks before any `--execute` and denies reading access files.
This is not a sandbox: a tool reads its token itself.

`.claude-plugin/marketplace.json` lists the skills that Claude Code can install as plugins in other repositories.
Work inside this workspace does not need it. When a published skill is added, renamed or removed, update its path there.

Write a lasting conclusion into the workspace by the [process](../processes/shared/learning.md), not into personal memory.
Personal settings — in the ignored `.claude/settings.local.json` and the participant's client profiles.
