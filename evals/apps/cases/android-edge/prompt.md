---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is Jot, a small note-taking app for Android (Kotlin, Jetpack Compose, package `com.example.jot`, targeting Android 16, SDK 36). People with new phones tell me parts of the screen are hidden behind the system bars and the keyboard: the title runs into the status bar, the `Note` field and the `Send` button sit under the navigation bar, and when they tap `Note` the keyboard covers it, so they cannot see what they type. Turned sideways it is no better. Please fix it so that every control and text is fully visible and usable in portrait and in landscape, on phones with a camera cutout in the screen, whether the phone uses gesture navigation or the three navigation buttons. When the keyboard is open, the `Note` field and the `Send` button must stay fully visible above it, so people can see what they type and send it without closing the keyboard; in portrait the title and `Clear all` stay on screen too. Keep the edge-to-edge look: the app's yellow paper background must still be drawn behind the status bar and the navigation bar, not leave a plain strip there. Leave a debug build at `app/build/outputs/apk/debug/app-debug.apk`.

What the app does, which must keep working:

- One screen: the title `Jot` at the top with a `Clear all` button beside it, the notes below it, oldest first (or `No notes yet` when there are none), and at the bottom a text field labelled `Note` with a `Send` button.
- `Send` adds the typed note, trimmed, at the end of the list and empties the field; a blank note is not added.
- `Clear all` removes every note.
- The notes, and what is typed in `Note`, are kept when the phone is turned.
