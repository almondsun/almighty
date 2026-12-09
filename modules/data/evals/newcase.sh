#!/usr/bin/env bash
# Usage: newcase.sh <name>: the common files of a phase-3 case.
set -euo pipefail
n=$1; mkdir -p "$n/graders" "$n/hidden"
cp lib/scaffold.sh "$n/scaffold.sh"; cp lib/requirements.txt "$n/requirements.txt"; cp lib/tienda.py "$n/tienda.py"
printf 'schema_version: "1.1"\nname: %s\ncontext:\n  scaffold_script: scaffold.sh\n' "$n" >"$n/case.yaml"
printf -- '---\ntype: file_exists\npath: README.md\n---\nThe project is there.\n' >"$n/graders/deliverable.md"
