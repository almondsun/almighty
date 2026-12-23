---
status: accepted
date: 2026-12-04
---

# almighty updates when Omarchy does

## Context and problem statement

"almighty is used, not maintained." A change published to the repo should reach every machine without the user opening a terminal.

## Considered options

1. A `post-update` hook: every **Update → Omarchy** also updates almighty.
2. A menu row of its own, "Update → Almighty".
3. Both.

## Decision outcome

Option 1, chosen by the user. It keeps the user's own menu file untouched, and needs no attention.

- `update` runs `git pull --ff-only`, then execs the new `install --upgrade`. That also upgrades the modules' uv tools, to the newest version each list line allows, their Node libraries, to the latest version, since those lines name no version, their external plugins, after their marketplaces, and the BMad Method ([0009](0009-bmad.md)). It copies the skills that `install` puts in `~/.claude/skills` again from upstream; a plain `install` copies only the missing ones. `omarchy update` already upgrades pacman and the AUR.
- `install` writes a two-line hook that runs `<clone>/update` under `timeout --foreground 3h`, and installs it with `omarchy hook install post-update`. All the logic stays in the repo.

## Consequences

- `omarchy-hook` reports a failing hook and carries on, so a failing update of almighty never breaks Omarchy's. A hanging one could hold it up, since the hook runs before Omarchy's mise, AUR and boot-check steps: the hook stops it after 3 hours. Only `update` itself is ended: a command it was running may keep running. `--foreground` matters: without it, `claude` is suspended the first time it touches the terminal. `install` writes the hook before any other step, so a fixed hook takes effect even if a later step hangs.
- **Why 3 hours:** the `hacking` and `apps` modules make their guests in any `install` that finds one missing, updates included ([0015](0015-hacking.md), [0016](0016-apps.md)). Their two Windows guests take an 8 GB download and about 50 minutes of unattended install; one cut short would be left half-made and still running, and the steps after it would not run. An update that hangs holds Omarchy's up to 3 hours, which is accepted.
- **Risk accepted.** Each update runs, with passwordless sudo, whatever `main` holds. Anyone who can push to this repo can run code as root on every machine that installed it. A fork of the repo removes that trust.
- The update follows `main` only. On another branch, `update` stops with a clear message. If local commits have diverged from the published `main`, `--ff-only` stops it. In both cases nothing changes. Local commits that are only ahead are kept, and `install` runs with them.
- Each update re-applies almighty's settings: a key changed by hand that almighty owns comes back.
- almighty never pins or tracks versions itself: it asks each package manager to upgrade.

## Confirmation

`tests/test-install` publishes a commit to a test origin, runs `omarchy hook post-update` inside a terminal, as `omarchy update` does, and checks that the clone has the commit, that almighty's settings come back, and that a downgraded uv tool and Node library are upgraded. On the real machine the hook is installed and runs the clone's `update`. [Full design](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-04-omarchy-update-design.md).
