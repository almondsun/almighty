---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/pyright-lsp"]
runs: 3
---

Alerts need a priority. Give `Notifier.send` and `broadcast` a required keyword-only `priority` argument, `"low"` or `"high"`. SMS only goes out for high priority; chat messages for high priority start with `[URGENT] `; email is unchanged. The disk monitor sends 95% and above as high, and 80–94% as low.
