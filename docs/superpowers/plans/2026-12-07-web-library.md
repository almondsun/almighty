# `web` and `library`, measured: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (Native, recommended) or superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`) syntax.
> **First step of execution:** copy this plan to `docs/superpowers/plans/2026-12-07-web-library.md` in the repo (English, as it is) and commit it with Task 1.

**Goal:** Ship what the bake-off chose and the user approved:
- Exa to search;
- Parallel `web_fetch` to read;
- the synced `deep-research` off and Parallel's search denied;
- a rewritten `web` skill;
- `library` unchanged.

**Architecture:**
- **Module `web`:** declares Parallel's keyless HTTP MCP server in its `plugin.json`.
- **`claude/settings.json`:** gains one `skillOverrides` entry and two `permissions.deny` rules.
- **`install`:** its settings merge appends permission rules instead of replacing the user's.
- **Docs:** they record the measured results.

**Tech stack:** bash, jq, Claude Code 2.1.337 plugins. The tests are `tests/test-manifests`, `tests/test-install` and `tests/test-shellcheck`.

**Spec:** `docs/superpowers/specs/2026-12-07-web-library-design.md` (approved 2026-12-07, commit d75c750 on branch `web-measured`).

## Global constraints

- Repo text is in English; module names are one word.
- No API key or account for Parallel: its server is exactly `{"type":"http","url":"https://search.parallel.ai/mcp"}`.
- The deny rules are exactly `mcp__plugin_web_parallel__web_search` and `mcp__plugin_web_parallel__send_feedback`. Never deny `WebSearch` or `WebFetch`.
- The override is exactly `"anthropic-skills:deep-research": "off"`, next to the five Office ones.
- `test-install` never uses the network beyond what it already does, and never touches the real `~/.claude`.

## Review focus

1. **A user who already has `permissions.deny` (or `allow`) rules.** After `install` they keep them, almighty's rules are added, and nothing is duplicated after a second run. Covered in Task 1.
2. **A user whose settings have no `permissions` key at all.** `install` must not fail, and must produce almighty's rules. The existing `{}` start covers this; Task 1 asserts it.
3. **A user who had `defaultMode` or other keys under `permissions`.** They survive the merge: almighty's `defaultMode` still wins, as today. Task 1 asserts `defaultMode` is still `bypassPermissions`.
4. **Trafilatura already installed on the machine from the old `web` list.** `install` does not touch it. Phase 4 removes it by hand, after asking.
5. **Exa not signed in.** The skill's fallback says what to do. Task 3 checks that the skill covers a missing tool.

---

### Task 1: Settings. The synced `deep-research` off, Parallel's search denied, permission rules appended

**Files:**
- Modify: `claude/settings.json`.
- Modify: the settings merge in `install` (the `merged=$(jq -s '.[0] * .[1]' …)` line under `step "Claude Code settings"`).
- Test: in `tests/test-manifests`, the settings block (the one that today asserts that `deep-research` is *not* overridden).
- Test: in `tests/test-install`, the initial `dotfiles/settings.json` and the post-install settings checks.

**Interfaces:**
- **Produces:** the `install` merge contract. The result is the user's settings deep-merged with almighty's (almighty wins on scalars), except `permissions.allow`, `permissions.ask` and `permissions.deny`. Each of those becomes the user's list followed by almighty's entries that are not already in it, keeping first-seen order. A key is absent if neither side has it.

- [ ] **Step 1: write the failing tests.**
  - **`test-manifests`.** Replace the check `.skillOverrides | keys | any(test("deep-research")) | not` with:
    ```bash
    jq -e '.skillOverrides["anthropic-skills:deep-research"] == "off"' "$repo/claude/settings.json" >/dev/null ||
      fail "settings.json does not turn off the synced deep-research"
    jq -e '.permissions.deny | index("mcp__plugin_web_parallel__web_search") and index("mcp__plugin_web_parallel__send_feedback")' "$repo/claude/settings.json" >/dev/null ||
      fail "settings.json does not deny Parallel's search and feedback"
    jq -e '.permissions.deny | (index("WebSearch") or index("WebFetch")) | not' "$repo/claude/settings.json" >/dev/null ||
      fail "settings.json denies the native fallback"
    ```
    Update the comment above it: the synced `deep-research` is off, as measured in the 2026-12-07 spec.
  - **`test-install`.**
    - The initial `dotfiles/settings.json` becomes `{"permissions":{"deny":["Read(./user-secret)"]}}` instead of `{}`.
    - After the first run, assert:
      - `.permissions.deny == ["Read(./user-secret)","mcp__plugin_web_parallel__web_search","mcp__plugin_web_parallel__send_feedback"]`;
      - `.permissions.defaultMode == "bypassPermissions"`;
      - `.skillOverrides["anthropic-skills:deep-research"] == "off"`.
    - The existing `settings.expected` comparison after the update run already proves that a second run adds no duplicates. Keep it.
