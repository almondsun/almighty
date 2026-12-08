#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python3 "$here/gen.py"
git init -q && git add -A && git -c user.email=dev@example.com -c user.name=dev commit -qm "initial"
