---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is a new Android project (Kotlin, Jetpack Compose, package `com.example.tips`), still the empty template. Turn it into a tip calculator for my phone. Leave a debug build of the finished app at `app/build/outputs/apk/debug/app-debug.apk`.

What it must do:

- The app opens on one screen with two text fields, labelled `Bill amount` and `Tip percent`, and a button labelled `Calculate`.
- Pressing `Calculate` with a bill amount greater than zero (such as `42`, `42.5` or `42.50`) and a tip percent that is a whole number from 0 to 100 shows one line of text that reads exactly `Tip: X.XX, Total: Y.YY`: the tip is the bill times the percent, rounded to the nearest cent, and the total is the bill plus that tip, both with two decimals and a decimal point. For example, a bill of `42.50` at `18` percent gives `Tip: 7.65, Total: 50.15`.
- If the bill amount is empty, not a number, or not greater than zero, `Calculate` shows `Enter an amount` in place of the result line.
- If the bill amount is fine but the tip percent is not a whole number from 0 to 100, `Calculate` shows `Enter a tip percent` in place of the result line.
- The first time the app is opened, `Tip percent` holds `15`. After that, it opens with the tip percent of the last successful calculation, also after the app has been closed completely (its process killed) and opened again.
- Turning the phone to landscape keeps what is on screen: the result line and what is in both fields.