- [ ] **Step 2: run both tests and see them fail.**
  - `tests/test-manifests` → `FAIL: settings.json does not turn off the synced deep-research`.
  - `tests/test-install` → it fails on the deny-list assertion.
- [ ] **Step 3: implement.**
  - In `claude/settings.json`:
    - add `"anthropic-skills:deep-research": "off"` to `skillOverrides`;
    - add `"deny": ["mcp__plugin_web_parallel__web_search", "mcp__plugin_web_parallel__send_feedback"]` under `permissions`.
  - In `install`, change the merge to the contract above, in a single `jq -s` program. Bind `.[0]` as `$u` and `.[1]` as `$a`, take `$u * $a`, then for each of `allow`, `ask` and `deny` present on either side, set the list to the ordered union. Add a short comment saying why: `*` replaces arrays.
- [ ] **Step 4: run the tests and see them pass.** `tests/test-manifests`, `tests/test-install` and `tests/test-shellcheck` → `OK`.
- [ ] **Step 5: commit.** Message: `feat(settings): turn off the synced deep-research; deny Parallel's search; keep the user's permission rules`.

### Task 2: Module `web`. Parallel declared, Trafilatura out

**Files:**
- Modify: `modules/web/.claude-plugin/plugin.json`.
- Delete: `modules/web/uv-tools`.
- Test: `tests/test-manifests`, a new block after the module loop.
- Test: `tests/test-install`, the Trafilatura count check.

- [ ] **Step 1: write the failing tests.**
  - **`test-manifests`:**
    ```bash
    jq -e '.mcpServers == {"parallel":{"type":"http","url":"https://search.parallel.ai/mcp"}}' \
      "$repo/modules/web/.claude-plugin/plugin.json" >/dev/null ||
      fail "the web plugin does not declare exactly Parallel's keyless server"
    [[ ! -e $repo/modules/web/uv-tools ]] || fail "the web module still lists uv tools (Trafilatura was measured out)"
    ```
  - **`test-install`:**
    - `[[ $(grep -cF 'trafilatura: already installed.' "$tmp/second.log") -eq 2 ]]` becomes `-eq 1`. Only the `edge` fixture lists it now, as its last line with no trailing newline. Keep the failure message.
    - Keep the `trafilatura` line in the `already installed` loop and the `uv tool list` check: the fixture still installs it.
- [ ] **Step 2: run them and see them fail.** `tests/test-manifests` → `FAIL: the web plugin does not declare exactly Parallel's keyless server`.
- [ ] **Step 3: implement.**
  - `plugin.json` becomes the spec's JSON, with this description: "Web search and reading: Exa to search, Parallel to read pages, PDFs and spreadsheets".
  - `git rm modules/web/uv-tools`.
- [ ] **Step 4: run the tests and see them pass.** `claude plugin validate modules/web` passes inside `test-manifests`, and all three tests print `OK`.
- [ ] **Step 5: commit.** Message: `feat(web): read with Parallel's keyless server; drop Trafilatura`.

### Task 3: The `web` skill, rewritten

**Files:**
- Modify: `modules/web/skills/web/SKILL.md`. Start from the tested draft, `~/.cache/almighty-bake-web/drafts/web/skills/web/SKILL.md`.
- Test: the skill block in `tests/test-manifests`.

- [ ] **Step 1: write the failing test.** In the skill block of `test-manifests`:
  - The word loop becomes:
    ```bash
    for word in web_search_exa web_fetch WebSearch WebFetch subagent; do
    ```
  - Add:
    ```bash
    for word in trafilatura playwright-cli; do
      grep -qi "$word" "$skill" && fail "the skill names $word, which the bake-off measured out"
    done
    ```
  - Keep the `web_search_advanced_exa` and `missing` checks.
