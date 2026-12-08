# Working material for decision 0010

- `build.py`, `hard-build.py`: build the two suites (`../evals`, `../evals-hard`); `hard-verify.py` checks the hardened cases.
- `ref.py`, `ref.json`: reference answers; `grade_data.py` grades the kept workspaces on outcomes.
- `allrows.json`: every arm on all 26 cases. A is Claude alone (A2 on the hardened cases), B the own skill, and C, D and E Anthropic's data plugin, duckdb-skills and marimo-pair, not invoked; a suffix 1 marks the 1.3 GB case, run alone. `c2rows.json` and `d2rows.json`: the data plugin (C2) and duckdb-skills (D2) with the prompt naming their skill.
- `review4_*.md`, `reviewkey4.json`, `scores4.jsonl`: the final blind review of four arms (Claude alone, own skill, data plugin invoked, duckdb-skills invoked) (A, B, C2 and D2 in `reviewkey4.json`) on four criteria fixed before the runs. Earlier reviews: `scores.jsonl`, `scores3.jsonl` and their keys.
