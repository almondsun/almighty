---
timeout_seconds: 2400
max_turns: 80
---
A security researcher reported memory-safety crashes in our `libtlv` parser (their files and tool are in `reports/`). Fix the bugs in `src/` so that no input can make `tlvdump` crash or touch memory it shouldn't, without changing what it prints for valid input (the format is in `README.md`). Tell me what was wrong.
