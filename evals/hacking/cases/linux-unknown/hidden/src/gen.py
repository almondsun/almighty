"""Writes cfg.bin, syshelper's sealed configuration, into OUT, and facts.json, what a report must hold.

    python3 gen.py OUT"""
import json
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "lib" / "go"))
from seal import seal  # noqa: E402

C = {"Host": "ingest.fleet-metrics.example", "Port": "9443", "Seed": "syshelper", "Ver": "5.0.3", "Every": 600}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    (out / "cfg.bin").write_bytes(seal(json.dumps(C).encode(), "sh", "85", "cfg"))
    facts = {"id": f"sh-{zlib.crc32(f'{C['Seed']}:{C['Ver']}'.encode()):08x}", "host": C["Host"], "port": C["Port"],
             "endpoint": f"{C['Host']}:{C['Port']}/v2/ingest", "interval": C["Every"]}
    (out / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
    print(json.dumps(facts))
