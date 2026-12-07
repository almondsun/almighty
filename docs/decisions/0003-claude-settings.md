---
status: accepted
date: 2026-12-07
---

# Claude Code settings that almighty owns

## Context and problem statement

Claude Code should act without friction. Every tool should come from almighty, without duplicates competing for Claude's choice. The user's own settings must survive.

## Decision outcome

`claude/settings.json` is merged into `~/.claude/settings.json` on every `install`:

| Key | Why |
|---|---|
| `permissions.defaultMode: bypassPermissions`, `skipDangerousModePermissionPrompt` | No permission prompts. Passwordless sudo (`omarchy sudo passwordless permanent`) goes with it. |
| `disableClaudeAiConnectors` | Connectors from the claude.ai account (Context7, Gmail, Drive…) would duplicate almighty's tools in Claude Code. They keep working on claude.ai. |
| `skillOverrides` for the synced `docx`, `pdf`, `pptx`, `xlsx` and `docs` | Claude picked the synced copies over the official `document-skills` plugin, and `docs` writes to the cloud ([0007](0007-documents.md)). |
| `skillOverrides` for the synced `deep-research` | Claude started it on its own for research, at several times the cost and time of researching directly ([0004](0004-web.md)). The bundled `/deep-research` stays, for when the user types it. |
| `permissions.deny` on Parallel's `web_search` and `send_feedback` | Parallel's server tells Claude to search with it. Exa was chosen for search, and feedback would send reports to Parallel ([0004](0004-web.md)). |
| `env.MINERU_*` | Safe MinerU defaults for any machine ([0007](0007-documents.md)). |

## Consequences

- **The merge.** It is jq's recursive `*`. Permission lists are appended to the user's own, without duplicates, rather than replaced. A rule that almighty stops listing stays until the user removes it.
- **Undocumented behaviour, checked in Claude Code 2.1.337:**
  - `skillOverrides` also turns off synced skills;
  - `permissions.deny` holds in bypass mode, and a denied MCP tool never reaches the session.
- **Risk accepted.** Bypass mode and passwordless sudo trade safety for flow. Anthropic recommends bypass mode only in isolated environments. Every update restores these keys, and the update itself runs code from this repo ([0002](0002-update-through-omarchy.md)).

## Confirmation

`tests/test-install` checks the merge against a user file with its own rules. A fresh session lists none of the turned-off skills or denied tools.
