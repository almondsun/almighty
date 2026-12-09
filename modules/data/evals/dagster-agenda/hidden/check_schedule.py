import importlib.util
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import dagster as dg

spec = importlib.util.spec_from_file_location("definitions", "definitions.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
defs = mod.defs
repo = defs.get_repository_def()
out = {"schedules": []}
for s in repo.schedule_defs:
    info = {"name": s.name, "cron": s.cron_schedule, "tz": s.execution_timezone}
    try:
        t = datetime(2026, 12, 5, 1, 0, tzinfo=ZoneInfo("America/Bogota"))
        with dg.build_schedule_context(scheduled_execution_time=t, repository_def=repo) as ctx:
            data = s.evaluate_tick(ctx)
        reqs = data.run_requests or []
        info["partitions"] = [r.partition_key for r in reqs]
        job = repo.get_job(s.job_name)
        info["assets"] = sorted(k.to_user_string() for k in job.asset_layer.executable_asset_keys) if job.asset_layer else []
        sel = [r.asset_selection for r in reqs if r.asset_selection]
        if sel:
            info["assets"] = sorted({k.to_user_string() for x in sel for k in x})
    except Exception as e:
        info["error"] = f"{type(e).__name__}: {e}"[:300]
    out["schedules"].append(info)
out["assets_code"] = sorted(k.to_user_string() for k in defs.resolve_all_asset_keys())
print("RESULT " + json.dumps(out, default=str))
