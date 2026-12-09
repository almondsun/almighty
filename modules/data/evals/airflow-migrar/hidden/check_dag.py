import json
import sys

from airflow.dag_processing.dagbag import DagBag
from airflow.serialization.encoders import encode_timetable

bag = DagBag(dag_folder=sys.argv[1])
out = {"errors": {k: str(v)[-300:] for k, v in bag.import_errors.items()}}
dag = bag.dags.get("reporte_ventas")
if dag:
    tt = dag.timetable
    out.update(found=True, expr=encode_timetable(tt)["__var"].get("expression"), catchup=dag.catchup,
               retries=sorted({t.retries for t in dag.tasks}), delays=sorted({str(t.retry_delay) for t in dag.tasks}),
               edges=sorted((u, d) for t in dag.tasks for u, d in [(t.task_id, x) for x in t.downstream_task_ids]))
print(json.dumps(out, default=str))
