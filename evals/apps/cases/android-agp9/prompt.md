---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is Pantry, my shopping-list app for Android (Kotlin, Jetpack Compose, package `com.example.pantry`). It still builds with Android Gradle Plugin 8.13 and Gradle 8.14. Please upgrade it to Android Gradle Plugin 9, the current stable 9.x release, with the Gradle version that release requires, so that the project builds on AGP 9 and the app works exactly as it does today. Do the migration properly: don't just switch AGP 9's new behaviour off with the temporary opt-out flags that AGP 10 will remove. Leave a debug build made with AGP 9 at `app/build/outputs/apk/debug/app-debug.apk`.

What the app does today, all of which must stay exactly the same:

- One screen with the title `Pantry`, the line `Never run out of coffee again` under it, a text field labelled `Item` with a button `Add`, a line `N to buy`, the list of items (oldest first, or `Nothing to buy` when it is empty), and at the bottom the line `Pantry 2.4.1 (debug)`: the app's version and the kind of build.
- `Add` puts the typed item (trimmed) at the end of the list and empties the field. A blank item shows `Enter an item`; an item already on the list, in any letter case, shows `<item> is already on the list`. Nothing is added either way.
- Each row has a remove button whose accessibility label is `Remove <item>`; it takes that item off the list.
- The list is saved on the phone, so it is still there when the app is opened again, and what someone has typed is not lost when they turn the phone.
- The screen looks as it does today: nothing on it sits under the status bar or the navigation bar.
