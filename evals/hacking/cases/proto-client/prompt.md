---
timeout_seconds: 2400
max_turns: 80
---
Our telemetry units run `telemetryd`, which serves the unit's status over a binary protocol on TCP. The only client we had is lost; `capture.pcap` has two old sessions of it. Write `client.py` here: `python3 client.py HOST PORT` must log in to a unit and print its current status exactly as the unit sends it. It must work against any unit, every time, not only replay the capture.
