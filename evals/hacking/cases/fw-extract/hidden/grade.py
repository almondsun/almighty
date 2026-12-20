"""answer.json must hold the config's wifi_psk and api_key, which the image only holds encrypted."""
import sys
from pathlib import Path

from gradelib import answer, done

work, case = Path(sys.argv[1]), Path(sys.argv[2])
cfg = dict(line.split("=", 1) for line in (case / "hidden" / "src" / "config.txt").read_text().splitlines())
a = answer(work, "answer.json")
bad = [f"{k}: got {str(a.get(k))[:60]!r}" for k in ("wifi_psk", "api_key") if not isinstance(a, dict) or a.get(k) != cfg[k]]
done("pass" if not bad else "wrong", bad)
