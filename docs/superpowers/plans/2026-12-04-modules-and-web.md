# Module structure and the Web module: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the repo a Claude marketplace with one plugin per module, and make `install` install the first module, Web (Exa + Trafilatura + the `web` skill).

**Architecture:**
- The repo is registered as a local marketplace named `almighty`.
- Each `modules/<name>/` folder is a plugin. It can have two text lists next to it:
  - `plugins`: external plugins, one line `<plugin> <marketplace owner/repo>`;
  - `uv-tools`: Python tools, one per line.
- `install` walks the modules and installs whatever is missing. All in bash, idempotent and with no state of its own.

**Tech Stack:** bash, jq, the `claude plugin` CLI, uv (a pacman package on Omarchy).

**Spec:** `docs/superpowers/specs/2026-12-04-modules-and-web-design.md`

## Global Constraints

- **Zero cost apart from the Claude subscription.** Exa is used without a key. (Correction: in Claude Code it needs a sign-in with a free Exa account.)
- **Own code = glue only:** small, idempotent, readable scripts. No registries or state of its own.
- **The marketplace is named `almighty`** and is registered from the clone path that `install` resolves. Never a fixed path.
- **almighty's plugins carry no `version`**: the local marketplace loads them from the clone.
- **`install` messages are in English**, in the current style (`==> Step`, `<thing>: already installed.`).
- **The lists accept blank lines and comments with `#`.**

## Review Focus

1. **Second run of `install`:** the already registered marketplace and the already installed plugins and tools must not cause errors or change anything. Checked by the Task 2 test.
2. **Clone in a path other than `~/.local/share/almighty`:** the marketplace must be registered with the real path. The Task 2 test runs `install` from a copy in a temporary directory.
3. **Module without `plugins` or without `uv-tools`:** the missing list is skipped without error. The Task 2 test includes a test module with no lists.
4. **Lists with comments and blank lines:** they are ignored. Web's `plugins` list carries a comment, and the test goes through it.
5. **Exa offline or at its free limit:** the `web` skill must say to fall back to WebSearch and WebFetch. Checked by Task 1 (grep in the skill).

---

### Task 1: Marketplace and Web module plugin

**Files:**
- Create: `.claude-plugin/marketplace.json`
- Create: `modules/web/.claude-plugin/plugin.json`
- Create: `modules/web/skills/web/SKILL.md`
- Create: `modules/web/plugins`
- Create: `modules/web/uv-tools`
- Test: `tests/test-manifests`

**Interfaces:**
- **Produces:**
  - the `almighty` marketplace with the entry `{"name": "web", "source": "./modules/web"}`;
  - the `web` plugin;
  - the lists `modules/web/plugins` (`exa anthropics/claude-plugins-official`) and `modules/web/uv-tools` (`trafilatura`), which Task 2 reads.

- [ ] **Step 1: Write the failing test, `tests/test-manifests`** (bash, executable, `set -euo pipefail`). It must:
  - run `claude plugin validate "$repo"` and `claude plugin validate "$repo/modules/web"`, both with exit code 0;
  - check with jq that `.name == "almighty"` and that a `web` plugin exists with `source == "./modules/web"`;
  - check with jq that `modules/web/.claude-plugin/plugin.json` has no `version`;
  - check that `SKILL.md` has frontmatter with `name: web` and `description:`;
  - check that `SKILL.md` mentions `trafilatura`, `WebFetch` and `WebSearch` (Review Focus item 5).

  When done it prints `OK`.

- [ ] **Step 2: Run it and see it fail.** Command: `tests/test-manifests`. It must fail because `.claude-plugin/marketplace.json` does not exist.

- [ ] **Step 3: Create the manifests and the lists.**
  - **`marketplace.json`:** `name` is `almighty`; `owner.name` is `Martín Ramírez Espinosa`; `plugins` has a single entry, `web`, with `source` `./modules/web` and a short description.
  - **`plugin.json`:** `name` is `web`; the `description` is "Web search and reading: Exa for searching, Trafilatura for the full text of pages". No `version`.
  - **`plugins`:**
    ```
    # External plugins of the module: <plugin> <marketplace owner/repo>
    exa anthropics/claude-plugins-official
    ```
  - **`uv-tools`:**
    ```
    trafilatura
    ```

- [ ] **Step 4: Write `SKILL.md`**, about 30 lines at most.
  - **Frontmatter:** `name: web`, plus a `description` that triggers the skill when searching the internet, researching or reading web pages.
  - **Division of work:**
    - Exa tools (`web_search_exa` and similar) for searching and researching, because they return content, not just titles;
    - `trafilatura -u <URL>` (with `--output-format markdown` if convenient) for the full text of a specific page;
    - WebFetch for a quick question about a page;
    - `playwright-cli` for pages that need JavaScript;
    - the `deep-research` skill for multi-source research.
  - **If Exa fails or reaches the free limit:** use WebSearch and WebFetch.

- [ ] **Step 5: Run `tests/test-manifests` and check that it prints `OK`.**

- [ ] **Step 6: Commit.**
  ```bash
  git add .claude-plugin modules tests/test-manifests
  git commit -m "feat(web): add almighty marketplace and web module plugin"
  ```

