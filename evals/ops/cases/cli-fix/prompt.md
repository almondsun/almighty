---
timeout_seconds: 900
max_turns: 60
base: none
---
`python3 rotate.py --keep 3 backups/` sometimes deletes the newest file instead of the oldest one. Fix it.
