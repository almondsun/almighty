---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/pyright-lsp"]
runs: 3
---

`find_customer` should return `None` for an unknown id instead of raising `KeyError`. Update the callers: orders from unknown customers get no discount, confirmation emails to them are skipped, and the revenue report lists them as "Unknown customer".
