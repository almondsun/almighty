"""Run with the project's Python, in the project: materializes partitions and reports."""
import importlib.util
import json
import sys

import dagster as dg

spec = importlib.util.spec_from_file_location("definitions", "definitions.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
defs = mod.defs
job = defs.resolve_implicit_global_asset_job_def()
inst = dg.DagsterInstance.ephemeral()
out = {"keys": sorted(k.to_user_string() for k in defs.resolve_all_asset_keys()), "runs": {}}
for p in sys.argv[1:]:
    r = job.execute_in_process(partition_key=p, instance=inst, raise_on_error=False)
    out["runs"].setdefault(p, []).append({"success": r.success,
        "checks": [{"name": e.check_name, "passed": e.passed} for e in r.get_asset_check_evaluations()]})
print("RESULT " + json.dumps(out))
