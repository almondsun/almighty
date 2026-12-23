"""Helpers for Windows judges: a throwaway copy of the lab's Windows guest, files in and out, and PowerShell run
in its signed-in desktop session (where `winapp ui` sees windows) through C:\\lab\\desk.ps1.

    with Guest() as g:
        g.put(local_dir, r"C:\\app")
        out = g.desk(script_text)          # a PowerShell script, run in the desktop session; its output
"""
import base64
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import lab

NAME = lab.WIN


class GuestError(Exception):
    pass


class Guest:
    """A reflink copy of the Windows base in its own LIMA_HOME, started on enter, stopped and deleted on exit."""

    def __init__(self):
        tmp = os.environ.get("TMPDIR", "")
        base = Path(tmp) if tmp.startswith(str(lab.home)) else lab.home / ".cache" / "apps-grade"  # reflinks stay on one disk
        base.mkdir(parents=True, exist_ok=True)
        self.dir = Path(tempfile.mkdtemp(prefix="win-", dir=base))
        self.env = dict(os.environ, LIMA_HOME=str(self.dir / "lh"))

    def __enter__(self):
        lab.rcopy(lab.LIMA_HOME / "_config", self.dir / "lh" / "_config")
        lab.rcopy(lab.LIMA_HOME / NAME, self.dir / "lh" / NAME)
        r = subprocess.run(["limactl", "start", NAME, "--tty=false"], env=self.env, capture_output=True, text=True, timeout=900)
        if r.returncode:
            self.__exit__()
            raise GuestError("the Windows guest did not start: " + r.stderr[-400:])
        return self

    def __exit__(self, *exc):
        subprocess.run(["limactl", "stop", "-f", NAME], env=self.env, capture_output=True, timeout=300)
        subprocess.run(["limactl", "delete", "-f", NAME], env=self.env, capture_output=True, timeout=300)
        shutil.rmtree(self.dir, ignore_errors=True)

    def ps(self, script, timeout=600):
        """Runs PowerShell over SSH (session 0: no windows); returns stdout without Lima's and CLIXML noise."""
        enc = base64.b64encode(script.encode("utf-16-le")).decode()
        r = subprocess.run(["limactl", "shell", NAME, "--", "powershell", "-NoProfile", "-EncodedCommand", enc],
                           env=self.env, capture_output=True, text=True, timeout=timeout)
        return "\n".join(x for x in r.stdout.replace("\r", "").splitlines() if not x.startswith(("#< CLIXML", "<Objs")))

    def put(self, src, dst):
        """Copies a local folder's contents to a guest folder (replaced)."""
        self.ps(f"Remove-Item -Recurse -Force '{dst}' -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force '{dst}' | Out-Null")
        files = [str(p) for p in Path(src).iterdir()]
        if files:
            r = subprocess.run(["limactl", "cp", "-r", *files, f"{NAME}:{dst.replace(chr(92), '/')}/"], env=self.env,
                               capture_output=True, text=True, timeout=600)
            if r.returncode:
                raise GuestError("copy failed: " + r.stderr[-400:])

    def desk(self, script, timeout=600):
        """Runs a PowerShell script in the signed-in desktop session; returns its output."""
        local = self.dir / "job.ps1"
        local.write_text(script, encoding="utf-8-sig")
        subprocess.run(["limactl", "cp", str(local), f"{NAME}:C:/lab/job.ps1"], env=self.env, capture_output=True, timeout=120, check=True)
        return self.ps(r'C:\lab\desk.ps1 -Wait ' + str(timeout) + r' "& C:\lab\job.ps1"', timeout=timeout + 60)
