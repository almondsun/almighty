#!/usr/bin/env bash
# Starts `python3 run.py <args>` as a systemd user unit with its own memory cap, outside the Claude Code session
# (which reaps its background jobs when memory runs short), and prints the unit and its log file.
#     bash lib/batch.sh <unit> <run.py args...>
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
unit=$1; shift
log="$HOME/.cache/apps-arms/$unit.log"
mkdir -p "$(dirname "$log")"
env_args=()
for k in PATH XDG_RUNTIME_DIR WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS HYPRLAND_INSTANCE_SIGNATURE OMARCHY_PATH USER LANG; do
  [ -n "${!k:-}" ] && env_args+=("--setenv=$k=${!k}")
done
systemd-run --user --unit="$unit" --collect --working-directory="$here" -p MemoryMax=7G -p MemoryHigh=6500M \
  -p StandardOutput="file:$log" -p StandardError="file:$log" "${env_args[@]}" python3 -u run.py "$@"
echo "$unit $log"
