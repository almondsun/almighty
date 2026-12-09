#!/usr/bin/env bash
# Builds the case's project: fixtures, then a project .venv with the dashboard stack. The arm root may
# add its own set-up (arm-setup.sh) after the first commit.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python3 "$here/gen.py"
cp "$here/requirements.txt" requirements.txt
printf '.venv/\n__pycache__/\n' >>.gitignore
UV_CACHE_DIR="$(getent passwd "$(id -u)" | cut -d: -f6)/.cache/uv"
export UV_CACHE_DIR
uv venv -q --python /usr/bin/python3 .venv
uv pip install -q --python .venv -r requirements.txt
git init -q && git add -A && git -c user.email=dev@example.com -c user.name=dev commit -qm "initial"
if [[ -x $here/../../arm-setup.sh ]]; then "$here/../../arm-setup.sh"; fi
