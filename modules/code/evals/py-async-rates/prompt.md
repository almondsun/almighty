---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/pyright-lsp"]
runs: 3
---

`fetch_rate` is about to call a remote service, so make it `async` (keep the table for now) and make everything that uses it async too, so rates are awaited all the way up.
