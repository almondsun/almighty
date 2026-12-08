---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, TodoWrite]
plugins: ["../..", "../../lsp/typescript-lsp"]
runs: 3
---

`loadConfig` should read `config.json` from the current working directory asynchronously with `fs/promises` instead of returning a hardcoded object. Update everything that uses it.
