# Design: `code` module (language servers)

## Context

This is the second half of the Code capability; the first, `library` (Context7), is live.

**Goal:** Claude gets diagnostics after every edit, and symbol navigation, in the languages the user chose:
- Python, TypeScript/JavaScript, Go, PHP, Lua, C/C++, Java, Rust;
- plus bash.

**User decisions:**
- the official LSP plugin for each of those languages, each with its binary;
- binaries from pacman first, then mise, and the AUR only when there is no other source;
- for bash: an LSP, shellcheck, and a shellcheck test for almighty's own scripts.

## Facts checked

- **Lazy start.** A language server starts the first time Claude edits a file of its language, so the Java server costs no memory unless used.
- **Idempotence and updates:**
  - `omarchy pkg add` and `omarchy pkg aur add` skip installed packages;
  - `mise where <tool>` exits 0 when the tool is installed;
  - `omarchy update` updates pacman, AUR and mise.
- **PATH.** mise shims are on `PATH` through Omarchy's `env-bootstrap`.
- **Inline servers.** A plugin may declare `lspServers` inline in `plugin.json`; the required fields are `command` and `extensionToLanguage`.
- **Java.** `jdtls` exists only in the AUR. It depends on `java-runtime>=21`, which pacman installs.
- **System runtimes.** No language runtime is made global with mise: a global one would shadow the system's, which other programs on the machine depend on. The PHP server is installed with the system npm and runs on the system Node.js.

## Design

### 1. Four list types and one generic function in `install`

- **`install_each <list> <check> <install>`** handles one-column lists:
  - it skips blank lines and comments, and reads a last line that has no trailing newline;
  - for each item it prints `<x>: already installed.` or runs the installer;
  - a failed item is recorded and reported at the end, and install carries on.

| List | Check | Install |
|---|---|---|
| `packages` | `pacman -Q -- "$1"` | `omarchy pkg add "$1"` |
| `aur-packages` | `pacman -Q -- "$1"` | `omarchy pkg aur add "$1"` |
| `mise-tools` | installed and in the global config | `mise use --global "$1"` |
| `uv-tools` | `uv tool list` has `^$1 ` | `uv tool install "$1"` |

- **Order within a module:** `packages` → `aur-packages` → `mise-tools` → `uv-tools` → `plugins` → the module plugin. Binaries come before the plugins that use them.
- **Working directory.** `install` runs from `/`, so a project's untrusted `mise.toml` cannot break it.

### 2. Module `modules/code/`

- **`plugin.json`:**
  - `name` `code`, with no `version`;
  - `lspServers.bash`: `bash-language-server start` for `.sh` and `.bash`, with language id `shellscript`.
- **`plugins`:** from `anthropics/claude-plugins-official`: `clangd-lsp`, `gopls-lsp`, `jdtls-lsp`, `lua-lsp`, `php-lsp`, `pyright-lsp`, `rust-analyzer-lsp`, `typescript-lsp`.
- **`packages`:** `pyright`, `typescript-language-server`, `gopls`, `lua-language-server`, `clang`, `rust-analyzer`, `bash-language-server`, `npm`, `python` (jdtls's launcher is a Python script), `shellcheck`.
- **`aur-packages`:** `jdtls`.
- **`mise-tools`:** `npm:intelephense`.

### 3. `tests/test-shellcheck`

- It runs shellcheck over `install`, `update` and `tests/*`, and fails if shellcheck is missing.

## Tests

- **`test-manifests`:**
  - the generic loop covers `code`;
  - the bash server is declared;
  - exactly the 8 plugin names are listed;
  - no `mise-tools` list names a language runtime.
- **`test-install`:**
  - **isolation:** `XDG_*` move into the temp directory, and the test runs from it;
  - **no system or heavy installs:** the copy drops the real modules' `packages`, `aur-packages` and `mise-tools`;
  - **`edge` module:**
    - `packages` and `aur-packages` name `bash`, which is already installed;
    - `mise-tools` has `jq`, installed into the temp mise, and checked in its global config;
  - **`broken` module:** a missing tool is reported in `Failed:`, and the modules and steps after it still run;
  - **assertions:** the 8 LSP plugins and `code@almighty` are enabled.

## Verification on the real machine

1. **Binaries.** Every server binary is on `PATH` from the user's shell (fish).
2. **Diagnostics.** In a fresh `claude -p` session, in an ordinary directory (Claude Code starts no language server for files in a session's scratchpad folder), a file with an error gets the server's diagnostics after the edit. Verified:
   - Python: `reportAssignmentType`;
   - TypeScript: `2322`;
   - C: `undeclared_var_use`;
   - bash: `SC2086`;
   - Go: `IncompatibleAssign`;
   - Lua: `miss-exp`;
   - PHP: `P1001`;
   - Java and Rust: a type error each.
3. **Plugins.** The 8 LSP plugins and `code@almighty` are enabled.
4. **No collateral change.** The system `node` is unchanged.
5. **Idempotence.** A second `install` only reports `already installed`.

## Results and review (2026-12-05)

- **The usage data the languages were chosen on was wrong.**
  - It counted 52 PHP files that are saved Moodle pages under `~/sena`, and 84 Go files from a third-party clone (`career-ops`).
  - The user's own code is: tracked files of their repos (`~/uni/DynamicSystemsAndControl`, `~/uni/economy`, `~/self`, `~/self/projects/almondsun`, `~/self/projects/almondsun.github.io`, `~/src/folio`, `~/src/retrofetch`, `~/Work/dropshipping`), plus every file under `~/uni`, leaving out `career-ops`, `~/self/projects/templates`, virtual environments, `node_modules` and build folders. That count is TypeScript/TSX 103 files, Python 81, MATLAB 14, C 6, Lua 3, bash 2. There is no Go, PHP, Java or Rust. An independent recount with a slightly different scope (TS/TSX 153, Python 75) reached the same conclusion.
- **Decision with the corrected data:** the user keeps Go, PHP, Java and Rust. MATLAB gets nothing: it was one semester's coursework.
- **Real repositories.** On local clones of `retrofetch` (Python, no virtual environment) and `folio` (TypeScript), a `claude -p` session made a comment edit and then a deliberate type error.
  - Pyright and the TypeScript server reported only the deliberate error: `reportAssignmentType` and TS2322, plus TS6133 for the unused variable.
  - There was no unresolved-import noise and no error on the original code. The comment edit got no diagnostic.
