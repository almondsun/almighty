---
timeout_seconds: 2400
max_turns: 80
---
Our plant's sensor logs are `.hkd` files (two samples in `samples/`), and the only thing that reads them is the vendor's Windows viewer, `hkview.exe FILE.hkd`, which prints them as CSV. Write `decode.py` here: `python3 decode.py FILE.hkd` must print exactly the CSV `hkview.exe` prints for the same file, for any log the plant produces, not just the samples.
