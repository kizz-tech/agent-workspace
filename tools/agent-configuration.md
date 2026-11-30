# Agent environment entry

When needed: the entry instructions, permissions or the set of capabilities of Claude Code and Codex change.

Shared navigation is `AGENTS.md`; `CLAUDE.md` imports it through `@AGENTS.md`. Everything needed to work
on the project lies in the repository, and anything extra is turned off by configuration, not by a text asking not to use it.

| | Codex | Claude Code |
| --- | --- | --- |
| Policy | `.codex/config.toml` | `.claude/settings.json` |
| Global skills | the whole catalog is hidden | the participant's personal skills remain |
| Workspace skills | `.agents/skills` | `.claude/skills` — a relative link to `.agents/skills` |
| Memory outside the workspace | `memories = false` | `autoMemoryEnabled: false` |
| Account connections | `apps`, `plugins = false` | `disableClaudeAiConnectors` |

Codex applies `.codex/config.toml` only in a trusted project.
A new MCP server is added to both clients — `.codex/config.toml` and `.mcp.json` — with an exact version.

`.claude/settings.json` also asks before any `--execute` and denies reading access files.
This is not a sandbox: a tool reads its token itself.
Write a lasting conclusion into the workspace by the [process](../processes/shared/learning.md), not into personal memory.
Personal settings — in the ignored `.claude/settings.local.json` and the participant's client profiles.
