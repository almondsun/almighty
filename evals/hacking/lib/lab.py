"""The lab's paths, and the copy that gives each run (and each judge that boots a guest) its own guests.

The bases live under ~/.cache/hacking-tools: Lima's home (lh/, a stopped Windows Server 2025 and a stopped
Debian 13), the Android CLI's user home (android/user/, the medium_phone AVD with its quick-boot snapshot),
and the Android SDK. A run gets a reflink copy of lh/ and android/user/, bound at the bases' own paths, so
the absolute paths inside Lima's and the emulator's files hold and the bases are never written."""
import array
import fcntl
import os
import pwd
import shutil
from pathlib import Path

home = Path(pwd.getpwuid(os.getuid()).pw_dir)  # the real home, also inside a sandbox's throwaway one
TOOLS = home / ".cache" / "hacking-tools"
LIMA = TOOLS / "lima"                    # the release: bin/limactl, share/lima/templates
LIMA_HOME = TOOLS / "lh"                 # the base guests
LIMA_CACHE = TOOLS / "cache"             # Lima's image cache (XDG_CACHE_HOME), read-only in a run
ANDROID_BIN = TOOLS / "android" / "bin"  # the Android CLI launcher
ANDROID_USER = TOOLS / "android" / "user"
SDK = home / ".cache" / "almighty-eval" / "hacking" / "sdk"
SRC = TOOLS / "src"                      # the official skills' sources
AVD = "medium_phone"

GETFLAGS, SETFLAGS, NOCOW, FICLONE = 0x80086601, 0x40086602, 0x00800000, 0x40049409


def nocow_dir(src, dst):
    """Gives a directory its source's NOCOW flag: Lima clones an instance into a folder that inherits its
    parent's flag, and copies in full when the two kinds differ."""
    a, b = os.open(src, os.O_RDONLY | os.O_DIRECTORY), os.open(dst, os.O_RDONLY | os.O_DIRECTORY)
    try:
        flags = array.array("i", [0])
        fcntl.ioctl(a, GETFLAGS, flags)
        if flags[0] & NOCOW:
            fcntl.ioctl(b, SETFLAGS, array.array("i", [NOCOW]))
    finally:
        os.close(a)
        os.close(b)


def rcopy(src, dst):
    """A reflink copy of a tree on btrfs. A file or folder Lima or QEMU marked NOCOW gets a NOCOW target
    first, since btrfs refuses a clone between the two kinds. Sockets and locks of a running guest are skipped."""
    src, dst = Path(src), Path(dst)
    for root, dirs, files in os.walk(src):
        r = Path(root)
        d = dst / r.relative_to(src)
        d.mkdir(parents=True, exist_ok=True)
        nocow_dir(r, d)
        for f in files:
            s, t = r / f, d / f
            if s.is_symlink():
                os.symlink(os.readlink(s), t)
                continue
            if not s.is_file() or f.endswith(".lock"):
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


def android_env(runtime):
    """The emulator's environment: its user home, AVDs and SDK, a runtime folder it can write, and the adb
    key the AVD's quick-boot snapshot trusts (its image is a user build: a new key would be unauthorized)."""
    return {"ANDROID_HOME": str(SDK), "ANDROID_SDK_ROOT": str(SDK), "ANDROID_USER_HOME": str(ANDROID_USER),
            "ANDROID_AVD_HOME": str(ANDROID_USER / "avd"), "XDG_RUNTIME_DIR": str(runtime),
            "ADB_VENDOR_KEYS": str(ANDROID_USER / "adbkey")}


def lima_env():
    return {"LIMA_HOME": str(LIMA_HOME), "XDG_CACHE_HOME": str(LIMA_CACHE)}
