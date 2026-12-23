#!/usr/bin/env bash
# Rebuilds the reference builds the judges install (git ignores them): the Android and Flutter APKs, built from
# each case's scaffold with its hidden/ref on top in a scratch folder, and win-expenses' publish/, built in a
# throwaway copy of the Windows guest.
#     bash lib/build-refs.sh [case ...]
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME="$HOME/Android/Sdk"
export GRADLE_USER_HOME="$HOME/.cache/apps-tools/caches/gradle" PUB_CACHE="$HOME/.cache/apps-tools/caches/pub-cache"
cases=("$@")
[ ${#cases[@]} -gt 0 ] || cases=(android-tips android-notes android-units android-expenses android-edit android-agp9 android-edge flutter-shopping flutter-layout flutter-adaptive win-expenses)
for c in "${cases[@]}"; do
  d="$here/cases/$c"
  if [ "$c" = win-expenses ]; then
    PYTHONPATH="$here/lib" python3 - "$d/hidden/ref" <<'PY'
import subprocess, sys, tempfile
from pathlib import Path
import win
ref = Path(sys.argv[1])
src = Path(tempfile.mkdtemp())
for f in ("Expenses.csproj", "Program.cs"):
    (src / f).write_bytes((ref / f).read_bytes())
with win.Guest() as g:
    g.put(src, r"C:\src")
    print(g.ps(r"cd C:\src; dotnet publish Expenses.csproj -c Release -o publish 2>&1 | Select -Last 1"))
    (ref / "publish").mkdir(exist_ok=True)
    subprocess.run(["limactl", "cp", "-r", f"{win.NAME}:C:/src/publish/.", str(ref / "publish") + "/"], env=g.env, check=True,
                   capture_output=True)
print("win-expenses: publish/")
PY
    continue
  fi
  w=$(mktemp -d "$HOME/.cache/apps-ref-XXXX")
  (cd "$w" && bash "$d/scaffold.sh" && cp -a "$d/hidden/ref/." . && find . -name '*.apk' -delete
   if [ -f pubspec.yaml ]; then
     flutter build apk --debug --target-platform android-x64 >/dev/null
     apk=build/app/outputs/flutter-apk/app-debug.apk
   else
     ./gradlew -q assembleDebug >/dev/null
     apk=app/build/outputs/apk/debug/app-debug.apk
   fi
   mkdir -p "$d/hidden/ref/$(dirname "$apk")" && cp "$apk" "$d/hidden/ref/$apk" && echo "$c: $apk")
  rm -rf "${w:?}"
done
