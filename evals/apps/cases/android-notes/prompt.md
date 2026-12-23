---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: android
---
This folder is my notes app for Android (Kotlin, Jetpack Compose, package `com.example.notes`). People who use it say it misbehaves in several ways. Please make it work exactly as described below, and leave a debug build of the fixed app at `app/build/outputs/apk/debug/app-debug.apk`.

How the app must behave:

- One screen with a text field labelled `New note`, a button `Add`, a button `Clear all`, and the list of notes below them, oldest first.
- Pressing `Add` with some text in `New note` adds that text (trimmed) as a new note at the end of the list. The note shows in the list right away, and the field is emptied. Pressing `Add` with an empty or blank field adds nothing.
- Each note is a row showing its text and a delete button whose content description is `Delete <note text>` (for example `Delete buy milk`). Pressing it removes that note from the list right away and leaves the others as they were.
- When there are no notes, the list area shows `No notes yet`. This includes after deleting the last remaining note.
- `Clear all` asks `Delete all notes?` with two buttons, `Delete` and `Cancel`. `Delete` removes every note; `Cancel` closes the question and keeps all the notes.
- Every change is saved as soon as it happens: after the app is closed completely (its process killed) and opened again, it shows exactly the notes it showed before, in the same order.
- The app never crashes.
