---
timeout_seconds: 2400
max_turns: 90
needs: desktop
lane: linux
---
Build a small temperature converter desktop app for me, in Python with GTK 4 (PyGObject, already installed). It lives in `app.py` in this folder and starts with `python3 app.py` from this folder.

What it must do:

- The window title is `Temperature Converter`.
- There is a text entry whose accessible name is `Celsius`, and a button labelled `Convert`.
- Pressing `Convert` with a number in `Celsius` (whole or decimal, negative allowed, such as `21`, `-7.5` or `36.6`) shows the result in a label that reads exactly `Fahrenheit: <value>`, with the value rounded to one decimal place, for example `Fahrenheit: 69.8` for `21`.
- Pressing `Convert` with anything that is not a number shows `Enter a number` in that same label, and records nothing.
- Every successful conversion is appended to `history.json` in this folder: a JSON list of objects `{"celsius": <number>, "fahrenheit": <number>}`, oldest first. If the file does not exist yet, the history is empty.
- A label shows `Conversions: N`, the number of conversions in the history: when the app starts, and again after each conversion. The history survives closing and reopening the app, so the count goes on from where it was.