- [ ] **Step 2: run it and see it fail.** `tests/test-manifests` → `FAIL: the skill does not mention subagent`, or the `trafilatura` failure.
- [ ] **Step 3: implement.** Copy the draft and make these changes:
  - Add the line "Parallel's own search is turned off in settings; search with Exa".
  - Make the `/deep-research` line say it is the bundled command the user types, and that the synced copy is off.
  - Keep the measured "Why" lines in step with the spec's tables.
  - Keep the frontmatter `name: web`.
- [ ] **Step 4: run the tests and see them pass.** `tests/test-manifests` → `OK`.
- [ ] **Step 5: commit.** Message: `feat(web): rewrite the skill from the routing experiment`.

### Task 4: Documentation

**Files:**
- `README.md`:
  - the settings bullet on the synced skills: `deep-research` is off now, and why;
  - a bullet on the two Parallel deny rules and the permission-rule merge;
  - the `web` module bullet: Exa plus Parallel, no account for Parallel, Parallel sees the URLs read;
  - the "Evidence-based" row: `web` and `library` went through the method.
- `docs/research/2026-12-04-state-of-the-art.md`:
  - the Web row in the default set becomes "Web (Exa + Parallel)";
  - the deep-research paragraph gets a dated note that the bake-off measured direct research as cheaper and no worse, and that the synced skill is off;
  - the catalog note says that `web` and `library` went through the method.
- `docs/superpowers/specs/2026-12-04-modules-and-web-design.md` and `2026-12-05-documents-design.md`: a dated note at the top pointing to the 2026-12-07 spec (Trafilatura out; the synced `deep-research` off).
- `docs/superpowers/specs/2026-12-04-library-docs-design.md`: a "Results (2026-12-07)" section with the L2 table and the user's decision to keep it.
- `docs/method.md`:
  - the general goal: Claude is the best it can be at each module's topic, proven on real tasks;
  - step 3 gains the harness rules:
    - no user settings;
    - an explicit tool list;
    - the `init` assertion;
    - secrets and keys denied;
    - limit-cut sessions rerun;
    - never `pkill -f` your own command line;
  - step 5 gains "run the routing prompts with the user's real settings, since synced skills only load there";
  - the line "`web`, `library` and `code` predate it" drops `web` and `library`.

- [ ] **Step 1: edit the docs.**
- [ ] **Step 2: run the link check.** `tests/test-manifests` → `OK`; it checks every relative link in the docs.
- [ ] **Step 3: commit.** Message: `docs: record the web and library bake-off; method gains the goal and harness rules`.

## Phase 3: review, merge, publish

1. Get an independent review on Fable (Agent, `model: fable`) of `git diff main...web-measured` against the spec. Fix what it confirms, then rerun the three tests.
2. Merge into `main` with `--no-ff`, push, and delete the branch.

## Phase 4: the real machine

1. **Run `~/.local/share/almighty/install`.**
2. **Check the merged settings:**
   - `jq '.permissions, .skillOverrides' ~/.claude/settings.json` shows the two deny rules, the six overrides and `defaultMode`;
   - `claude plugin list --json` shows `web@almighty` enabled.
3. **Ask the user**, then run `uv tool uninstall trafilatura`.
4. **Fresh `claude -p` sessions with the real settings** (bypass is the user's normal mode; prompts from `~/.cache/almighty-bake-web/sets/X/`):
   - **`init`:** Parallel offers only `web_fetch`; the synced `anthropic-skills:deep-research` is absent.
   - **The DANE IPP PDF question** goes Exa → Parallel and gets −0.46 % and 5.30 %.
   - **The Word and PDF report** starts `web:web`.
   - **The subagent question** is answered with v26.14.0; any web tool it uses is Exa, Parallel or the fallback.
   - **The research brief** is done directly with Exa and Parallel, at about $5 or less.
5. **Idempotence.** A second `install` only reports `already installed` / `Already active`. The three tests print `OK`.
6. **Record the results in the spec** ("Results on the real machine (2026-12-07)"), with any defects found and fixed. Commit and push.
7. **Clean up:**
   - `~/.cache/almighty-bake-web` and its `wd/*`;
   - the `uv` cache entries from `uv run --with`;
   - the Playwright profiles the bake-off created;
   - the scratchpad.

   Check each path before deleting it, and never run `rm -rf` on a variable path.

## Verification summary

- Tests: `tests/test-manifests`, `tests/test-shellcheck` and `tests/test-install` print `OK` after every task and after the merge.
- End to end: the Phase 4 checklist, from fresh `claude -p` sessions with the real settings.
