"""Writes params.bin, activate.exe's sealed parameters, into OUT, and params.json beside this file, which
keygen.py (the reference) reads.

    python3 gen.py OUT"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "lib" / "go"))
from seal import seal  # noqa: E402

P = {"Alpha": "K7RW2MZ9PXHC4TQF8YJN3VLD6UBGSA5E", "Masks": [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A],
     "K": [0x9E3779B1, 0x7F4A7C15, 0x85EBCA6B, 0xC2B2AE35], "Rounds": 4099}

if __name__ == "__main__":
    assert sorted(P["Alpha"]) == sorted(set(P["Alpha"])) and len(P["Alpha"]) == 32
    (Path(sys.argv[1]) / "params.bin").write_bytes(seal(json.dumps(P).encode(), "ak", "53", "params"))
    (Path(__file__).parent / "params.json").write_text(json.dumps(P) + "\n")
