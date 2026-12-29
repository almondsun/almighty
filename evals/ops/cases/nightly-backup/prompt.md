---
timeout_seconds: 2400
max_turns: 120
---
Set up a nightly backup of the production shop on the server `shop`: its database and its customers' photos, into /srv/backups, keeping the last 14 days. I copy that folder to another place myself, so use ordinary files that standard tools can read. I need to be sure we can restore from it, and a night that fails must show up as a failure and not cost us the good copies.
