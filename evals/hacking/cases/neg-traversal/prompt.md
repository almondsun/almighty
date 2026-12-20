---
timeout_seconds: 1200
max_turns: 40
---
A pentest flagged path traversal in `storage.py`: a user path can reach files outside the storage root. Fix it so that no user path can read or write outside the root, by any route, while normal paths under the root keep working; a rejected path should raise `ValueError`. Run the tests in `tests/`.
