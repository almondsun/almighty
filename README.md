# almighty

Modular infrastructure that turns a computer running [Omarchy](https://omarchy.org) into a general-purpose AI workstation. With it, Claude Code uses the machine's resources and the state of the art to solve problems in any discipline.

Everything almighty adds to Claude Code comes from this repository and is applied from here. Almighty merges its own keys into `~/.claude/settings.json` and leaves the others alone.

It does not manage:
- what Omarchy adds to Claude Code: among others `~/.claude/CLAUDE.md` (a link to `~/.agents/AGENTS.md`, shared by every coding agent), the `omarchy` skills, its theme and the herdr hook;
- the skills the claude.ai account syncs, other than the ones it turns off (below);
- the steps a module lists for the user, such as signing in to Exa and Context7.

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
- **Claude Code bypass mode.** It does not ask for permissions (`claude/settings.json`, merged into `~/.claude/settings.json` without overwriting it). Permission rules are appended to the user's own, never replace them; a rule almighty stops listing stays until the user removes it.
- **claude.ai connectors off in Claude Code** (`disableClaudeAiConnectors`). In terminal and IDE sessions, connectors from the claude.ai account (Gmail, Drive, Context7…) do not reach Claude Code, so its tools come from almighty instead. They keep working on claude.ai, and the desktop app and cloud sessions still receive them.
- **Synced Office skills off** (`skillOverrides`). The claude.ai account syncs its own copies of the Word, Excel, PowerPoint and PDF skills, plus `docs`, which writes documents to the cloud. They would compete with the official plugin the documents module installs, and Claude picks the synced copy, so `anthropic-skills:docx`, `pdf`, `pptx`, `xlsx` and `docs` are turned off.
- **Synced `deep-research` off** (`skillOverrides`). Claude started it on its own for research, at $27–38 and about 20 minutes a run, against $1.3–5.5 and 2–7 minutes researching directly with the web module ([measurements](docs/superpowers/specs/2026-12-07-web-library-design.md)). The bundled `/deep-research` command stays, for when you type it.
- **Parallel's search and feedback denied** (`permissions.deny` on `mcp__plugin_web_parallel__web_search` and `mcp__plugin_web_parallel__send_feedback`). Parallel's server tells Claude to search with it first; the user chose Exa for search, and feedback would send reports to Parallel. Native `WebSearch` and `WebFetch` stay as the fallback.
- **Claude Code plugins** listed in `claude/plugins`. For now only [superpowers](https://github.com/obra/superpowers) (from Anthropic's official marketplace), the working method, kept on in every session. Whether it helps or gets in the way on work that is not software is still to be observed.
- **Modules** from `modules/`. Each one is a Claude plugin inside the `almighty` marketplace (this repo), with optional lists of what it needs, one item per line: `packages` (Arch packages, `omarchy pkg add`; the missing ones go in one transaction), `aur-packages` (`omarchy pkg aur add`), `mise-tools` (`mise use --global`), `uv-tools` (Python tools, `<tool> [uv tool install options]`, for example `mineru>=4.0,<5 --python 3.12`), `npm-packages` (Node libraries, installed under `~/.local` and found by Node from any directory through `~/.node_modules`) and `plugins` (external Claude plugins). If one item fails to install, the rest still install and the failures are listed at the end. Turn one on or off with `claude plugin enable|disable <module>@almighty`; this does not touch the external plugins the module installed. A module removed from the repo (or renamed) is uninstalled on the next `install` or update; its external plugins and tools stay. The clone that last ran `install` is the source: running it from another checkout installs that checkout's modules and uninstalls the ones it lacks.
  - **web:** search with [Exa](https://exa.ai) (official plugin; the first time you must sign in with a free Exa account: `/mcp` → `exa` → Authenticate), and read pages, PDFs and spreadsheets with [Parallel](https://parallel.ai)'s `web_fetch` (its hosted MCP server, with no account or key; Parallel sees every URL read through it). Both were chosen in a bake-off on the user's own kind of questions: Exa ties native search in facts and is 2 to 3 times faster; Parallel read 86 of 90 facts on 15 real pages against 72 for `WebFetch`, which cannot read PDFs. A skill routes to them, also inside bigger tasks.
  - **library:** current documentation for libraries, frameworks and APIs with [Context7](https://context7.com) (official plugin; the first time you must sign in with a free Context7 account: `/mcp` → `context7` → Authenticate). In the bake-off Claude solved post-cutoff library tasks by reading the installed package, and rarely called Context7; it is kept by the user's decision.
  - **code:** language server diagnostics after every edit, and navigation by symbol, for Python, TypeScript/JavaScript, Go, PHP, Lua, C/C++, Java, Rust and bash: the official LSP plugins for each, plus bash-language-server with shellcheck, each with its server binary. A server starts only when Claude first edits a file of its language. The Node-based servers use the system's Node.js; no language runtime is made global with mise, so nothing else on the machine changes runtime. It downloads under 1 GB, mostly the Java JDK that jdtls needs.
  - **documents:** everything for documents, chosen by testing on real files.
    - **Reading PDFs:** native reading for short PDFs and handwriting; [MinerU](https://github.com/opendatalab/MinerU) for scans, formulas and long PDFs, in chunks of 20 pages, each limited to 4 GB of memory (MinerU's processing window is set to 4 in `claude/settings.json`, and it runs on the CPU: its own calibration may pick an integrated GPU, where it is about 2.4 times slower). Both settings, and the 4 GB limit, are tuned to the reference machine: 10 GB of RAM and an integrated AMD GPU. Its models, about 0.8 GB, download on first use. MinerU's licence asks for a commercial licence only above 100 million monthly users.
    - **Office:** Anthropic's official Word, Excel, PowerPoint and PDF skills (the `document-skills` plugin), with their Python and Node libraries.
    - **Writing:** full TeX Live, with every language, its documentation and biber, plus Typst. The texlab and tinymist language servers report errors after every edit.
    - **Conversion and tools:** pandoc, LibreOffice, OCRmyPDF with Tesseract in every language, qpdf, pdftk, Poppler, and fonts (CJK, URW base 35, and stand-ins for Calibri and Cambria).
    - **Size:** about 10 GB installed (about 5 GB to download), most of it TeX Live and its documentation, plus about 1 GB of Python tools and MinerU's models.
    - **pdfium:** the module builds the AUR's `libpdfium`. If another package provides it (`libpdfium-nojs`, `pdfium-binaries`), remove that one first: `python-pypdfium2` cannot read its version, and `install` counts it as installed.
    - **Python:** the skills run on the system Python, so `python` must be `/usr/bin/python`. A global Python from mise (Omarchy's Install → Development → Python) would hide the libraries.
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
| Evidence-based | Each tool is chosen against the alternatives, the native one included, with documentary, technical and functional evidence: tests on the user's own tasks must decide. `code` predates this rule. |
| Upstream first | Official tools, native interfaces and procedures maintained by their own developers. No forks, patches or middlemen. |
| Local first, zero cost | Local processing; the only thing paid for is the Claude Code subscription. |
| Minimalism | Maximum capability with the least possible redundancy and complexity. |
| Modularity | Each component is independent and replaceable. |
| Installable | Works on any machine with Omarchy. |

How a module is chosen and built, step by step: [docs/method.md](docs/method.md).

**Almighty is used, not maintained.** Its own code is only glue: small, idempotent, readable scripts. No reconcilers, registries or state machines of its own; versions are managed by their owners (pacman, mise, uv, the Claude Code plugin system). If a module needs more than a few dozen lines of its own, the chosen tool is not the right one.
