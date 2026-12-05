# Design: three small fixes to `install`

## Context

The audit of 2026-12-05 left three minor findings in `install` and its test. The user agreed to fix them before using almighty for a while.

## Fixes

1. **The test never turns on passwordless sudo for real.**
   - `tests/test-install` puts two wrappers first on `PATH`:
     - `sudo` reports the sudoers file missing;
     - `omarchy sudo …` is recorded instead of run.
   - Everything else reaches the real commands.
   - The test now also covers install's "turn it on" branch, which this machine never takes.
2. **`settings.json` is written atomically.**
   - The merge goes to a temporary file beside the real one and is moved into place, so an interrupted write never leaves Claude Code's settings half-written.
   - If `settings.json` is a link (dotfiles), the link's target is written, and the link stays.
   - The file keeps its mode.
   - If its directory is not writable, the file is written in place as before.
3. **"Already installed" means from the listed marketplace.**
   - A plugin of the same name from another marketplace no longer counts.
   - The listed `owner/repo` is matched to a marketplace name with `claude plugin marketplace list --json`, read once per list.
   - The match ignores case and also accepts a marketplace added by its GitHub URL (`https://github.com/…` or `git@github.com:…`, with or without `.git`). Without this, such a plugin would be reinstalled on every update and re-enabled if the user had disabled it.

## Tests

- **Sudo:** the wrappers' log shows `sudo passwordless permanent` after the first run.
- **Settings:** `settings.json` is a link to a file with mode 640. After install the link remains, the target holds the merged keys and keeps mode 640, and no temporary file is left.
- **Marketplace:** a decoy marketplace installs a plugin named `exa` before the first run, and `exa@claude-plugins-official` must still be installed. This failed before the fix (RED).
