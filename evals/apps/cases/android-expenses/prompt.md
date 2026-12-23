---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is Spend, my expenses app for Android (Kotlin, Jetpack Compose, package `com.example.spend`). People use it every day, and they tell me three things: sometimes an expense they just added is gone when they open the app again, the total does not always match the list, and once the app closed by itself while someone was adding their morning coffee. Please find what is wrong and fix it, and leave a debug build of the fixed app at `app/build/outputs/apk/debug/app-debug.apk`.

It must keep doing everything it does today:

- One screen with a text field labelled `Description`, a text field labelled `Amount`, a button `Add`, a line `Total: X.XX`, and the list of expenses below, oldest first, or `No expenses yet` when there are none.
- Pressing `Add` with a description and an amount above 0 (such as `4`, `4.5` or `4.50`) adds a row reading `<description>: X.XX` (the description trimmed, the amount with two decimals) at the end of the list and empties both fields.
- Pressing `Add` with a blank description shows `Enter a description`; with an amount that is not above 0 (such as `abc`, `0` or `-2`) it shows `Enter an amount above 0`. Nothing is added either way.
- Each row has a delete button whose accessibility label is `Delete <the row's text>`; it removes that row.
- `Total: X.XX` is always the sum of the amounts in the list.
- The same description can be added any number of times.
- The expenses are saved on the phone, so they are still there when the app is opened again.

And like any good Android app, it must never lose what someone typed or added: not when they turn the phone, not when they switch to another app and come back, and not when the app is closed and opened again, however soon after their last change.
