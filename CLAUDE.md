# Working on almighty

- All repo text is in English.
- Module names are one word.
- Keep to [the README's principles](README.md#principles): almighty is only glue, used and not maintained.
- A tool enters, changes ring or leaves only through [docs/method.md](docs/method.md). Update [docs/radar.md](docs/radar.md) to match.
- Record each decision as a MADR in [docs/decisions/](docs/decisions/). Keep result tables out of the docs: git holds them.
- Plans are working files: do not commit them.
- Before committing, run `tests/test-manifests`, `tests/test-shellcheck` and `tests/test-install`. Each one prints `OK`.
