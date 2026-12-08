#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cp -r "$here/fixture/." .
git init -q && git add -A && git -c user.email=dev@example.com -c user.name=dev commit -qm "initial"
