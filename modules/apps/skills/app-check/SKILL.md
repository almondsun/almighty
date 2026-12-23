---
name: app-check
description: How to finish work on an app with a user interface (Android, Flutter, Linux desktop, Electron, Godot, Windows) so that every stated requirement is checked in the running app, the way a user would meet it.
---

# Checking an app

Code that builds is not done. Before you report an app as done, run it and use it as its user would, on its own platform.

1. **List the requirements.** One line per requirement in the request: each control and its exact label, each message, each format, what must survive closing and reopening the app, a rotation or a resize. Keep the list; it is what you check.
2. **Build, install and launch** on the platform:
   - Android and Flutter: the emulator `medium_phone` (start it headless), install, launch; read the screen through its UI tree (`android layout`, `android screen capture`), act with `android input`; read crashes in `adb logcat`.
   - Linux desktop (GTK, Qt, Electron): `omarchy agent computer launch`, then `controls`, `press`, `read`; launch Electron with `--force-renderer-accessibility` so its controls are listed.
   - Godot: run the scene headless with a small test script that feeds input actions over frames and prints the state.
   - Windows: a clone of `apps-windows`; what needs its desktop session (launching the app, `winapp ui`, `Add-AppxPackage` for an MSIX package) runs through `C:\lab\desk.ps1`: over SSH alone it fails. `limactl shell` mangles quoted arguments: run PowerShell as `powershell -NoProfile -EncodedCommand <base64 of the UTF-16LE script>`. If the guest is missing or its evaluation has expired (about 180 days), tell the user: `limactl delete -f apps-windows`, then `~/.local/share/almighty/install`, makes it again in about 35 minutes.
3. **Check every line** through the running app, not the code: type the inputs, press the buttons, read the result; try an invalid input; close the app and open it again; rotate or resize. A requirement you did not see working is not done.
4. **Check apart from building.** When the build is done, go through the list again from the start against a fresh launch, as a reviewer who did not write the code. Fix what fails and check again.
5. **Leave nothing running**: uninstall your app from `medium_phone`, which other work shares, and stop it (`adb emu kill`), close the app's windows (`omarchy agent computer windows --json` gives each one's `pid`: end the ones you opened), delete guest clones you made. Leave the app's data where the request says.

In your report, say what you checked and how, and anything you could not check.
