---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/typescript-lsp"]
runs: 3
---

Prices must show their currency. Change `formatPrice` to take the currency as a second, required argument and format as `€7.50` for EUR, `$12.00` for USD, and `COP 20,000` for COP (no decimals, comma thousands). Pass each product's currency wherever it is called. The invoice total should read like `Total: €15.00`, without repeating the currency code at the end.
