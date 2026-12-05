# Design: updating almighty with "Update → Omarchy"

## Context

Before adding more modules, the user wants to test end to end how almighty updates from the Omarchy interface, using the Web module that already exists.

**Goal:** a change is published on GitHub, the user clicks **Update → Omarchy** in the Omarchy menu, and the change reaches the clone and a fresh Claude session, without opening a terminal.

## Approaches considered

| # | Approach | Status |
|---|---|---|
| A | Only with Omarchy: a `post-update` hook updates almighty every time Omarchy updates | **Chosen by the user** |
| B | A menu row of its own, "Update → Almighty", that opens a floating terminal and updates | Rejected by the user |
| C | Both | Rejected by the user |

**Why A fits:** almighty stays current without the user thinking about it ("almighty is used, not maintained"), and the user's own menu file stays untouched.

## How Omarchy works today (checked in its code)

- **When hooks run.** `omarchy-update` calls `omarchy-hook post-update` after packages, migrations and service restarts. It does so on every update, whether or not there were new packages.
- **When a hook fails.** `omarchy-hook` runs each `~/.config/omarchy/hooks/post-update.d/*` with `bash`. On failure it prints `Hook failed: …` and continues, so an almighty failure never breaks an Omarchy update.
- **Hook context.** It runs as the user, inside the update's sudo authorization, in the floating terminal. The output is also logged to `/tmp/omarchy-update.log`.
- **Installing a hook.** `omarchy hook install post-update <file>` copies the file under the same name and makes it executable. It overwrites an existing copy, so it is idempotent.

## Design

### 1. New `update` script at the repo root

```bash
#!/usr/bin/env bash
# Updates almighty: pulls published changes and applies whatever is missing.
set -euo pipefail
ALMIGHTY_PATH=$(cd -- "$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")" && pwd)
printf '\n==> Update almighty\n'
git -C "$ALMIGHTY_PATH" pull --ff-only
exec "$ALMIGHTY_PATH/install"
```

- **`--ff-only`:** if the clone has local commits or is on another branch, `git pull` fails with a clear message, Omarchy shows "Hook failed" and continues, and `install` does not run.
- **`exec install`:** after the pull, the new version of `install` runs, so whatever the change added (modules, plugins, tools) is installed too.

### 2. `install` installs the hook (new last step: `==> Omarchy update hook`)

1. `install` writes a two-line `almighty.hook` to a temporary directory: the shebang and `exec '<real clone path>/update'`.
2. It installs it with the official command: `omarchy hook install post-update <tmp>/almighty.hook`.

**Why this way:** the hook only delegates, so all the logic lives in the repo and updates with the pull. The clone path is resolved on every `install`, never fixed; if the clone moves, running `install` again fixes the hook.

### 3. README

- "Updating" says that almighty updates by itself with **Update → Omarchy** (`omarchy update`), or by hand with `~/.local/share/almighty/update`.
- "What it configures today" gains a line about the hook.

### 4. A real change for the end-to-end test

This is a minor item deferred from the first stage. The `web` skill will say that, for multi-source research, `deep-research` wins over `exa:search`, using Exa to search. The evidence is that Claude Code scored 0.775 against Exa Agent's 0.584 (AIMultiple, see `docs/research`).

It is published **from a separate clone in a scratch directory**, so the real clone falls behind and the update has something real to bring.

## Out of scope

- A menu row of its own (rejected by the user).
- Upgrading the versions of uv tools (`uv tool upgrade`) and external plugins: their owners manage versions.
- Desktop notifications when the hook fails.

## Tests

`tests/test-install` covers the update cycle:

1. **Setup:**
   - `tmp/origin` is a git repo with the copied files and one commit, made with a local test identity;
   - `tmp/repo` is `git clone tmp/origin`;
   - `HOME=$tmp/home` is exported, so the hook is installed there and not in the user's `~/.config`;
   - `UV_CACHE_DIR` is kept from `uv cache dir` before `HOME` changes, so nothing is downloaded again.
2. **First run:** `tmp/repo/install`. It keeps the current assertions and adds two:
   - `$HOME/.config/omarchy/hooks/post-update.d/almighty.hook` exists;
   - the hook contains `$tmp/repo/update`.
3. **Second run, through Omarchy:**
   - make a new commit in `tmp/origin`, a line in the skill;
   - run `omarchy hook post-update`, the same runner that `omarchy update` uses;
   - check that `tmp/repo` has that commit, that the output says `already installed.` for web, exa and trafilatura, and that `settings.json` did not change.

## End-to-end verification on the real machine

1. **Before the user clicks Update:**
   - the hook exists and points to `~/.local/share/almighty/update`;
   - the clone is one commit behind (`git rev-parse HEAD` differs from `git ls-remote origin main`);
   - `claude -p` does not know the new `deep-research` rule.
2. **The user clicks Update → Omarchy.** The floating terminal shows `==> Update almighty`, the pull and the `install` messages.
3. **After the update:**
   - the clone's `HEAD` equals `origin/main`;
   - `/tmp/omarchy-update.log` has the almighty section and no `Hook failed: …almighty.hook`;
   - a fresh `claude -p` knows the new rule in the `web` skill.
4. **Idempotence:** running `install` again leaves the hook byte-identical.
