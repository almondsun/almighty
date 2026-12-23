#!/usr/bin/env bash
# Copies a case's project/ into the current folder and commits it, so a run's changes show as a diff.
#     bash lib/scaffold.sh <case dir>
set -euo pipefail
cp -a "$1/project/." .
git init -q
git add -A
git -c user.name=user -c user.email=user@example.com commit -qm "the project as given"
