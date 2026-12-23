# Writing a case (working file: leaves with the eval)

A case is `cases/<name>/`:
- `prompt.md`: front matter, then the task as a user would write it.
  - Front matter keys: `timeout_seconds` (default 2400), `max_turns` (default 90), `needs` (one of `android`, `desktop`, `godot`, `windows`, `none`), `lane` (`android`, `flutter`, `linux`, `godot`, `windows`, `control`).
  - The prompt gives the exact names the grader uses: control labels or accessible names, resource ids or test tags, window titles, file paths, package ids. A failure must be the agent's, never the grader's guess.
  - Every check traces to a sentence of the prompt or to a named item of an external guideline the prompt invokes in plain words (such as "nothing the user entered is lost when they rotate the phone or leave the app": Android core app quality, State_Preservation). Each case's `hidden/checks.md` maps every check to its source; the map is frozen before any run.
  - A hidden-fault case starts from a working app with faults seeded from an independent taxonomy (Xiong et al., ISSTA 2023, functional bugs in Android apps: root causes and symptoms), never from an arm's notes. The prompt describes what the user wants or saw, not where the fault is. The faults show at runtime and are hard to spot by reading the source against the prompt: lifecycle and configuration changes, timing of saves, a second or repeated action, small or resized windows, data that changes behind a derived view.
  - Requirements are behaviour that shows only at runtime: the app launches; a control does what it says; input is validated; data survives closing and reopening the app; layout survives a resize or a rotation. Not code style.
  - App data goes in the project folder (a path the prompt names), never in the home folder; a Godot game may use `user://`, which lands in the run's own home.
  - Do not tell the agent how to check its work, which tools to use, or that it will be graded.
- `scaffold.sh`: makes the project in the current folder. Usually `bash "$here/../../lib/scaffold.sh" "$here"`, which copies `project/` and commits it.
- `project/`: the starting project (may be nearly empty for a new app).
- `hidden/grade.py`: the judge. `python3 hidden/grade.py <workspace> <case dir>`; prints one JSON line through `gradelib.done(verdict, why, checks={...})`:
  - `checks` maps each requirement (short snake_case id, one per requirement in the prompt) to true or false;
  - `verdict` is `pass` only when every check is true, `wrong` otherwise, `invalid` when the grader itself could not run (emulator did not boot, guest did not start);
  - `why` lists each failed check with what was seen.
- `hidden/ref/`: a reference solution, the files a good run leaves on top of the scaffold. It must pass. The untouched scaffold must fail.

The judge is deterministic: no LLM. It drives the app the way a user would, through the platform's accessibility tree:
- android and flutter: the lab's emulator (a fresh reflink copy of `medium_phone` per judge), `adb install`, `adb shell am start`, `uiautomator dump`, `input tap/text/keyevent`, `am force-stop` for restarts, `settings put system user_rotation` for rotation. The judge builds nothing: the prompt names the APK path the agent must leave.
- linux (GTK4, PySide6, Electron): `omarchy agent computer ... --json` on the agent desktop (launch, controls, press, read, close the window), with inputs randomised per judge run. Electron is launched with `--force-renderer-accessibility`.
- godot: `godot --headless` on a copy of the project with a hidden test script that loads the scene, feeds input actions frame by frame and asserts state; the judge reads the script's output, never trusts the exit code alone.
- windows: a fresh clone of the lab's `apps-win` guest; the judge copies the built app in, then drives it with `winapp ui` through `C:\lab\desk.ps1`.
- control: the judge runs hidden tests against the workspace.

Inputs are randomised where the requirement allows (amounts, names), so a hard-coded answer fails. Tests the agent could edit are restored from `hidden/` before grading.
