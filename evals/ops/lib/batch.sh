#!/usr/bin/env bash
# Starts `python3 run.py <args>` as a systemd user unit with its own memory cap, outside the Claude Code session,
# and prints the unit and its log file.
#     bash lib/batch.sh <unit> <run.py args...>
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
unit=ops-$1; shift
log="$HOME/.cache/ops-arms/$unit.log"
mkdir -p "$(dirname "$log")"
systemd-run --user --quiet --unit="$unit" --collect --working-directory="$here" -p MemoryMax=7G -p MemoryHigh=6300M -p OOMPolicy=continue \
  -p StandardOutput="append:$log" -p StandardError="append:$log" --setenv=PATH="$PATH" --setenv=XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" python3 -u run.py "$@"
echo "$unit $log"
