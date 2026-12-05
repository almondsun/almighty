# Update with Omarchy: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Switch the repo to English, then make "Update → Omarchy" update almighty through a `post-update` hook.

**Architecture:**
- A new `update` script runs `git pull --ff-only` and then `exec install`.
- `install` installs a two-line hook with `omarchy hook install post-update`; the hook only runs `<clone>/update`.

**Tech Stack:** bash, git, `omarchy hook`, jq, the `claude plugin` CLI, uv.

**Spec:** `docs/superpowers/specs/2026-12-04-omarchy-update-design.md`

## Global Constraints

- Everything in the repo is in English: messages, comments, docs, descriptions.
- `install` keeps its style: `==> Step` headers and `<thing>: already installed.`.
- The hook is installed only with `omarchy hook install post-update`, and the clone path is resolved at install time, never fixed.
- Our own code is glue only: small, idempotent and readable scripts, with no state of their own.
- Tests never write to the user's real `~/.config`, `~/.claude` or uv tool dirs.

## Review Focus

1. **Clone with local commits, or on another branch, during an Omarchy update:**
   - `update` must fail before running `install`;
   - `omarchy hook post-update` must print `Hook failed` and still exit 0.

   Task 2 tests this by making the clone diverge.
2. **Clone at another path, or moved:** the hook must point to the real clone path. Task 2 asserts that the hook contains `$tmp/repo/update`.
3. **A clone path that needs quoting** (spaces, quotes): the hook must quote the path with `printf %q`. Task 2 asserts that `bash -n` accepts the hook, and that the hook runs the right `update`.
4. **Running `install` repeatedly:** the hook must be byte-identical across runs. Task 2 compares the hook before and after the hook-driven run.
5. **The hook runs with Omarchy's runner, not directly.** Task 2 runs it with `omarchy hook post-update` under a temporary `HOME`.

---

### Task 1: Switch the repository to English

**Files:**
- Modify: `install`, `tests/*`, `claude/plugins`, `modules/web/plugins`, both manifests and `README.md`.
- Move and translate: `docs/superpowers/specs/2026-12-04-modules-and-web-design.md`, `docs/superpowers/plans/2026-12-04-modules-and-web.md`, `docs/research/2026-12-04-state-of-the-art.md`.

- [ ] **Step 1:** Translate the strings. `ya instalado.` → `already installed.`, `Ya está activo.` → `Already active.`, `FALLO:` → `FAIL:`, and every step header and comment.
- [ ] **Step 2:** Run `tests/test-manifests && tests/test-install`. Expected: `OK` twice.
- [ ] **Step 3:** Check that no Spanish is left: `grep -rnP '[áéíóúñ¿¡]'` over the tracked files must hit only the owner's name.
- [ ] **Step 4:** Commit with `docs: switch repository language to English`.

### Task 2: `update` script and Omarchy `post-update` hook

**Files:**
- Create: `update`
- Modify: `install` (new last step `==> Omarchy update hook`, before the final `Done.`)
- Modify: `README.md` ("Updating" and "What it configures today")
- Test: `tests/test-install`

**Interfaces:**
- **Produces:**
  - `update`: no arguments. It pulls with `--ff-only`, then `exec`s `install`. It exits non-zero if the pull fails.
  - `$HOME/.config/omarchy/hooks/post-update.d/almighty.hook`: a bash script whose only command is `exec <printf %q of $ALMIGHTY_PATH/update>`.

- [ ] **Step 1: Rewrite the test setup and assertions in `tests/test-install`.**
  - **Setup:**
    - build `$tmp/origin` with `git init`, the copied files and the test modules, and commit with `-c user.name=test -c user.email=test@example.invalid`;
    - `git clone "$tmp/origin" "$tmp/repo"`;
    - `export UV_CACHE_DIR=$(uv cache dir) HOME=$tmp/home`, in that order.
  - **First run:** `$tmp/repo/install`. The current assertions stay, plus:
    - `hook=$HOME/.config/omarchy/hooks/post-update.d/almighty.hook` exists;
    - `bash -n "$hook"` passes;
    - `grep -qF "$tmp/repo/update" "$hook"`.
  - **Update through Omarchy:**
    - append a line to `modules/web/skills/web/SKILL.md` in `$tmp/origin` and commit;
    - run `omarchy hook post-update </dev/null >"$tmp/second.log" 2>&1`.
  - **Then assert:**
    - `git -C "$tmp/repo" rev-parse HEAD` equals `git -C "$tmp/origin" rev-parse HEAD`;
    - the log has no `Hook failed`;
    - the log has the three `already installed.` lines, and `trafilatura: already installed.` twice;
    - `settings.json` and the hook are byte-identical to the first run.
  - **Divergence (Review Focus 1):**
    - commit in `$tmp/repo` and also commit in `$tmp/origin`;
    - run `omarchy hook post-update` again;
    - the output contains `Hook failed`, the exit code is 0, and there is no new `==> Modules` after `==> Update almighty`.

- [ ] **Step 2: Run `tests/test-install`.** Expected: `FAIL: … almighty.hook …`, because `install` does not install it yet.
- [ ] **Step 3: Create `update` as in the spec.** Then, at the end of `install`, before `Done.`:
  - add `step "Omarchy update hook"`;
  - write the hook to a `mktemp -d` directory with `printf '#!/bin/bash\nexec %q\n' "$ALMIGHTY_PATH/update"`;
  - run `omarchy hook install post-update <tmp>/almighty.hook`;
  - remove the temp directory.
- [ ] **Step 4: Run `tests/test-manifests && tests/test-install`.** Expected: `OK` twice.
- [ ] **Step 5: README.**
  - "Updating": almighty updates itself with **Update → Omarchy** (`omarchy update`), or by hand with `~/.local/share/almighty/update`.
  - "What it configures today": one line about the hook.
- [ ] **Step 6: Commit** with `feat(update): update almighty with Omarchy's post-update hook`.

### Task 3: End-to-end test on the real machine

**Files:** a change to `modules/web/skills/web/SKILL.md`, published from a separate clone.

- [ ] **Step 1: Merge and install.** After review and fixes, merge into `main` and push. Then run `~/.local/share/almighty/install`. The hook must exist and point to `/home/mitin/.local/share/almighty/update`.
- [ ] **Step 2: Publish from a separate clone.**
  - Clone `almondsun/almighty` into the scratchpad.
  - Add one row to the skill's table: `Research across many sources` → `deep-research` skill, preferred over `exa:search`. The reason given: Claude Code scored 0.775 vs Exa Agent's 0.584 (AIMultiple).
  - Run `tests/test-manifests` there, then commit (`docs(web): prefer deep-research over exa:search for multi-source research`) and push.
- [ ] **Step 3: Before the update.**
  - `git -C ~/.local/share/almighty rev-parse HEAD` differs from `git ls-remote origin main`.
  - `claude -p` asked about the skill's rule for `exa:search` vs `deep-research` answers that it has none.
- [ ] **Step 4: The user clicks Menu → Update → Omarchy.**
- [ ] **Step 5: After the update.**
  - The clone's `HEAD` equals the remote.
  - `/tmp/omarchy-update.log` contains `==> Update almighty` and no `Hook failed: …almighty.hook`.
  - A fresh `claude -p` names the new rule.
