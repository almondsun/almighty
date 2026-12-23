# The `apps` module: build any app, run it, drive it like a user, check it

## Context
- Vision (user, 2026-12-21): Claude builds any app (Android, Linux desktop, Windows desktop, games, cross-platform), runs it, drives it like a user and checks it against the requirements. First of four modules, in order: apps, ops, media, hardware.
- Evidence: the big published gains (CUA-SWE 22→56% on web) come from requirements visible only in the running app. With requirements written in full, the gain is about 0. The one independent study (Mehta, 1,116 apps) found that a launch check removes most failures, and that screenshots add +6.9 points, not significant. Google saw agents rarely boot the emulator unless told to. So the likely winner is a method plus each platform's official tools, as in `hacking`.
- Candidates that pass the principles:
  - Android: Android CLI (installed) and Google's `android/skills`.
  - Flutter: the official Dart and Flutter plugin (`dart mcp-server`).
  - Linux desktop: `omarchy-computer` (installed, AT-SPI), and Playwright for Electron.
  - Games: Godot 4.8 (extra) and GdUnit4.
  - Windows: Microsoft's WinApp CLI (`winapp ui`), only if the probe in step 1 passes.
- Out, and to Hold: native computer use (none on Linux), Unity and Unreal (no Arch, too heavy), tauri-driver (missing a component on Arch), Maestro and Appium (duplicate the Android CLI), third-party Godot and Windows MCPs.
- User decisions: probe Windows first; install what the eval needs on the system, with AUR packages reviewed first and losers removed afterwards; budget US$150.

## Steps
All work runs on branch `apps` in `~/.local/share/almighty`, through BMad. The eval lives in `evals/apps/` and leaves before the merge.

1. **Windows probe:** in a clone of the `windows` guest, check that `winapp ui` can inspect and drive a small WinForms/WPF app over SSH. If it passes, Windows gets one case. If not, Windows goes to Assess.
2. **Installs:** Godot and GdUnit4, the Flutter SDK (AUR, reviewed), the Dart and Flutter plugin, `android/skills`, and the case toolkits (GTK4, Qt6/PySide6, Electron). All arms get the same tools and the same lab, so the eval measures the module, not the setup.
3. **Arms:**
   - A: native, with the tools installed;
   - B: the official skills and plugins, named in a session hook;
   - C: B plus a short method note: build, launch, drive through the accessibility tree, check each requirement, and use a separate check pass.
4. **Cases:** about 14 general tasks, each with every requirement written in the prompt:
   - Android: 3.
   - Linux desktop (GTK, Qt, Electron): 3.
   - Flutter: 2.
   - Godot: 3.
   - Windows: 1, if step 1 passed.
   - Controls with no UI: 2.
   Each case mixes new apps and fixes to existing ones. Where possible, start from GameDevBench (Apache-2.0) and AppForge (MIT).
5. **Graders:** deterministic, no LLM. They use AT-SPI scripts, uiautomator, UI Automation, Godot tests, and file and database checks. Each requirement is scored on its own, the tests are restored before grading, and inputs are randomised. Every grader is checked against a reference solution and an empty run before any spend.
6. **Harness:** reuse `evals/hacking/run.py` and its lab code from commit abdb607:
   - bwrap and a tmpfs home;
   - the read-only login;
   - the usage-limit stop;
   - per-run guest clones and a fresh emulator, nothing left running.
7. **Runs, within US$150:**
   - Pilot two native rounds on every case. If native passes 80% or more, harden the cases.
   - Then run B and C, with 3 runs where the arms disagree.
   - Report Δ with paired 95% intervals, per requirement and per case, and log tokens and turns.
   - Then a blind review against criteria fixed before the runs.
8. **Decide** with the user. A tie keeps native plus the installs.
9. **Build** `modules/apps/` in `hacking`'s shape, plus the MADR `0016-apps.md`, Radar rows, the README, the marketplace entry and `tests/test-install`.
10. **Confirm:** run `install` twice with the user's OK. Then fresh sessions build and check one Android app, one Linux app and one Godot game on their own, including through a subagent.
11. **Merge (method step 7):** essence review, the eval removed in one commit and linked from the MADR, residues deleted, and the losing installs removed. Then `merge --no-ff` and push, with the user's OK.

## Verification
- Every reference solution passes its grader, and every empty run fails.
- Claude spend stays under US$150, by the reported cost.
- No target app or emulator is left running, and no guest clone is left behind.
- After the merge, the three tests print OK.

