# Design: module structure and the Web module

> **Update 2026-12-07:** a bake-off replaced Trafilatura with Parallel's `web_fetch` for reading and rewrote the `web` skill; Exa stays for search. See [the web and library design](2026-12-07-web-library-design.md).

## Context

Almighty (`almondsun/almighty`, cloned to `~/.local/share/almighty`) is the single source of Claude Code's configuration. Its first commit installs:
- the bypass;
- passwordless sudo (via `omarchy sudo passwordless permanent`);
- superpowers as the working method (first provisional; the user later chose to keep it in every session).

The state-of-the-art research produced a catalog of modules (at the end of this document). The user asked **not to do everything at once**: one module is built per stage, each with its own cycle of design, plan, build and verification, and with the user's approval before moving on to the next.

This first stage fixes **what a module looks like** and builds the first one, **Web**. The user chose Web: it is small, has the clearest evidence of beating the native option, and is used in almost every session.

### Agreed criteria

- **Purpose:** multiply as much as possible what Claude can do.
- **Selection:** the best proven upstream tool. Popularity is a signal; evidence is the filter. It is used *instead of* the native option, not in addition to it.
- **The native option competes too:** if a plain Claude Code feature is clearly better, no module is needed. This is the case, for example, with memory and deep research (the latter through the skill synced from the claude.ai account).
- **Cost:** zero apart from the Claude subscription.
- **Location:** local first, not local only. Free cloud services are fine.
- **README principles:** evidence, upstream first, minimalism, modularity, installable, and own code only as glue.

## Approaches considered for the module structure

| # | Approach | Status |
|---|---|---|
| 1 | One Claude plugin per module inside the repo's marketplace | **Chosen by the user** |
| 2 | Folders with lists and skills linked by hand | Rejected: enabling, disabling and cleaning up would require custom logic, which is the path of agents |
| 3 | A single plugin with everything | Rejected: it is all or nothing and breaks modularity and on-demand use |
| 4 | One repository per module | Rejected: the maintenance clashes with minimalism |

## Design

### Repo structure

```
almighty/
├── .claude-plugin/marketplace.json   # marketplace "almighty": lists the modules
├── install                           # already exists; gets extended
├── claude/                           # base (already exists): settings.json, plugins (superpowers)
└── modules/
    └── web/
        ├── .claude-plugin/plugin.json  # plugin "web": name + description, no version
        ├── skills/web/SKILL.md         # when to use Exa, Trafilatura or WebFetch
        ├── plugins                     # "exa claude-plugins-official" (same format as claude/plugins)
        └── uv-tools                    # "trafilatura"
```

### What a module is

A module is a Claude plugin with two optional lists next to it:
- `plugins`: external plugins it needs;
- `uv-tools`: Python tools.

Future list types (`packages` for pacman via `omarchy pkg add`, AUR) are added when a module needs them. Not now.

### Installation (`install`, extended)

Steps, in this order:
1. The current steps are kept: sudo, Claude settings and base plugins.
2. The clone is registered as a local marketplace with `claude plugin marketplace add <clone path>` (idempotent).
3. For each module in `modules/`:
   1. install the plugins from its `plugins` list, with the same logic that already exists for `claude/plugins`;
   2. install each tool in `uv-tools` with `uv tool install` if missing;
   3. install the module's own plugin (`<module>@almighty`) if missing.

The current plugin loop of `install` is reused, extracted into a function that reads any list.

### Updating

Updating is `git pull` followed by `install`:
- Since the marketplace is a local path, Claude loads almighty's plugins directly from the clone, so changes to the skills arrive with the `git pull`.
- `install` adds whatever is missing.

The **Update → Almighty** row of the Omarchy menu and the `post-update` hook are left for a later stage of their own.

### Web module

- **Exa:** the official plugin `exa@claude-plugins-official`. It uses the hosted server `https://mcp.exa.ai/mcp` and includes Exa's skills. (Correction: it is not keyless in Claude Code; it needs a sign-in with a free Exa account, `/mcp` → `exa` → Authenticate.) Evidence:
  - first on OpenBenchmarks (83);
  - beats native search on the Vals Web Search Index;
  - returns page content, not just titles.
- **Trafilatura:** `uv tool install trafilatura` (uv comes with Omarchy via pacman). Evidence: the best measured extraction (F1 0.955 versus about 0.79 for Firecrawl and Crawl4AI), local and browserless.
- **almighty's `web` skill:** short. It splits the work like this:
  - Exa for searching and researching;
  - `trafilatura -u URL` when the full text of a specific page is needed;
  - WebFetch for a quick question about a page;
  - `deep-research` for multi-source research.

  It also explains what to do if Exa reaches its free limit: fall back to WebSearch.

### What is not part of this stage

- the Omarchy menu;
- migrations;
- the mechanism for on-demand modules;
- the other modules in the catalog;
- security (bypass versus auto mode and sandbox).

### Documentation

Where the documents live:
- this design is saved in the repo as `docs/superpowers/specs/2026-12-04-modules-and-web-design.md`;
- the notes from the two research efforts go to `docs/research/`.

The implementation plan is written afterwards with `superpowers:writing-plans`.

## Verification

1. Run `install` twice: the second run changes nothing.
2. `claude plugin list --json` shows `exa@claude-plugins-official` and `web@almighty` as active, and `uv tool list` shows trafilatura.
3. In a new session:
   - a search with the Exa tool returns results (after the Exa sign-in);
   - `trafilatura -u <url>` returns the full text of an article;
   - the `web` skill appears in the skill list.
4. Repeat `install` with an empty `CLAUDE_CONFIG_DIR`: everything ends up installed from scratch.
5. `claude plugin disable web@almighty` and then `enable`: the module is switched off and on with the native commands.
6. Change a line of the skill in the clone and open a new session: the change shows up without reinstalling, which confirms that updating is `git pull`.
