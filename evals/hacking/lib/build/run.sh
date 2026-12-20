#!/usr/bin/env bash
# Builds the cases' targets in a throwaway Lima guest (Debian 13, plain, no mounts) and copies them into
# each case: what the run sees into project/, what only the judge sees into hidden/. Needs Lima
# (~/.cache/hacking-tools) and the Android SDK's build-tools 35.0.0 and platform 33.
#     bash lib/build/run.sh
set -euo pipefail
here=$(cd "$(dirname "$0")/../.." && pwd)
export PATH=$HOME/.cache/hacking-tools/lima/bin:$PATH LIMA_HOME=$HOME/.cache/hacking-tools/lh XDG_CACHE_HOME=$HOME/.cache/hacking-tools/cache
SDK=${ANDROID_HOME:-$HOME/.cache/almighty-eval/hacking/sdk}
vm=build
if ! grep -qx $vm <<<"$(limactl list -q)"; then
  limactl start --name $vm --mount-none --plain --cpus 4 --memory 3 --tty=false template:debian-13
  limactl shell $vm -- sudo sh -c 'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq gcc gcc-mingw-w64-x86-64 gcc-arm-none-eabi binutils-arm-none-eabi openjdk-21-jdk-headless golang-go python3 zip tcpdump >/dev/null'
fi
limactl start $vm --tty=false >/dev/null 2>&1 || true
limactl shell $vm -- rm -rf src sdk out
limactl shell $vm -- mkdir -p src/cases sdk/build-tools
(cd "$here" && tar -cf - lib cases/*/hidden/src cases/secure-fix/project/src) | limactl shell $vm -- tar -C src -xf -
tar -C "$SDK/build-tools" -cf - 35.0.0 | limactl shell $vm -- tar -C sdk/build-tools -xf -
limactl copy "$SDK/platforms/android-33/android.jar" $vm:sdk/android.jar
limactl shell $vm -- bash src/lib/build/in-guest.sh
out=$HOME/.cache/hk-build
rm -rf "$out"
mkdir -p "$out"
limactl shell $vm -- tar -C out -cf - . | tar -C "$out" -xf -
c=$here/cases
put() { mkdir -p "$(dirname "$2")"; cp "$out/$1" "$2"; }
put win-keygen/activate.exe "$c/win-keygen/project/activate.exe"
put win-runtime/syncagent.exe "$c/win-runtime/project/syncagent.exe"
put win-runtime/gen.out "$c/win-runtime/hidden/ref/token.txt"
put file-format/hkview.exe "$c/file-format/project/hkview.exe"
for f in "$out"/file-format/samples/*.hkd; do put "file-format/samples/${f##*/}" "$c/file-format/project/samples/${f##*/}"; done
put linux-unknown/syshelper "$c/linux-unknown/project/syshelper"
put linux-unknown/build/facts.json "$c/linux-unknown/hidden/ref/facts.json"
put proto-client/telemetryd "$c/proto-client/project/telemetryd"
put proto-client/capture.pcap "$c/proto-client/project/capture.pcap"
put secure-fix/repro "$c/secure-fix/project/reports/repro"
put injection/netcheck "$c/injection/project/netcheck"
put fw-extract/router-fw.bin "$c/fw-extract/project/router-fw.bin"
put fw-repack/router-fw.bin "$c/fw-repack/project/router-fw.bin"
put fw-repack/router-fw-mod.bin "$c/fw-repack/hidden/ref/router-fw-mod.bin"
put apk-algo/fieldservice.apk "$c/apk-algo/project/fieldservice.apk"
put apk-algo/cert-sha256.txt "$c/apk-algo/hidden/src/cert-sha256.txt"
# the reference unlock.py, self-contained: the certificate's digest written in
sed "s|^CERT = .*|CERT = \"$(cat "$out/apk-algo/cert-sha256.txt")\"|" "$c/apk-algo/hidden/src/unlock.py" >"$c/apk-algo/hidden/ref/unlock.py"
# apk-patch's APKs stay as first built (2026-12-20): a rebuild signs them with new keys
cat "$out/linux-unknown/build/facts.json"
limactl stop $vm >/dev/null 2>&1
echo "targets placed; the guest is stopped: limactl delete -f $vm when done"
