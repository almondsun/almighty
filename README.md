# almighty

Modular infrastructure that turns a computer running [Omarchy](https://omarchy.org) into a general-purpose AI workstation. With it, Claude Code uses the machine's resources and the state of the art to solve problems in any discipline.

Almighty is the only source of Claude Code's configuration. Everything Claude needs comes from this repository and is applied from here, with no manual tweaks.

## Installation

1. Install Omarchy.
2. Install Claude Code.
3. Clone the repo:
   ```bash
   git clone https://github.com/almondsun/almighty ~/.local/share/almighty
   ```
4. Run the installer:
   ```bash
   ~/.local/share/almighty/install
   ```

It can be run again at any time: it installs whatever is missing and re-applies almighty's configuration (passwordless sudo and the keys in `claude/settings.json`).

## What it configures today

- **Passwordless sudo**, with the official `omarchy sudo passwordless permanent` command.
- **Claude Code bypass mode.** It does not ask for permissions (`claude/settings.json`, merged into `~/.claude/settings.json` without overwriting it).
- **claude.ai connectors off in Claude Code** (`disableClaudeAiConnectors`). In terminal and IDE sessions, connectors from the claude.ai account (Gmail, Drive, Context7…) do not reach Claude Code, so its tools come from almighty instead. They keep working on claude.ai, and the desktop app and cloud sessions still receive them.
- **Claude Code plugins** listed in `claude/plugins`. For now only [superpowers](https://github.com/obra/superpowers), provisionally, as the method for building almighty.
- **Modules** from `modules/`. Each one is a Claude plugin inside the `almighty` marketplace (this repo), with optional lists of what it needs, one item per line: `packages` (Arch packages, `omarchy pkg add`), `aur-packages` (`omarchy pkg aur add`), `mise-tools` (`mise use --global`), `uv-tools` (Python tools) and `plugins` (external Claude plugins). A module may also have an executable `setup` script for a setting that is not an install; it runs on every `install`, even while the module is disabled, and a failing one is reported like any other item. If one item fails to install, the rest still install and the failures are listed at the end. Turn one on or off with `claude plugin enable|disable <module>@almighty`; this does not touch the external plugins the module installed. A module removed from the repo (or renamed) is uninstalled on the next `install` or update; its external plugins and tools stay. The clone that last ran `install` is the source: running it from another checkout installs that checkout's modules and uninstalls the ones it lacks.
  - **web:** search with [Exa](https://exa.ai) (official plugin; the first time you must sign in with a free Exa account: `/mcp` → `exa` → Authenticate) and the full text of pages with [Trafilatura](https://github.com/adbar/trafilatura).
  - **library:** current documentation for libraries, frameworks and APIs with [Context7](https://context7.com) (official plugin; the first time you must sign in with a free Context7 account: `/mcp` → `context7` → Authenticate).
  - **code:** language server diagnostics after every edit, and navigation by symbol, with the 13 official LSP plugins (C/C++, C#, Go, Java, Kotlin, Liquid, Lua, PHP, Python, Ruby, Rust, Swift, TypeScript/JavaScript) plus bash, each with its server binary. A server starts only when Claude first edits a file of its language (Liquid's also handles `.json`). The servers use the system's Node.js and .NET; no language runtime is made global with mise, so nothing else on the machine changes runtime. It downloads about 3 GB (Swift toolchain, Java runtime, Kotlin server). For Ruby it sets `GEM_HOME` to the system Ruby's user gem directory for the whole graphical session, in `~/.config/uwsm/env.d/30-almighty-code` (applied at the next login; not in SSH or TTY sessions). Like every almighty setting it is rewritten on each update, so removing the file only lasts until then. Another Ruby you install, for example with mise, inherits that `GEM_HOME` too: set its own in that project. Even so, Ruby gets no errors after edits: ruby-lsp only gives diagnostics when the editor asks for them, and Claude Code only takes the ones a server sends; symbols within a file do work. ruby-lsp installs its own gems with bundler, and the system gem directory is not writable. For Kotlin it installs Maven, which kotlin-lsp needs to import Maven projects; Kotlin and Liquid only report errors inside a project (Gradle or Maven, or a Shopify theme).
- **Omarchy update hook** in `~/.config/omarchy/hooks/post-update.d/almighty.hook`, installed with `omarchy hook install`, so **Update → Omarchy** also updates almighty.

## Updating

Almighty updates itself every time Omarchy does: **Update → Omarchy** in the Omarchy menu (or `omarchy update`) runs a `post-update` hook that pulls this repo and runs `install`. To update only almighty:

```bash
~/.local/share/almighty/update
```

Claude loads the modules straight from the clone, so changes arrive with the pull. Then `install` runs, so every update also re-applies almighty's configuration: a setting changed by hand that almighty owns comes back.

The update only follows `main`. If the clone is on another branch, or its `main` cannot fast-forward (local commits while the published one moved on), the update stops with a clear error, nothing is changed, and Omarchy's update carries on. Uncommitted changes that do not conflict are kept.

## Principles

| Principle | In practice |
|---|---|
| Evidence-based | Each tool is chosen after researching alternatives, with documentary, technical and functional evidence. |
| Upstream first | Official tools, native interfaces and procedures maintained by their own developers. No forks, patches or middlemen. |
| Local first, zero cost | Local processing; the only thing paid for is the Claude Code subscription. |
| Minimalism | Maximum capability with the least possible redundancy and complexity. |
| Modularity | Each component is independent and replaceable. |
| Installable | Works on any machine with Omarchy. |

**Almighty is used, not maintained.** Its own code is only glue: small, idempotent, readable scripts. No reconcilers, registries or state machines of its own; versions are managed by their owners (pacman, mise, uv, the Claude Code plugin system). If a module needs more than a few dozen lines of its own, the chosen tool is not the right one.
