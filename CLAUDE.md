# Working on almighty

- All repo text is in English.
- Module names are one word.
- almighty is only glue: no logic that an upstream tool already provides.
- A tool enters, changes ring or leaves only through [docs/method.md](docs/method.md). Update [docs/radar.md](docs/radar.md) to match.
- Record each decision as a MADR in [docs/decisions/](docs/decisions/). Keep result tables out of the docs: a module's eval suite lives in its `evals/`, and git holds the rest.
- Plans are working files: do not commit them.
- Before committing, run `tests/test-manifests`, `tests/test-shellcheck` and `tests/test-install`. Each one prints `OK`.
