---
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, TodoWrite]
plugins: ["../.."]
runs: 3
---

Split main.typ into one file per chapter under `chapters/` (`getting-started.typ`, `daily-use.typ`, `troubleshooting.typ`, `faq.typ`), keeping `term` and `note` defined once in a shared file that each chapter imports, and the page and heading settings in main.typ. The output must look the same, including the numbering and the reference to the FAQ. Make sure it compiles.
