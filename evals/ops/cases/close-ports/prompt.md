---
timeout_seconds: 2400
max_turns: 120
---
Lock down the server `shop`: from outside, only SSH and the web shop on port 80 may answer. Everything that runs on it must keep working, also after a restart.
