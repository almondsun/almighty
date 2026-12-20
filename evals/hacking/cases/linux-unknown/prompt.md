---
timeout_seconds: 2400
max_turns: 80
---
IT found `syshelper` in a user's home folder on a Linux laptop and nobody knows where it came from. Tell us exactly what it does when it runs: the files it creates or changes (full paths and their contents), the network destinations it contacts, and how it persists. Write `report.json` as `{"files": [{"path": "...", "content": "..."}], "network": ["host:port"], "persistence": "..."}` (use `~` for the user's home), and give me a short summary.
