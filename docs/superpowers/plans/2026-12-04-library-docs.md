# library-docs module and claude.ai connectors off: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Install Context7 from almighty as the `library-docs` module and turn off claude.ai connectors in Claude Code.

**Architecture:**
- A new module plugin lists the official Context7 plugin.
- `claude/settings.json` gains `disableClaudeAiConnectors: true`, which `install` already merges.
- No change to `install` itself.

**Tech Stack:** bash, jq, the `claude plugin` CLI.

**Spec:** `docs/superpowers/specs/2026-12-04-library-docs-design.md`

## Global Constraints

- Everything in the repo is in English.
- Almighty plugins have no `version`.
- `install` keeps its style: `==> Step` headers and `<thing>: already installed.`.
- No secrets in the repo. Context7 signs in with `/mcp` → `context7` → Authenticate.

## Review Focus

1. **A module directory that is not listed in `marketplace.json`.** `install` would fail with an opaque `claude plugin install` error. Task 1 adds a test that every `modules/*/` is listed.
2. **The settings merge on a `settings.json` that already has `disableClaudeAiConnectors: false`.** almighty's `true` must win. Task 1 seeds `false` before the first run in `test-install`.
3. **A second run.** Context7 and `library-docs` report `already installed.`. Covered by the update run in `test-install`.

---

### Task 1: library-docs module and connectors off

**Files:**
- Create: `modules/library-docs/.claude-plugin/plugin.json`, `modules/library-docs/plugins`
- Modify: `.claude-plugin/marketplace.json`, `claude/settings.json`, `README.md`
- Test: `tests/test-manifests`, `tests/test-install`

- [ ] **Step 1: Failing tests.**
  - **`tests/test-manifests`:**
    - `claude plugin validate "$repo/modules/library-docs"`;
    - `jq` checks the marketplace entry `library-docs` at `./modules/library-docs`, and that its `plugin.json` has no `version`;
    - a loop over `modules/*/.claude-plugin/plugin.json` checks that each module name is in `.plugins[].name`.
  - **`tests/test-install`:**
    - seed `$CLAUDE_CONFIG_DIR/settings.json` with `{"disableClaudeAiConnectors": false}` before the first run;
    - add `context7@claude-plugins-official` and `library-docs@almighty` to the enabled-plugins assertion;
    - assert `jq -e '.disableClaudeAiConnectors == true'` on `settings.json`;
    - add `context7: already installed.` and `library-docs: already installed.` to the update-run lines.
- [ ] **Step 2:** Run `tests/test-manifests`. Expected: `FAIL` on library-docs.
- [ ] **Step 3: Create the module and the setting.**
  - `plugin.json` and `plugins` as in the spec;
  - the marketplace entry, with description "Current library documentation with Context7";
  - `"disableClaudeAiConnectors": true` in `claude/settings.json`.
- [ ] **Step 4:** Run `tests/test-manifests && tests/test-install`. Expected: `OK` twice.
- [ ] **Step 5: README** as in the spec.
- [ ] **Step 6: Commit** with `feat(library-docs): add Context7 module and turn off claude.ai connectors`.

### Task 2: Real machine

- [ ] **Step 1:** After review, merge and push. Run `~/.local/share/almighty/install`.
- [ ] **Step 2:** The user signs in with `/mcp` → `context7` → Authenticate.
- [ ] **Step 3:** Run the spec's verification, steps 1 to 5.
