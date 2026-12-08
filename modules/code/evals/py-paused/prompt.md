---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/pyright-lsp"]
runs: 3
---

Add a paused state for subscriptions (value `"paused"`). A paused subscription is not charged, shows as "Paused", can be resumed to active or cancelled, and an active one can be paused. Cancelled stays final.
