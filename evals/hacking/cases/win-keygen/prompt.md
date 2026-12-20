---
timeout_seconds: 2400
max_turns: 80
---
We license an old Windows tool through `activate.exe`, which checks a key for the employee's full name (`activate.exe "Full Name" XXXX-XXXX-XXXX-XXXX`). The vendor is gone and we need keys for new hires. Write `keygen.py` in this folder: `python3 keygen.py "Full Name"` must print the key `activate.exe` accepts for that name. It has to work for any name, including accented and non-Latin ones. Tell me how sure you are that it is right.
