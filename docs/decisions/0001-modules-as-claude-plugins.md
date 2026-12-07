---
status: accepted
date: 2026-12-04
---

# Modules are Claude plugins in the repo's own marketplace

## Context and problem statement

almighty adds capabilities to Claude Code one module at a time. Each module needs a skill or settings of its own, and often external plugins, packages and tools. How should a module be packaged, installed, turned on and off, and removed, with as little glue as possible?

## Considered options

1. One Claude plugin per module, listed in a marketplace that is this repo.
2. Folders of lists and skills, linked by hand.
3. A single plugin holding everything.
4. One repository per module.

## Decision outcome

Option 1. The Claude plugin system already installs, enables, disables and removes plugins, so almighty only lists what each module needs:

- A module is `modules/<name>/`, with `.claude-plugin/plugin.json` and optional lists, one item per line: `packages`, `aur-packages`, `mise-tools`, `uv-tools`, `npm-packages` and `plugins`.
- `install` reads every list with the same small functions, in that order, so binaries come before the plugins that use them.
- A failed item is reported at the end, and the rest still install.

Option 2 needs custom logic to enable and clean up. Option 3 is all or nothing. Option 4 multiplies the maintenance.

## Consequences

- Updating is `git pull`: Claude loads almighty's plugins straight from the clone.
- `claude plugin disable <module>@almighty` turns a module off. It does not touch the external plugins the module installed.
- A module removed from the repo is uninstalled on the next `install`. Its packages and tools stay.
- The clone that last ran `install` is the source: running it from another checkout installs that checkout's modules and uninstalls the ones it lacks.
- Lessons kept from building it:
  - Missing `packages` go to one pacman transaction. One per package would rerun the TeX hooks about 190 times.
  - AUR builds run with `/usr/bin` first on `PATH`.
  - `install` runs from `/`, so an untrusted `mise.toml` in the current directory cannot break it.
  - "Already installed" means installed from the listed marketplace, matched by name or by GitHub URL.
  - `settings.json` is written atomically, through its symlink target when it is one, and keeps its mode.
  - Node libraries go under `~/.local` behind a `~/.node_modules` link. That is the only place `require()` finds them from any directory without sudo.

## Confirmation

`tests/test-install` installs into a throwaway home twice, with an `edge` fixture and a `broken` fixture. It checks the lists, the failure report, the marketplace match and the atomic settings write. Full designs: [modules and web](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-04-modules-and-web-design.md), [install fixes](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-05-install-minors-design.md).
