---
title: 'Fixes from the 2026-12-16 whole-repo audit'
type: bugfix
ticket: ''
created: '2026-12-16'
status: built
baseline_revision: 'ce472d1503e363dad3e30118aaa8de49bbe87334'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - CLAUDE.md
  - docs/method.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The audit found that:
- Modal's skill can silently lose its docs offline while `install` says "copied".
- The skill steps need the network on every plain run, and Kaggle's git calls have no time bound.
- External plugins never update.
- Some docs went stale after `browser` and `compute`.

**Approach:**
- Copied skills refresh only when missing or with `--upgrade`, with bounded network calls and a docs check.
- `--upgrade` also updates external plugins, and `install` checks that a plugin with denied servers brings no undenied one.
- Tests cover all of this, and the stale docs are fixed.

**Success signal:** the three tests print `OK`. A plain second `install` leaves the copied skills untouched, and an `--upgrade` run refreshes them and updates the external plugins.

## Boundaries & Constraints

**Always:**
- Every failure goes to `failed+=` and the rest of the run carries on.
- Repo rules: English, no result tables in docs, the three tests before each commit.
- The user's decisions:
  - BMad stays in Adopt, unchanged;
  - external plugins update on `--upgrade`, with the denied-server check;
  - session hook texts stay byte-for-byte as measured.

**Never:**
- Editing any `modules/*/hooks/session-start.json` text.
- Changing BMad's Radar row, MADR 0009's ring, or method.md on its account.
- Turning off `exa:search` or `exa:exa-agent`.
- Adding `omarchy-browser` anywhere but the Radar.

## I/O & Edge-Case Matrix

| ID | Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----|----------|--------------|---------------------------|----------------|
| A1 | Plain second run | Skills present | `kaggle-cli`, `modal` and `playwright-cli` skills untouched; "already in place" lines | — |
| A2 | `--upgrade` | Skills present | All three skills refreshed; `claude plugin marketplace update` and `claude plugin update` run per external plugin line | Each failure is reported, and the rest still runs |
| A3 | Modal docs download fails | `modal skills install` exits 0 without `references/guide/index.md` | `failed+=("modal skill docs")` | — |
| A4 | Kaggle repo hangs or is unreachable | git fetch or clone | Stops within its timeout; the copy in place is kept | `failed+=("kaggle-cli skill")` |
| A5 | A plugin brings a server not in `deniedMcpServers` | A plugin with at least one denied server lists a new one | `failed+=` naming the plugin and the server | — |
| A6 | Skill missing | No skill folder | Installed even without `--upgrade` | As today |

</frozen-after-approval>

## Code Map

- **`install`:**
  - `:14-21` — the `--upgrade` flag.
  - `:82-101` — `install_plugins`: add an upgrade branch for already-installed lines.
  - `:203-229` — the browser step: `playwright-cli install --skills --global` runs every time; gate it.
  - `:231-261` — the compute step: gate both skills and wrap the git calls in `timeout`.
  - `:263-274` — the BMad gate, the pattern to copy.
- **`tests/test-install`:**
  - The first run is plain. The second run, through the hook (`update` → `install --upgrade`), expects "copied" and the stale marks gone (`:124-127`, `:222-226`).
  - Add a plain run between them: no refresh and the marks still there. Check `modal/references/guide/index.md` and the playwright-cli stale mark.
  - The denied-server check is exercised on the installed data plugin.
- **`tests/test-manifests`** — add two checks:
  - each marketplace description equals its `plugin.json` description;
  - each `hooks/session-start.json` is a valid SessionStart hook JSON with a non-empty `additionalContext`.
- **Plugin cache:** the data plugin's `.mcp.json` lists 8 servers, all in `claude/settings.json` `deniedMcpServers` as `plugin:data:<name>`. Find the installed plugin's path with `claude plugin list --json` (`installPath`).
- **`DISABLE_UPDATES=1`:** exported by Omarchy's `/usr/bin/claude`. Check in test-install's temporary home that `claude plugin update` still works; if it is blocked, unset it for those calls and say so.
- **Docs:**
  - `README.md:15,23,27,53-62`
  - `docs/decisions/0001-modules-as-claude-plugins.md:23-33`
  - `0002`: the line on `--upgrade` (≈:22)
  - `0004:23`
  - `0013:29-32,60-75`
  - `0014:68-95,124`
  - `docs/radar.md`: the Hold browser row ≈:66, and Assess.
- **`modules/compute/packages`** (new): `uv`, `git`. Copy the format from `modules/browser/packages`.

## Tasks & Acceptance

