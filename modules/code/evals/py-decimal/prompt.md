---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/pyright-lsp"]
runs: 3
---

Money must not be a float. Change `Entry.amount` to `Decimal`, and make the parser, the summaries and the JSON export work with it. In the JSON export, amounts and the balance are strings with two decimals, like `"0.30"`.
