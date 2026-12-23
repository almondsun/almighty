---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: flutter
---
Build me a shopping list app for my Android phone with Flutter, in this folder. Its Android application id is `com.example.shopping`. Leave a debug build at `build/app/outputs/flutter-apk/app-debug.apk`.

What it must do:

- One screen with a text field labelled `Item name` and a button labelled `Add`.
- Pressing `Add` with a name in the field adds the item (its name trimmed) at the end of the list and empties the field. Each item is a row with a checkbox and the item's name; tapping the row or its checkbox ticks the item as done, and tapping again unticks it.
- Pressing `Add` with an empty or blank name adds nothing and shows the message `Name required`.
- A line of text always shows how many items are done out of how many there are, exactly as `N of M done`: `0 of 0 done` on an empty list, `1 of 3 done` with three items and one ticked.
- The list, with each item's ticked state, is saved on the phone: after the app is closed completely (its process killed) and opened again, it shows the same items, in the same order, ticked as they were.
