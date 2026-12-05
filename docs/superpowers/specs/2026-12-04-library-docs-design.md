# Design: library-docs module (Context7) and claude.ai connectors off

## Context

The user asked for the Code module and set that **everything must come from almighty**. The work was split into two stages so it does not all happen at once:

- **Stage 3 (this one):**
  - a module for Context7, current documentation for libraries;
  - turning off, inside Claude Code, the connectors that come from the user's claude.ai account: Context7, Gmail, Drive and Claude Docs.
- **Stage 4 (next):** the `code` module with the 13 official LSP plugins, bash and the new list types. Its decisions are recorded at the end.

## User decisions

- **claude.ai connectors:** all of them are turned off in Claude Code. They keep working on claude.ai web. A future stage decides whether Gmail, Drive or Docs come back as modules.
- **Two modules:** Context7 is separate from the language servers, since it is useful beyond programming.
- **Context7 with a free account.**

## Findings (checked)

- **Sign-in without a key.** The Context7 plugin signs in through the browser: `/mcp` → `context7` → Authenticate (context7.com/docs/clients/claude-code). There is no API key to store, so no secret handling is needed. It is the same path as Exa.
- **Which plugin.** Anthropic's `context7@claude-plugins-official` and Context7's own plugin (`upstash/context7`) ship the same `.mcp.json`: HTTP to `https://mcp.context7.com/mcp?client=claude-code-plugin`, with no skill. We use Anthropic's, from the marketplace we already use.
- **Server instructions.** The Context7 server sends its own instructions ("call Context7 before writing code that uses a library"), so an almighty skill is only added if verification shows Claude does not use it.
- **Turning connectors off.** `disableClaudeAiConnectors: true` in `settings.json` turns all claude.ai connectors off; `true` in any source wins (code.claude.com/docs/en/mcp).

## Approaches considered

| # | Approach | Status |
|---|---|---|
| 1 | Turn all claude.ai connectors off in Claude Code; almighty installs Context7 | **Chosen by the user** |
| 2 | Keep the connectors; Context7 would appear twice | Rejected: not everything would come from almighty |

## Design

### 1. Module `modules/library-docs/`

- **`.claude-plugin/plugin.json`:** `{"name":"library-docs","description":"Current documentation for libraries, frameworks and APIs with Context7"}`, with no `version`.
- **`plugins`:** a comment line and `context7 anthropics/claude-plugins-official`.
- **No skill** (see Findings).
- **Marketplace entry:** `library-docs` at `./modules/library-docs`.

**Builder's call:** the name `library-docs` avoids clashing with the future Documents module (Docling, Typst), which will be named `documents`.

### 2. claude.ai connectors off

`claude/settings.json` gains `"disableClaudeAiConnectors": true`. The merge that `install` already does applies it, and every Update → Omarchy re-applies it.

### 3. README

"What it configures today" gains three things:
- the connectors line;
- the **library-docs** module, with the one-time sign-in (`/mcp` → `context7` → Authenticate, free Context7 account);
- a note that `claude plugin disable <module>@almighty` does not disable the external plugins a module installed.

## Tests

- **`tests/test-manifests`:**
  - `library-docs` validates, is listed at `./modules/library-docs`, and has no `version`;
  - every `modules/*/` with a `plugin.json` is listed in `marketplace.json` (a minor item deferred from stage 1).
- **`tests/test-install`:**
  - `context7@claude-plugins-official` and `library-docs@almighty` are installed and enabled;
  - `settings.json` has `.disableClaudeAiConnectors == true`;
  - the update run says `context7: already installed.` and `library-docs: already installed.`.

## Verification on the real machine

1. **Installed.** Both plugins are enabled, and `~/.claude/settings.json` has `disableClaudeAiConnectors: true`.
2. **Connectors off.** In a fresh session, the MCP tools whose names contain `context7`, `Gmail`, `Drive` or `Docs` are only `plugin_context7_*`, and none is `claude_ai_*`.
3. **Sign-in.** `/mcp` offers Authenticate for `context7`. If it does not, because the server also accepts anonymous use, decide with the user whether that is enough or the OAuth endpoint is needed.
4. **It works:**
   - asking Claude to use Context7 for the current signature of `trafilatura.extract` returns real data;
   - asking the same without naming Context7 shows whether Claude uses it on its own, which decides whether a skill is needed.
5. **Idempotence.** Running `install` again only reports `already installed` / `Already active`.

## Decided for stage 4 (the `code` module)

- **All 13 official LSP plugins**, each with its binary:
  - **pacman (9):** `pyright`, `typescript-language-server`, `gopls`, `lua-language-server`, `clang`, `rust-analyzer`, `ruby-lsp`, `bash-language-server`, `shellcheck`;
  - **mise**, the way Omarchy installs development environments, kept current by `omarchy update`:
    - Java;
    - `kotlin-lsp`, JetBrains' official binary;
    - Swift, the official toolchain;
    - .NET with `dotnet:csharp-ls`;
    - Node with `npm:intelephense` and `npm:@shopify/cli`;
  - **AUR:** only `jdtls`.
- **New list types:** `packages` (`omarchy pkg add`), `mise-tools`, and `aur-packages` (`omarchy pkg aur add`).
- **Bash:**
  - the LSP is declared in the `code` plugin (`bash-language-server`, for `.sh` and `.bash`, in the official format);
  - `tests/test-shellcheck` runs shellcheck over `install`, `update` and `tests/*`, which have no extension.
- **No real system packages in tests:** the test copy drops the real modules' system lists and uses an `edge` module with packages that are already present.