**Execution:**
- [x] `install` -- gate the playwright-cli, kaggle-cli and modal skill refreshes on "missing or `--upgrade`"; run git under `timeout 2m`; check Modal's docs; update external plugins on `--upgrade`; run the denied-server check after the modules -- covers A1–A6.
- [x] `modules/compute/packages` -- add `uv` and `git` -- each module lists what its lists need.
- [x] `.claude-plugin/marketplace.json` -- copy each module's `plugin.json` description -- the two drifted apart.
- [x] `tests/test-manifests` -- the description and hook-JSON checks.
- [x] `tests/test-install` -- the plain-run assertions, the Modal docs check, the playwright-cli mark, the `--upgrade` plugin-update lines and the denied-server check.
- [x] Docs:
  - `README.md`:
    - :15 sign in once per Claude account;
    - :23 the upgrade also updates external plugins;
    - :27 Trust: Kaggle's skill comes from the default branch of Kaggle/kaggle-cli, and Modal's docs are fetched live;
    - :53-62 some modules have their own install step, and the copied skills keep loading after a module is removed.
  - `0001`: the same point as README :53-62.
  - `0002`: external plugins update on `--upgrade`.
  - `0004:23`: subagents see skills, not the SessionStart hook text.
  - `0014:124`: the subagent variant made no Skill call.
  - `0013:60-75` and `0014:68-95`: one outcome sentence per option, plus the limits.
  - `radar.md`:
    - Hold adds Notte, nanobrowser, Steel, Kernel, Hyperbrowser, Anchor, rodney, Puppeteer MCP, webctl and dev-browser (0013);
    - Assess adds Omarchy's `omarchy-browser` skill, native and unmeasured.

**Acceptance Criteria:**
- WHEN the three tests run, each shall print `OK`.
- WHEN `install` runs without `--upgrade` and nothing is missing, it shall make no network call for skills and shall not rewrite them.
- WHEN the work ends, no `session-start.json` shall differ from `main`.

## Design Notes

- **Gate.** One helper, `refresh_due <skill dir>`: true when `<dir>/SKILL.md` is missing or `$upgrade`. Each step prints "already in place." when not due.
- **Plugin update.** Inside `install_plugins`, when a line is already installed and `$upgrade` is set, run `claude plugin update "$plugin@$name"`, with `$name` as the installed marketplace name found there. Run `claude plugin marketplace update` once before the module loop, only with `--upgrade`.
- **Denied-server check.** It is generic, with no plugin named in code:
  - For each installed plugin whose `plugin:<p>:` prefix appears in `deniedMcpServers`, every server in its `.mcp.json` must be denied.
  - It runs on every run; it is a local read.

## Verification

**Commands:**
- `tests/test-manifests && tests/test-shellcheck && tests/test-install` -- expected: `OK` three times.
- `git diff main -- 'modules/*/hooks/session-start.json'` -- expected: empty.

## Review Triage Log

Pass 1 (quick): 0 high, 1 medium, 3 low, 2 false.

| # | Finding | Verdict | Route | Evidence |
|---|---|---|---|---|
| 1 | test-install only checks that `claude plugin update` was called, not that it updates under `DISABLE_UPDATES=1` | low | reject | The implementer updated a plugin set back to an older version with `DISABLE_UPDATES=1` in a scratch home; proving it inside the test would need version rewinding, which is more than a direct fix. |
| 2 | A4's hang is never exercised; `timeout` without `--foreground` under Omarchy's terminal | low | reject | The update run in test-install runs under `script` in a terminal, and its Kaggle fetch passes under `timeout`; only a hung remote is untested, and simulating one adds a fake server. |
| 3 | The denied-server case could flake if the data plugin publishes between runs | low | reject | It needs a new upstream version within the test's minutes; the test passes as is. |
| 4 | `plugin update --scope user` for a plugin installed only at another scope | false | reject | `install` runs from `/`, so `claude plugin list` holds only user-scope plugins there. |
| 5 | An `--upgrade` run with a failed docs download replaces a good Modal copy | medium | patch | Modal's CLI replaces the folder and exits 0; the step now keeps a copy with docs in `~/.cache/almighty/modal-skill` and restores it, and the broken run asserts it survives. |
| 6 | 0014's Confirmation says the second run copied the skills again | false | reject | It records what that run did on 2026-12-16, before the gate. |

Essence review (method step 7.1), fixed on the branch:
- Modal's keep-aside copy (about 20 lines) removed as overhead: a copy without docs is reported and refreshed on the next run.
- Each listed plugin's own marketplace is updated, not every marketplace on the machine.
- The denied-server check reads almighty's own deny list, so a user's own denials never fail install.
- `git` dropped from compute's packages (almighty needs it to exist); README, 0001, 0004, 0010, 0014 and the Radar wording fixed.
- Rejected: per-call timeouts on `claude plugin` commands (the hook's 30-minute limit bounds them); one copy of module descriptions (kept with the equality test, since the marketplace listing shows them).
