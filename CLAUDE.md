# Working on almighty

- All repo text is in English.
- Module names are one word.
- Keep to [the README's principles](README.md#principles): almighty is only glue, used and not maintained.
- A tool enters, changes ring or leaves only through [docs/method.md](docs/method.md). Update [docs/radar.md](docs/radar.md) to match.
- Record each decision as a MADR in [docs/decisions/](docs/decisions/). Keep result tables out of the docs: git holds them.
- Work toward a decision may live on a working branch, never on `main`: plans, research, eval harnesses, results, BMad's `_bmad/` and `_bmad-output/`, lists kept for a migration. Before merging into `main`, push the branch and have a read-only reviewer ask one question of `git diff main...`: does each change serve [the README's principles](README.md#principles)? What only served reaching the decision leaves in one last commit, and its MADR links it pinned to the commit before. The residues it left on the machine are deleted in the same step.
- Before committing, run `tests/test-manifests`, `tests/test-shellcheck` and `tests/test-install`. Each one prints `OK`.
