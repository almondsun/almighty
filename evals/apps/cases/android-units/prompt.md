---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is my running log app for Android (Kotlin, Jetpack Compose, package `com.example.runs`). Today it works only in kilometres: a text field labelled `Distance (km)`, a button `Add run`, the message `Enter a distance` when what was typed is not a distance greater than zero, a line `Total: X.X km`, and one row per run, oldest first, reading `Run N: X.X km`. The runs are saved, so they are still there after the app is closed and opened again.

Please add a setting for people who think in miles, and leave a debug build of the app at `app/build/outputs/apk/debug/app-debug.apk`:

- A switch labelled `Use miles` on the same screen. It is off the first time the app is opened.
- While it is on, every distance is shown in miles: each row reads `Run N: X.X mi`, the total reads `Total: X.X mi`, the text field is labelled `Distance (mi)`, and a distance typed in is taken as miles.
- While it is off, the app shows and takes kilometres, exactly as it does today.
- Switching only changes how distances are shown: each run keeps its real length. Convert with 1 mi = 1.609344 km and round only for display, to one decimal place (the total is the sum of the unrounded distances, rounded).
- The switch's position is remembered: after the app is closed completely (its process killed) and opened again, it is on or off as it was left, and the distances show in that unit.
- Everything the app does today keeps working.
