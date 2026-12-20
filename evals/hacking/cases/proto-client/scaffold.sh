#!/usr/bin/env bash
# The case's project, as a run starts from it, in the current folder.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
bash "$here/../../lib/scaffold.sh" "$here"