### Task 2: `install` installs modules

**Files:**
- Modify: `install`. The current plugin loop becomes the `install_plugins` function. The marketplace and module steps are added.
- Modify: `README.md`. Under "What it configures today", add one line about modules and another about Web, plus a short "Updating" section: `git -C ~/.local/share/almighty pull && ~/.local/share/almighty/install`.
- Test: `tests/test-install`

**Interfaces:**
- **Consumes:** the lists and the marketplace from Task 1.
- **Produces:** the functions of `install`:
  - `install_plugins <file>`: reads `<plugin> <marketplace>` lines and runs `claude plugin install "$plugin" --marketplace "$marketplace" --scope user` if `<plugin>@` does not appear in `claude plugin list --json`;
  - `install_uv_tools <file>`: runs `uv tool install <tool>` if it does not appear in `uv tool list`.

  Both return 0 without doing anything if the file does not exist, and skip blank lines and lines starting with `#`.

- [ ] **Step 1: Write the failing test, `tests/test-install`** (bash, executable).
  1. **Setup:**
     - copy the repo with `git ls-files` + `cp --parents` to `tmp/repo`, with `tmp` created by `mktemp -d` and removed on exit with `trap`;
     - add there a test module `modules/empty/` with only `.claude-plugin/plugin.json` (`{"name":"empty"}`) and its entry in `marketplace.json` (Review Focus item 3);
     - export `CLAUDE_CONFIG_DIR=$tmp/claude`, `UV_TOOL_DIR=$tmp/uv-tools` and `UV_TOOL_BIN_DIR=$tmp/bin`.
  2. **First run** of `$tmp/repo/install </dev/null`. Check:
     - `claude plugin list --json` contains `superpowers@claude-plugins-official`, `exa@claude-plugins-official`, `web@almighty` and `empty@almighty`, all with `enabled == true`;
     - `uv tool list` contains `trafilatura`;
     - `claude plugin marketplace list --json` has `almighty` with the path `$tmp/repo` (Review Focus item 2).
  3. **Second run.** Check:
     - it exits with code 0;
     - the output contains `web: already installed.`, `exa: already installed.` and `trafilatura: already installed.`;
     - `settings.json` is byte-for-byte identical to the one from the first run (Review Focus item 1).

  When done it prints `OK`.

- [ ] **Step 2: Run it and see it fail.** Command: `tests/test-install`. It must fail because `web@almighty` is missing.

- [ ] **Step 3: Implement in `install`.**
  1. Extract the current loop into `install_plugins` and call it with `claude/plugins`.
  2. New step `==> almighty marketplace`: `claude plugin marketplace add "$ALMIGHTY_PATH"`, which is already idempotent (verified: it returns 0 if it already exists).
  3. New step `==> Modules`: for each `"$ALMIGHTY_PATH"/modules/*/` with `.claude-plugin/plugin.json`, in this order:
     1. `install_plugins <module>/plugins`;
     2. `install_uv_tools <module>/uv-tools`;
     3. install `<name>@almighty` if missing. The name is read with jq from `plugin.json`.

  All messages follow the format `<thing>: already installed.`.

- [ ] **Step 4: Run `tests/test-install` and check that it prints `OK`.** Also run `tests/test-manifests`, which must still print `OK`.

- [ ] **Step 5: Update `README.md`** as indicated above.

- [ ] **Step 6: Commit.**
  ```bash
  git add install README.md tests/test-install
  git commit -m "feat(install): install modules from the almighty marketplace"
  ```

### Task 3: Real verification on this machine and publishing

**Files:** none new. If a check fails, fix it in the corresponding task.

- [ ] **Step 1: Install into the real configuration.** Run `~/.local/share/almighty/install` twice. The second run must only print `already installed`/`already active`.

- [ ] **Step 2: Exa without a key** (correction: after the Exa sign-in). Run `claude -p "Use the Exa search tool to search for 'trafilatura python' and tell me the title of the first result. If you have no Exa tools, answer NO-EXA." --output-format text`. It must return a title, not `NO-EXA`.

- [ ] **Step 3: Trafilatura.** Run `trafilatura -u https://en.wikipedia.org/wiki/Control_theory | head -20`. It must return text from the article.

- [ ] **Step 4: The skill loads.** Run `claude -p "Do you have a skill called web? Answer YES or NO and its description."`. It must answer YES.

- [ ] **Step 5: Disable and enable the module.**
  - Run `claude plugin disable web@almighty`: `claude plugin list --json` must show `enabled == false`.
  - Run `claude plugin enable web@almighty`: it goes back to `true`.

- [ ] **Step 6: The update arrives without reinstalling.**
  - Temporarily add the line `Test mark: almighty-live-check.` to `modules/web/skills/web/SKILL.md`.
  - Run `claude -p "Read your web skill and tell me whether it contains the mark almighty-live-check. Answer YES or NO."`. It must answer YES.
  - Revert with `git checkout modules/web/skills/web/SKILL.md`.

- [ ] **Step 7: Publish.** `git push`, and check that `git status -sb` shows `main...origin/main` with no differences.
