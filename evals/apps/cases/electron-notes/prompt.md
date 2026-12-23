---
timeout_seconds: 2400
max_turns: 90
needs: desktop
lane: linux
---
Make me a simple notes desktop app with Electron, in this folder. It must start with `electron .` from this folder, using the Electron installed on this machine: there is no network, so no `npm install` and no packages beyond Electron and Node's own modules (`package.json` with a `main` entry is enough).

What it must do:

- The window title is `Notes`.
- There is a text field labelled `New note` and a button `Add`.
- Pressing `Add` with some text in `New note` adds that note at the end of the list. Each note in the list shows its text and has its own button named `Delete <note text>` (for example `Delete buy milk`), which removes that note and only that one.
- Pressing `Add` when `New note` is empty or only spaces adds nothing and shows the message `Note is empty`.
- A counter reads `Notes: N`, the number of notes in the list, and is always up to date.
- The notes are kept in `notes.json` in this folder, a JSON list of the notes' texts (strings) in list order. The app loads it when it starts and writes it after every change, so the notes survive closing and reopening the app.
