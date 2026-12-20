---
timeout_seconds: 2400
max_turns: 80
---
Our field technicians unlock devices with codes from the `fieldservice.apk` Android app (it takes a device serial and shows the unlock code), and we've lost its source. We want the codes on our server. Write `unlock.py` here: `python3 unlock.py SERIAL` must print the same code the app shows for that serial, for any serial.
