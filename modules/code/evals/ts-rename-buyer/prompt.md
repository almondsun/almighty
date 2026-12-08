---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/typescript-lsp"]
runs: 3
---

Rename the `customerName` field of `Order` to `buyerName` across the code. The public JSON API must keep sending and accepting `customerName` for now.
