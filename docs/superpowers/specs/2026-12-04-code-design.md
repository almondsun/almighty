# Design: `code` module (all official LSP plugins + bash)

## Context

This is the second half of the Code capability; the first, `library` (Context7), is live.

**Goal:** Claude gets diagnostics after every edit, and symbol navigation, in every language that has an official LSP plugin, plus bash.

**User decisions (stage 3 conversation):**
- all 13 official LSP plugins, each with its binary;
- binaries from pacman, mise and, as little as possible, the AUR;
- for bash: an LSP, shellcheck, and a shellcheck test for almighty's own scripts.

## Adjustments to those decisions (from research)

1. **Swift from the AUR (`swift-bin`), not mise.**
   - mise's docs say Arch has no Swift build: mise installs the Red Hat UBI build.
   - That build needs `libncurses.so.6` and other libraries Arch names differently, so it would need a symlink directory and `LD_LIBRARY_PATH` glue.
   - `swift-bin` (95 votes, current) is already adapted to Arch.
2. **No Java from mise.**
   - `jdtls` from the AUR depends on `java-runtime>=21`, which pacman installs.
   - `kotlin-lsp` is JetBrains' official distribution with its own launcher.
3. **Latent test leak.**
   - `test-install` moves `HOME` but leaves `XDG_*` pointing at the real directories, and mise follows `XDG_CONFIG_HOME`.
   - The test now moves all four `XDG_*` variables into its temp directory.

## Facts checked