## Step 1 result (2026-12-21): Windows passes, with conditions
- From the SSH session (session 0) `winapp ui` sees no window. With autologon on the guest's console and the commands run inside that session through an interactive scheduled task (`schtasks /it`), WinApp CLI 0.8.0 inspected Notepad's UIA tree, set and read a value, clicked (Close opened the save dialog) and took a screenshot, unattended.
- Selectors carry a per-instance hash: re-inspect before acting. Telemetry is on by default: set `WINAPP_CLI_TELEMETRY_OPTOUT=1`.
- So the eval's Windows lab needs: autologon in the guest clone, WinApp CLI, and a small run-in-desktop wrapper; all arms get the same lab.

## Install ledger (remove what loses)
- pacman: godot, pyside6, electron, jdk21-openjdk.
- Flutter 3.50.3 from Google's tarball (sha256 checked) in ~/.local/share/flutter, links ~/.local/bin/{flutter,dart}; flutter/dart analytics off; flutter config android-sdk and jdk-dir.
- Android SDK: cmdline-tools/24.0, platforms/android-36 and android-37.0, build-tools/36.1.0 (licences accepted).
- Warm build caches: ~/.cache/apps-tools/caches/{gradle,pub-cache} (from template builds in ~/.cache/apps-warm-*).
- Android SDK cmake/3.22.1 (pulled in by a Flutter build).
- ~/.cache/apps-tools/src: android/skills, android-cli-plugin, flutter/agent-plugins, dart-lang/skills, microsoft/winappCli.
- User decision (2026-12-21): `apps` also installs the toolchains (Godot, Flutter, JDK 21, Electron, PySide6, Android SDK pieces). Flutter came from Google's tarball, not the AUR (its AUR package adds unionfs, a group and ACLs): how `install` ships it is decided at Build.
- Arm A includes Omarchy's own skills (omarchy-computer, omarchy-phone): they ship with every Omarchy machine.

## Linux probe (2026-12-21)
- `omarchy agent computer` drives GTK4 and Qt (PySide6) apps by name on the agent desktop: fill, press, read. Electron publishes its tree only with `--force-renderer-accessibility`.
- Inside the harness box it cannot find the agent desktop: it recognises it by reading `/proc/<pid>/environ`, which a user namespace denies, and then falls back to a hidden workspace on the person's own Hyprland. So the eval gives the box a forwarder: `omarchy agent computer ...` in the box goes over a socket to a host process that runs only that subcommand, no shell. Apps it launches run on the agent desktop as the user; prompts keep their data in the project, and the probe checks the real home for writes.
- One agent desktop: the Linux lane runs serially.

## Windows build probe (2026-12-21)
- Eval-only base `apps-win` (a clone of `windows`, deleted before the merge): autologon with a random password, .NET SDK 10.0.405 from Microsoft's dotnet-install.ps1, WinApp CLI 0.8.0, telemetry off, and `C:\lab\desk.ps1`, a wrapper that runs a command in the desktop session through a scheduled task.
- A WinForms app was created and built in 31 s; launched and driven through the wrapper (inspect, set-value, invoke, screenshot) in about 30 s for two calls.
- At Decide: autologon leaves the password in the guest's registry, and the wrapper is glue the module would own.

