"""Run with the project's Python: inspects the DAG as Airflow loads it."""
import json
import sys
from datetime import timedelta

from airflow.dag_processing.dagbag import DagBag
from airflow.serialization.encoders import encode_timetable

bag = DagBag(dag_folder=sys.argv[1])
out = {"errors": {k: str(v)[-300:] for k, v in bag.import_errors.items()}}
dag = bag.dags.get("carga_diaria")
if dag:
    tt = dag.timetable
    out.update(
        found=True,
        timetable=type(tt).__name__,
        expr=encode_timetable(tt)["__var"].get("expression"),
        tz=str(encode_timetable(tt)["__var"].get("timezone") or dag.timezone),
        catchup=dag.catchup,
        retries=sorted({t.retries for t in dag.tasks}),
        delays=sorted({str(t.retry_delay) for t in dag.tasks}),
        ok_delay=all(t.retry_delay == timedelta(minutes=5) for t in dag.tasks),
        tasks=[t.task_id for t in dag.tasks],
    )
print(json.dumps(out, default=str))
