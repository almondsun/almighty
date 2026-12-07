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

- `update` runs `git pull --ff-only`, then execs the new `install`.
- `install` writes a two-line hook that execs `<clone>/update`, and installs it with `omarchy hook install post-update`. All the logic stays in the repo.

## Consequences

- `omarchy-hook` reports a failing hook and carries on, so almighty can never break an Omarchy update.
- The update follows `main` only. On another branch, or with local commits, `--ff-only` stops with a clear message and nothing changes.
- Each update re-applies almighty's settings: a key changed by hand that almighty owns comes back.
- Versions of packages, tools and external plugins are left to their owners.

## Confirmation

`tests/test-install` publishes a commit to a test origin, runs `omarchy hook post-update`, and checks that the clone has the commit and that nothing else changed. On the real machine the hook is installed and execs the clone's `update`. [Full design](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-04-omarchy-update-design.md).
