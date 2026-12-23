"""The lab's paths, and the reflink copies that give each run (and each judge that needs one) its own emulator,
Windows guest and build caches.

The bases are the machine's own installs: Lima's home ~/.lima (the eval-only Windows base `apps-win`), the
Android CLI's user home ~/.android (the `medium_phone` AVD), the Android SDK ~/Android/Sdk, the Flutter SDK
~/.local/share/flutter, and the warmed build caches under ~/.cache/apps-tools/caches. A run gets a reflink copy
of each it may write, bound at the base's own path, so the absolute paths inside Lima's, the emulator's and
the SDKs' files hold and the bases are never written."""
import array
import fcntl
import os
import pwd
import re
import shutil
from pathlib import Path

home = Path(pwd.getpwuid(os.getuid()).pw_dir)  # the real home, also inside a sandbox's throwaway one
TOOLS = home / ".cache" / "apps-tools"
SRC = TOOLS / "src"                       # the official skills' and plugins' sources
CACHES = TOOLS / "caches"                 # warmed build caches: gradle, pub-cache, npm
LIMA_HOME = home / ".lima"                # the base guests
LIMA_CACHE = home / ".cache" / "lima"     # Lima's image cache, read-only in a run
WIN = "apps-win"                          # the eval's Windows base: autologon, .NET 10, WinApp CLI, C:\lab\desk.ps1
ANDROID_USER = home / ".android"          # the Android CLI's home: its unpacked CLI, the AVD, the adb key
SDK = home / "Android" / "Sdk"
FLUTTER = home / ".local" / "share" / "flutter"
JAVA_HOME = Path("/usr/lib/jvm/java-21-openjdk")
AVD = "medium_phone"

DATA_LOCKS = {"pubspec.lock", "Podfile.lock", "Cargo.lock", "Gemfile.lock", "yarn.lock", "poetry.lock"}  # dependency pins, not locks
GETFLAGS, SETFLAGS, NOCOW, FICLONE = 0x80086601, 0x40086602, 0x00800000, 0x40049409


def nocow_dir(src, dst):
    """Gives a directory its source's NOCOW flag: btrfs refuses a clone between the two kinds."""
    a, b = os.open(src, os.O_RDONLY | os.O_DIRECTORY), os.open(dst, os.O_RDONLY | os.O_DIRECTORY)
    try:
        flags = array.array("i", [0])
        fcntl.ioctl(a, GETFLAGS, flags)
        if flags[0] & NOCOW:
            fcntl.ioctl(b, SETFLAGS, array.array("i", [NOCOW]))
    finally:
        os.close(a)
        os.close(b)


def rcopy(src, dst, skip=()):
    """A reflink copy of a tree on btrfs. A file or folder marked NOCOW gets a NOCOW target first. Sockets,
    lock files (not dependency pins such as pubspec.lock) and the top-level names in `skip` are left out."""
    src, dst = Path(src), Path(dst)
    for root, dirs, files in os.walk(src):
        r = Path(root)
        if r == src:
            dirs[:] = [x for x in dirs if x not in skip]
            files = [x for x in files if x not in skip]
        d = dst / r.relative_to(src)
        d.mkdir(parents=True, exist_ok=True)
        nocow_dir(r, d)
        for f in files:
            s, t = r / f, d / f
            if s.is_symlink():
                os.symlink(os.readlink(s), t)
                continue
            if not s.is_file() or (f.endswith(".lock") and f not in DATA_LOCKS):
                continue
            with open(s, "rb") as a, open(t, "wb") as b:
                flags = array.array("i", [0])
                fcntl.ioctl(a, GETFLAGS, flags)
                if flags[0] & NOCOW:
                    fcntl.ioctl(b, SETFLAGS, array.array("i", [NOCOW]))
                fcntl.ioctl(b, FICLONE, a.fileno())
            shutil.copystat(s, t)
        for x in dirs:
            if (r / x).is_symlink():
                os.symlink(os.readlink(r / x), d / x)
            else:
                (d / x).mkdir(exist_ok=True)
                shutil.copymode(r / x, d / x)


def copy_android_user(dst):
    """A reflink copy of the Android CLI's home (the AVD) at `dst`, its GPU set to SwiftShader: on this machine
    the default (ANGLE over SwiftShader) kills the emulator when a Flutter app redraws, such as on a rotation."""
    rcopy(ANDROID_USER, dst, skip=("cache",))
    cfg = Path(dst) / "avd" / f"{AVD}.avd" / "config.ini"
    cfg.write_text(re.sub(r"(?m)^hw\.gpu\.mode=.*$", "hw.gpu.mode=swiftshader", cfg.read_text()))


def android_env(runtime):
    """The emulator's environment: its user home, AVDs and SDK, a runtime folder it can write, and the adb key
    the AVD trusts."""
    return {"ANDROID_HOME": str(SDK), "ANDROID_SDK_ROOT": str(SDK), "ANDROID_USER_HOME": str(ANDROID_USER),
            "ANDROID_AVD_HOME": str(ANDROID_USER / "avd"), "XDG_RUNTIME_DIR": str(runtime),
            "ADB_VENDOR_KEYS": str(ANDROID_USER / "adbkey"), "JAVA_HOME": str(JAVA_HOME)}


def lima_env():
    return {"LIMA_HOME": str(LIMA_HOME)}
