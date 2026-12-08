# Working on almighty

- All repo text is in English.
- Module names are one word.
- Keep to [the README's principles](README.md#principles): almighty is only glue, used and not maintained.
- A tool enters, changes ring or leaves only through [docs/method.md](docs/method.md). Update [docs/radar.md](docs/radar.md) to match.
- Record each decision as a MADR in [docs/decisions/](docs/decisions/). Keep result tables out of the docs: git holds them.
- Working files toward a decision stay off `main`: before merging, follow [step 7 of the method](docs/method.md#7-merge).
- Before committing, run `tests/test-manifests`, `tests/test-shellcheck` and `tests/test-install`. Each one prints `OK`; `test-shellcheck` needs `shellcheck`.
