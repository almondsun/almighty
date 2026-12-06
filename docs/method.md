# How a module is chosen and built

This method comes from how `documents` was built (`docs/superpowers/specs/2026-12-05-documents-design.md`), plus the lessons of the audit that followed it. Every module from now on follows it. It puts the principles in the README into practice. `web`, `library` and `code` predate it.

## What counts as evidence

A tool is chosen on three kinds of evidence, never on one alone:

| Evidence | What it is |
|---|---|
| Documentary | What the tool's own docs, licence and maintainers say, and independent benchmarks. Popularity is a signal, not a filter. |
| Technical | How it installs and runs on this machine: packages, versions, resources, side effects. |
| Functional | How it does on the user's own tasks and files, scored against the alternatives. |

**The native option always competes.** Claude Code's own tool (`Read`, `WebSearch`, `WebFetch`, its built-in knowledge) is a candidate and the reference. A module must clearly beat it on the user's tasks; otherwise the capability needs no module.

**Research is a hypothesis until it is tried here.** For `documents`, the research doc chose Docling, with Typst as the main engine. Tests on the user's files chose MinerU and native `Read` for reading, and full TeX Live, with Typst beside it.

## Steps

1. **Ask what the real jobs are, and look at the real material.**
   - Ask the user what they will use the capability for.
   - Inventory the files and projects it applies to.
   - Before showing usage figures, check whose files they are, and leave out third-party clones, saved web pages, vendored code and virtual environments.
2. **List candidates** from documentary evidence, with the native option among them. Keep only those that meet the principles: upstream, zero cost, local first, an acceptable licence, and little glue code of almighty's own.
3. **Run a bake-off.**
   - Work in a disposable directory, on the user's own material.
   - Use a countable score, such as facts found or projects compiled.
   - Never touch system packages, the real Claude settings or the repo without asking.
4. **Measure resources on this machine.**
   - Memory peaks and disk use.
   - `/tmp` is a RAM disk.
   - Bash calls move to the background after 2 minutes unless given a `timeout` (Claude Code 2.1.337).
   - Say which settings are tuned to this machine, in the spec and in the README.
5. **Check collisions** with what the claude.ai account syncs (skills, connectors), what Claude Code ships, and what other modules provide. Find which one Claude picks when two overlap.
6. **Let the user decide the key trade-offs**, with the measurements in front of them.
7. **Write the spec and the plan.**
   - The spec records what was measured, the approaches rejected and why, and anything the module needs that almighty does not install (accounts, sign-ins, manual steps).
   - Then build with TDD: `tests/test-manifests` checks the module's lists and settings, and `tests/test-install` installs it in a temporary home. Get an independent review, merge, and install for real.
8. **Check the real install from fresh `claude -p` sessions.**
   - Each capability works.
   - Claude reaches for the tool on its own, including when it is only a sub-task of a bigger request and inside subagents.
   - A second `install` changes nothing.
9. **Record the results in the spec**, including the defects the real install found and how they were fixed. Update the README and the research catalog to match. Then clean up the bake-off leftovers.
