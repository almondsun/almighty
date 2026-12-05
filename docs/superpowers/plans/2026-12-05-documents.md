# documents module: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Install everything Claude needs for documents from almighty, as the `documents` module.

**Architecture:**
- `install` gains options on `uv-tools` lines, an `npm-packages` list, and batched `packages`.
- `modules/documents` lists packages, AUR packages, uv tools, npm libraries and the `document-skills` plugin. It declares the texlab and tinymist servers and ships a routing skill.
- `claude/settings.json` turns off the synced Office skills and sets MinerU's processing window.

**Tech Stack:** bash, jq, pacman/omarchy, uv, npm, the `claude plugin` CLI.

**Spec:** `docs/superpowers/specs/2026-12-05-documents-design.md`

## Global Constraints

- Everything in the repo is in English; module names are one word.
- Almighty plugins have no `version`.
- `install` keeps its style: `==> Step` headers, `<item>: already installed.`, and failures collected into `Failed:`.
- Tests never write to the user's real config, home, packages, npm prefix or mise, and install nothing heavy into `/tmp`, which is a RAM disk.
- Own code is glue only.

## Review Focus

1. **`uv_has` name derivation** for extras, versions and options. The trafilatura lines and their counts in `test-install` are unchanged. Covered by the `edge` fixture.
2. **An existing `~/.node_modules`** that is not almighty's link: the library is reported in `Failed:`, never written elsewhere.
3. **Batching:** no failure is lost or reported twice. Covered by the `broken` module and the shim log.
4. **Isolation:** `test-install` reaches no real home, npm prefix or package. Documents' `uv-tools` and `npm-packages` are stripped.
5. **Overrides:** they turn off exactly the five synced skills and leave `deep-research` alone.
6. **The skill's description** wins reading tasks over `document-skills:pdf`. Checked on the real machine.
7. **Package names** are real (`pacman -Slq` in `test-manifests`), and the AUR order puts `libpdfium-nojs` before `python-pypdfium2`.

---

### Task 1: options on `uv-tools` lines

**Files:** modify `install`; test `tests/test-install`.

- [ ] **RED:** the `edge` fixture's `uv-tools` becomes `'# comment\n\npycowsay[none]>=0.0.0.2 --python /usr/bin/python3\ntrafilatura'`. After the first run:
  - `uv tool list` has `^pycowsay `;
  - `$UV_TOOL_DIR/pycowsay/pyvenv.cfg` has `home = /usr/bin`.

  The update run says `pycowsay[none]>=0.0.0.2 --python /usr/bin/python3: already installed.`. Run it and expect `FAIL`.
- [ ] **GREEN:**
  ```bash
  # A uv-tools line is "<tool spec> [uv tool install options...]"; the tool is
  # the spec without extras or version.
  uv_has() { local spec=${1%% *}; uv tool list | awk -v n="${spec%%[^A-Za-z0-9._-]*}" '$1 == n { found = 1 } END { exit !found }'; }
  uv_add() { local -a words; read -r -a words <<<"$1"; uv tool install "${words[@]}"; }
  ```
  Run `tests/test-install` and expect `OK`.
- [ ] **Commit:** `feat(install): let uv-tools lines carry uv options`.

### Task 2: `npm-packages`

**Files:** modify `install`; test `tests/test-install`.

- [ ] **RED:** `edge` gets `npm-packages` with `'# comment\n\nms'`.
  - After the first run, `$HOME/.node_modules` is a link and `(cd / && node -e 'require("ms")')` works.
  - The update run says `ms: already installed.`.
  - Expect `FAIL`.
- [ ] **GREEN:** `npm_has` and `npm_add` as in the spec, and `install_each "$module/npm-packages" npm_has npm_add` after `uv-tools`. Expect `OK`.
- [ ] **Commit:** `feat(install): add npm-packages, libraries Node finds from any directory`.

### Task 3: missing packages in one transaction

**Files:** modify `install`; test `tests/test-install`.

- [ ] **RED:**
  - The `omarchy` shim logs `pkg add` calls to `$tmp/pkg.log` and exits 1 when any argument starts with `almighty-test-`.
  - The `broken` module gains `packages` with `almighty-test-one` and `almighty-test-two`.
  - Assert that `pkg.log` has `pkg add almighty-test-one almighty-test-two`, then `pkg add almighty-test-one` and `pkg add almighty-test-two`, and that `Failed:` names both.
  - Expect `FAIL`.
- [ ] **GREEN:** `install_batch <list> <check> <install>`: it checks each item, passes the missing ones to one `"$install" "${missing[@]}"`, and on failure retries them one at a time, recording what still fails. `pacman_add() { omarchy pkg add "$@"; }`. `packages` uses `install_batch`. Expect `OK`.
- [ ] **Commit:** `feat(install): install a module's missing packages in one transaction`.

### Task 4: the module, the marketplace and settings

**Files:**
- create `modules/documents/{.claude-plugin/plugin.json,packages,aur-packages,uv-tools,npm-packages,plugins}`;
- modify `.claude-plugin/marketplace.json` and `claude/settings.json`;
- test `tests/test-manifests` and `tests/test-install`.

- [ ] **RED:**
  - **`test-manifests`:**
    - `documents` is required;
    - every `packages` line exists in `pacman -Slq`;
    - texlab and tinymist are declared;
    - `document-skills anthropics/skills` is listed;
    - the tesseract lines equal `pacman -Sgq tesseract-data`;
    - `texlive-meta` and the 17 `texlive-lang*` are listed;
    - every module `uv-tools` line has `--python`, and `npm-packages` holds bare names;
    - the overrides and the env value are set.
  - **`test-install`:**
    - strip `modules/documents/{uv-tools,npm-packages}` from the copy;
    - assert `documents@almighty` and `document-skills@anthropic-agent-skills` are enabled;
    - assert the overrides and the window in the merged settings;
    - the update run says `documents: already installed.` and `document-skills: already installed.`.
  - Expect `FAIL`.
- [ ] **GREEN:** the files as in the spec. Generate the tesseract lines with `pacman -Sgq tesseract-data | sort`. Expect `OK` from both tests.
- [ ] **Commit:** `feat(documents): add the documents module`.

### Task 5: the routing skill

**Files:** create `modules/documents/skills/documents/SKILL.md`; test `tests/test-manifests`.

- [ ] **RED:** check the frontmatter (`name: documents`, `description:`), the words `mineru-kit`, `--tier basic`, `MemoryMax`, `Read`, `document-skills`, `latexmk`, `typst`, `pandoc`, `ocrmypdf`, `qpdf`, a "missing" section, and no `tectonic`. Expect `FAIL`.
- [ ] **GREEN:** the skill as in the spec's section 2. Expect `OK`.
- [ ] **Commit:** `feat(documents): add the routing skill`.

### Task 6: documentation

**Files:**
- modify `README.md` and `docs/research/2026-12-04-state-of-the-art.md`;
- modify `docs/superpowers/specs/2026-12-04-library-docs-design.md`.

- [ ] The README, research and library-docs changes from the spec's section 4.
- [ ] Run `tests/test-manifests`, `tests/test-install` and `tests/test-shellcheck`; expect `OK` from each.
- [ ] **Commit:** `docs(documents): README, research correction`.

### Task 7: review, merge, real machine

- [ ] Independent review by a fable subagent on the diff and the spec, with the Review Focus above. Fix the findings, re-run the tests, and commit.
- [ ] Merge `documents` into `main` and push.
- [ ] Run the spec's "Verification on the real machine", steps 1 to 4, and record the results in the spec.
- [ ] Clean up `~/.cache/almighty-bake` and the verification directory.
