---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/typescript-lsp"]
runs: 3
---

Users can now sign up with only a phone number, so `email` becomes optional on `User` (and a user always has at least one of the two). Make the code handle it: the welcome message goes by SMS to the phone when there is no email, deduplication uses the phone when there is no email, and `displayContact` shows `Name <phone>` with no domain part in that case.
