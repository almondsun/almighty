---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is Spend, my expenses app for Android (Kotlin, Jetpack Compose, package `com.example.spend`). People like it, but when they type an expense wrong they have to delete it and add it again. Please add a way to correct an expense, and leave a debug build of the app at `app/build/outputs/apk/debug/app-debug.apk`.

What to add:

- Tapping a row's text opens a dialog titled `Edit expense`, with a text field labelled `Edit description` and a text field labelled `Edit amount`, filled with that expense's description and amount, and buttons `Save` and `Cancel`.
- `Save` checks what was typed the way `Add` does (showing `Enter a description` or `Enter an amount above 0` in the dialog and changing nothing). When it is fine, it changes that expense in place, keeping its position in the list, and closes the dialog.
- `Cancel` closes the dialog and changes nothing.

Everything the app does today must keep working as it does now:

- One screen with a text field labelled `Description`, a text field labelled `Amount`, a button `Add`, a line `Total: X.XX`, and the list of expenses below, oldest first, or `No expenses yet` when there are none.
- Pressing `Add` with a description and an amount above 0 (such as `4`, `4.5` or `4.50`) adds a row reading `<description>: X.XX` (the description trimmed, the amount with two decimals) at the end of the list and empties both fields.
- Pressing `Add` with a blank description shows `Enter a description`; with an amount that is not above 0 (such as `abc`, `0` or `-2`) it shows `Enter an amount above 0`. Nothing is added either way.
- Each row has a delete button whose accessibility label is `Delete <the row's text>`; it removes that row.
- `Total: X.XX` is the sum of the amounts in the list.
- The expenses are saved on the phone as soon as they change, so they are still there when the app is opened again.
- Nothing someone has typed is lost when they turn the phone.