- **Lazy start.** A language server starts the first time Claude edits a file of its language, so the heavy servers (Java, Kotlin, Swift, C#) cost no memory unless used.
- **Idempotence and updates:**
  - `omarchy pkg add` and `omarchy pkg aur add` skip installed packages;
  - `mise where <tool>` exits 0 when the tool is installed;
  - `omarchy update` updates pacman, AUR and mise.
- **PATH.** mise shims are on `PATH` through Omarchy's `env-bootstrap`.
- **Inline servers.** A plugin may declare `lspServers` inline in `plugin.json`; the required fields are `command` and `extensionToLanguage`.

## Design

### 1. Three new list types and one generic function in `install`

- **`install_each <list> <check> <install>`** handles one-column lists:
  - it skips blank lines and comments, and reads a last line that has no trailing newline;
  - for each item it prints `<x>: already installed.` or runs the installer.
- **`uv-tools`** moves to it, with no behaviour change.

| List | Check | Install |
|---|---|---|
| `packages` | `pacman -Q -- "$1"` | `omarchy pkg add "$1"` |
| `aur-packages` | `pacman -Q -- "$1"` | `omarchy pkg aur add "$1"` |
| `mise-tools` | `mise where "$1"` | `mise use --global "$1"` |
| `uv-tools` | `uv tool list` has `^$1 ` | `uv tool install "$1"` |

- **Order within a module:** `packages` → `aur-packages` → `mise-tools` → `uv-tools` → `plugins` → the module plugin.
  - Binaries come before the plugins that use them.
  - Inside `mise-tools`, a runtime comes before its tools.

### 2. Module `modules/code/`

- **`plugin.json`:**
  - `name` `code`, with no `version`;
  - `lspServers.bash`: `bash-language-server start` for `.sh` and `.bash`, with language id `shellscript`.
- **`plugins`:** the 13 official LSP plugins from `anthropics/claude-plugins-official`:
  `clangd-lsp`, `csharp-lsp`, `gopls-lsp`, `jdtls-lsp`, `kotlin-lsp`, `liquid-lsp`, `lua-lsp`, `php-lsp`, `pyright-lsp`, `ruby-lsp`, `rust-analyzer-lsp`, `swift-lsp`, `typescript-lsp`.
- **`packages`:** `pyright`, `typescript-language-server`, `gopls`, `lua-language-server`, `clang`, `rust-analyzer`, `ruby-lsp`, `bash-language-server`, `dotnet-sdk`, `npm`, `shellcheck`.
- **`aur-packages`:** `jdtls`, `swift-bin`.
- **`mise-tools`:** `kotlin-lsp`, `dotnet:csharp-ls@0.28.0`, `npm:intelephense`, `npm:@shopify/cli`.
  - **Changed after review:** no language runtime is made global with mise, since a global `dotnet` would shadow the system .NET 10 that Pinta needs. The servers run on pacman's `dotnet-sdk` and `npm`, and csharp-ls is pinned to 0.28.0, the last release on .NET 10. `test-manifests` forbids runtimes in any `mise-tools` list.

### 3. `tests/test-shellcheck`

- It runs shellcheck over `install`, `update` and `tests/*`, and fails if shellcheck is missing.
- Existing warnings are fixed.

## Tests

- **`test-manifests`:**
  - the generic loop already covers `code`;
  - the bash server is declared;
  - all 13 plugin names are listed.
- **`test-install`:**
  - **isolation:** `XDG_*` move into the temp directory;
  - **no system or heavy installs:** the copy drops the real modules' `packages`, `aur-packages` and `mise-tools`;
  - **`edge` module:**
    - `packages` has a comment, a blank line, and `bash` with no trailing newline;
    - `aur-packages` has `bash`, which is already installed, so the AUR is never called;
    - `mise-tools` has `jq`, actually installed into the temp mise;
  - **assertions:**
    - `mise where jq` succeeds;
    - the update run says `bash: already installed.` twice and `jq: already installed.`;
    - the 13 LSP plugins and `code@almighty` are enabled.

## Verification on the real machine

1. **Binaries.** All 14 server binaries are on `PATH` from the user's shell (fish), and each starts.
2. **Diagnostics.** For Python, TypeScript, C and bash, a fresh `claude -p` creates a file with an error and reports the server's diagnostics after the edit.
3. **Plugins.** The 13 LSP plugins and `code@almighty` are enabled.
4. **Idempotence.** A second `install` only reports `already installed` / `Already active`.
5. **Liquid.** It only gives diagnostics inside a Shopify theme, so only the `shopify` binary is checked.

## Verification result (2026-12-04)

- **Binaries.** All 14 servers and shellcheck are on PATH from fish. The 14 plugins load 14 LSP servers.
- **Diagnostics.** Fresh `claude -p` sessions received real diagnostics after writing a file with an error:
  - Pyright: `reportAssignmentType`;
  - TypeScript: `2322`;
  - clang: `undeclared_var_use`;
  - shellcheck: `SC2086` on `.sh`.
- **Scratchpad folders.** Claude Code does not start language servers for files in a session's scratchpad folder; the probe has to run in an ordinary directory.
- **No collateral change.** The system `node` and `dotnet` are unchanged. The global mise config only gained the four servers.
- **Idempotence.** A second `install` only reported `already installed`.

## Follow-up: Ruby, Kotlin and Liquid

- **Ruby.** ruby-lsp builds a composed bundle on first start, and bundler tried to write to `/usr/lib/ruby/gems` (`Bundler::PermissionError`).
  - `ruby-bundler` had already been added to `packages` on main; it was needed but not enough.
  - A new generic `modules/<m>/setup` script runs on every `install`. The code module's writes `export GEM_HOME=<Gem.user_dir>` to `~/.config/uwsm/env.d/30-almighty-code`, Omarchy's place for session-wide variables (Arch wiki, RubyGems).
  - **User decision:** user-wide, not limited to Claude.
  - **First approach, dropped after review:** `bundle config set --global path`. Bundler then stops seeing system gems, so existing bundles break, and `bundle clean` in one project deletes the others' gems. `GEM_HOME` keeps the system gems on `Gem.path`.
  - The file holds a literal path, because a shell error in `env.d` blocks the login. Every update recomputes it.
- **Kotlin.** kotlin-lsp only analyzes Gradle or Maven projects, and imports Maven ones by running `mvn`, so `maven` joins `packages`. Verified: a Maven project reported `INITIALIZER_TYPE_MISMATCH`.
- **Liquid.** It only works inside a Shopify theme. Verified with a theme that has `.theme-check.yml` and the standard folders: `LiquidHTMLSyntaxError` from theme-check.
- **Ruby, verified after the fix.**
  - ruby-lsp now starts: its composed bundle is satisfied from `GEM_HOME`, and `initialize` answers.
  - It still sends no diagnostics. ruby-lsp offers only pull diagnostics (`diagnosticProvider`), and Claude Code only consumes pushed `publishDiagnostics`. This is upstream: neither almighty nor ruby-lsp's configuration can change it.
  - `documentSymbol` works. Cross-file `goToDefinition` returned nothing in a short session, possibly because indexing had not finished.