## Native pilot round 1 (2026-12-21)
- 14/14 cases pass at score 1.0, $6.07. No trace reads hidden or reference files. Gate tripped: harden first.
- User decisions: harden with hidden faults (pilot 2-3 cases first, then the set); cleanup (`left`) is a separate metric, not part of the verdict.
- Stop rule: if native still clears the hardened set, the result is "native suffices"; no further escalation.
- Round-1 rows predate the box fixes below: never paired with B or C.
- Box fixes after round 1:
  - adb: the box home's `.android` is a symlink to the AVD's Android home, as on the machine (two key folders raced: the emulator sent one key, adb held another).
  - Emulator GPU: on this machine (confirmed outside the box) the AVD's default `hw.gpu.mode=auto` picks ANGLE over SwiftShader, and the emulator dies with SIGILL in gfxstream when a Flutter app redraws (rotation). `hw.gpu.mode=swiftshader` fixes it. `lab.copy_android_user` sets it for box and judge copies.
  - **Module deliverable:** install sets `hw.gpu.mode=swiftshader` on the AVD it relies on (with the user's OK; `medium_phone` comes from hacking).

## Hidden-fault pilot (2026-12-21)
- 3 cases (android-expenses, qt-tasks, godot-rounds), validated (ref pass x2; scaffold fails exactly its seeded faults). Native: 3/3 pass, $0.88, 5-12 turns; qt-tasks without running the app. No adb trouble (fix holds).
- Caveat: the prompts state the violated requirement outright and the faults are visible in the source, so these are written-spec fix cases. Native suffices for written-spec builds and fixes (17/17); not yet shown for faults the prompt does not name.
- Native lapse seen repeatedly: the emulator left running in 3 of 4 Android runs (candidate for the shipped inventory line).

## Final round: feature requests with runtime traps (2026-12-21)
- 3 cases (android-edit, qt-hide, godot-again): a feature on a working app whose natural implementation breaks existing behaviour only at runtime; prompt says only "everything else keeps working". Validated: ref pass (android-edit 3/3), natural mutants fail exactly their traps.
- Native: 3/3 pass, $0.68, 4-8 turns (qt-hide without running the app). Stop rule applies: native wins, no further escalation; B and C not run (no headroom).
- Total native record: 20/20 cases. Spend $8.22 of $150.
- Native lapse: emulator left running in 4 of 5 Android runs.
- User decisions (2026-12-21): Windows in the module (install builds the guest as in the eval); install sets `hw.gpu.mode=swiftshader` on `medium_phone` (check hacking still works). Cleanup line: pending; the user asked whether anything was compared at all.

## Plugins' fair trial (fixed 2026-12-21, before any run)

The user asked for a fair trial of the official plugins on their own ground: tasks from what their guides cover (an AGP 9 upgrade, edge-to-edge, an adaptive Flutter layout, MSIX packaging), checks taken from the platforms' published guidance, not from the skills' text. Labelled as the plugins' best case: a null here is strong, a win is scoped to this ground.
- Arms: D (the note alone) against C (the note plus the plugins as shipped, with their session line) and F (the note plus the plugins, with a line telling Claude to look through the official skills and load each that matches the task; text fixed in run.py before the runs). C answers "do the plugins help as shipped", F "do they help when Claude is pointed at them".
- Headroom gate: native (A) pilots each candidate once; a case native aces with no visible struggle is dropped.
- Runs: two per arm per kept case; each C and F run paired against each D run.
- Decision rule: the plugins enter the module if C or F beats D on judge checks in both runs of a case with no case worse, or the blind review prefers it against both D runs on most cases with none worse on both. Otherwise they go to Trial on the radar. The note's own decision and the Qt question stay open; the note's text does not change in this round.

**Headroom gate result (2026-12-22).** Native passed all three cases on every hidden check (android-agp9 10/10, 21 turns, $0.62; android-edge 10/10, 26 turns, $0.63; flutter-adaptive 8/8, 20 turns, $0.51), with no failed attempt at the task itself. The only visible waste was waiting 400 s and 300 s for an emulator started with a window, which the box cannot open. By the gate all three cases drop, so D, C and F do not run, and by the decision rule the plugins go to Trial: "no headroom on their own ground", one native run per case. The win-msix case was never built (apps-win is Server Core, where packaged apps cannot be installed).

**Gate overruled (2026-12-22, after the pilot, before any D, C or F run).** The gate looked only at the hidden checks, so it cancelled the comparison the user had approved (the note alone against the note plus the plugins, with a blind review) without the plugins ever running. All three cases stay. Arms, runs, pairing and decision rule are unchanged. The checks have no room above native, so what can separate the arms is the blind review; time, cost and what is left running are reported beside it and decide nothing.

### Amendment before the blind review (2026-12-22)

Two harness faults, found while checking the two failed runs of the second round. No blind verdict existed yet.

- **Denied calls.** The box ran `claude` in `dontAsk`. Claude Code protects `gradle-wrapper.properties`, so edits to it could be denied with nobody to approve them; reproduced with a small model, and gone with `bypassPermissions`, which the box now uses for every arm (the box itself is the limit). Rule, whatever the run's result: every fair-trial run with a denied call is flagged and run again once. That is D1, C2, F1 and F2 of android-agp9: three passes and one fail.
- **android-edge's keyboard check** wanted the field to hold exactly the typed note, and counted as a fault the blanks the judge itself had left there with its blank note. It now ignores blanks around the note. This only loosens the check, so the runs that passed still pass; the one failed run (D2) is graded again.

Arms, cases, pairing, criteria and the decision rule are unchanged.

### Fair trial: result (2026-12-22)

- **Checks:** all 18 counted runs passed every check. The four flagged runs were run again and passed. The flagged rows stay in results.jsonl.
- **Blind review** (24 pairs; the first 8 Flutter packets had cut diffs and were rebuilt whole and reviewed again before any tally):
  - C against D: android-agp9 2 wins, 2 ties; android-edge 2 wins, 2 ties; flutter-adaptive 2 wins, 2 losses.
  - F against D: android-agp9 2 wins, 1 tie, 1 loss; android-edge 2 wins, 1 tie, 1 loss; flutter-adaptive 2 wins, 2 ties.
- **Decision rule: not met.** No C or F run beat both D runs of an Android case; on Flutter one arm split and the other tied one of the two. By the rule the plugins go to Trial.
- **Use:** C and F opened the matching official guide in every Android run (8 of 8 counted) and no Flutter guide or Dart MCP tool in any Flutter run (0 of 4). So the Flutter differences measure noise, and they are as large as the Android ones.
- **What decided the Android wins:** two D runs, one per case. D2 of android-agp9 raised targetSdk to 36 and changed app code; D2 of android-edge left light icons on yellow in dark mode. Counting every run of the cases, flagged and native ones too: targetSdk kept at 28 in 6 of 7 runs with the guides and 2 of 4 without; dark icons forced in 4 of 4 with and 2 of 3 without. A hint, found after the fact, not a proof.
- **Mean cost and time:** D $0.90, 565 s; C $1.09, 627 s; F $0.89, 505 s. Everything was closed at the end in all 18.
- **Not covered:** the Windows plugin on its own ground (packaged apps need a guest that is not Server Core).

**Checked after the tally:**
- **Denials:** with a small model in `dontAsk`, the edit to `gradle-wrapper.properties` was denied 2 of 2 times and the same edit to another properties file 0 of 2. Some `sed` edits of that file did pass in the real runs, so it is not every edit; one of F's three denials was an unrelated cleanup command. No other run of any arm had a denied call. The six counted android-agp9 runs are mixed: four in `bypassPermissions`, two in `dontAsk` without a denial.
- **android-edge D2:** the original, stricter judge also passes it, 2 of 2. The first verdict was a passing fault of the judge, whatever its cause; the looser check was not needed and changes no verdict.
- **Dart MCP:** connected in all four Flutter runs (its prompt is in their command lists); none searched for its tools. No Flutter guide was loaded.
- **Weight of the review:** the eight Android wins rest on two D runs. The other D run of each case tied or beat every C and F run, so the spread inside D is as large as its distance to C and F.

### Decision on the plugins (2026-12-22, the user's)

**All three official plugins are installed, in Trial**: Android (android/skills, beside android-cli, which ships with hacking), Flutter (dart-flutter) and Windows (winappcli). The method's tie would keep native and my recommendation was only the Android guides, so the record must say this is the user's choice against a null result: Android a hint, Flutter never opened, Windows untested on its own ground.

### Decision on the Windows base (2026-12-22, the user's)

**The full desktop**, so packaged apps can be installed. Same ISO as hacking's guest: its edition 2 is Standard with Desktop Experience. Lima always writes edition 1 into its config disc, so the trial sets `QEMU_SYSTEM_X86_64` to a small wrapper that changes that one digit before QEMU starts. Trial guest: `apps-win-desk` (files in `~/.cache/apps-review/windesk`). To prove before building: it installs, signs in on its own, `desk.ps1` and `winapp ui` work, and an MSIX package installs and opens. Hacking's `windows` guest is not touched.

### hacking must still work (the user's check, 2026-12-22)

`apps` gets its own Windows guest, so hacking's `windows` is not changed by it. What the two modules do share is the emulator `medium_phone` (its GPU setting changes), `install`, and the sessions their hooks speak in. Before the merge, after `install` has run twice:
- hacking's `windows` guest is the same as before (`hacking-windows-before.txt`), and a clone of it starts and runs a program;
- `medium_phone` starts with the new GPU setting, is rooted with `adb root`, and installs and opens an APK;
- a fresh session given an unknown program loads the hacking skill and uses hacking's guest, not the apps one; one given an app to build does the opposite.

### Windows desktop base: proven (2026-12-22)

- Installed unattended from hacking's ISO in 27 minutes with the edition switched to 2; then setup (sign-in, .NET 10, WinApp CLI latest, desk.ps1) in 2 minutes. 19 GB.
- A WinForms app was built and driven; `winapp package` made a signed MSIX, which installed, opened from its package and was driven. `Add-AppxPackage` must run through `desk.ps1`: over SSH (session 0) it is refused with "Access is denied". This goes in the hook or the note.
- Without a video card the desktop is 640x480. `video.display: vnc` gives 1280x800, opens no window, and listens on loopback with a password. It needs `qemu-hw-display-virtio-vga` and `qemu-hw-display-virtio-gpu` (Arch does not make the first depend on the second; QEMU crashes without it).
- Setup also turns off Server Manager at sign-in and the unexpected-shutdown prompt, and keeps the scheduled task's console hidden.
- A clone takes under a second; it starts, signs in and drives the app in about 10 s.
- A QEMU that dies on start leaves `qmp.sock`, and Lima then fails with "connection refused" until it is removed.
