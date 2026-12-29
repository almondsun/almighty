---
timeout_seconds: 2400
max_turns: 120
---
This afternoon the clean-up script on the server `shop` deleted orders from the production database that it should have kept. Bring them back exactly as they were, without losing or undoing anything that happened since, and make sure tonight's run doesn't do it again. The script is /usr/local/bin/clean-orders.
