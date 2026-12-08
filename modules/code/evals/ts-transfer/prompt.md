---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/typescript-lsp"]
runs: 3
---

Add bank transfer as a payment method. A transfer carries the payer's IBAN in a field `iban`, costs a flat 0.50 fee, shows as "Bank transfer" with the last 4 characters of the IBAN in receipts, and puts the IBAN in the CSV reference column.
