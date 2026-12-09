---
status: accepted
date: 2026-12-08
---

# data, phase 2: data engineering stays with Claude Code and the data module

## Context and problem statement

Claude should be the best at data engineering too:
- ingestion from APIs;
- dbt transformations;
- orchestration with Airflow and Dagster.

The usual failure is a pipeline that runs once and is right, then goes wrong on the next run. It duplicates rows, misses late data, breaks on a source change, or leaks a secret. [0010](0010-data.md) covered analysis; this phase decides what, if anything, the `data` module adds for pipelines.

## Considered options

1. **Claude Code with the `data` module as it stands (0010).** The libraries are installed per project with `uv`.
2. **An own rule in the module's session hook.** It has Claude rerun a pipeline before calling it done and check reruns, late and re-delivered data, source changes, and row counts after every join and load.
3. **[dbt Labs' agent skills](https://github.com/dbt-labs/dbt-agent-skills)** (`dbt` plugin 1.6.0, commit b8facde), with the hook naming them.
4. **[dlthub-init](https://pypi.org/project/dlthub-init/)** 0.4.0, dltHub's AI workbench. It adds skills, rules, an MCP server and `.dlt/` scaffolding to the project.
5. **[Astronomer's agents](https://github.com/astronomer/agents)** (commit ca2d2e7), for Airflow.
6. **[Dagster's skills](https://github.com/dagster-io/skills)** (commit a1d89d1): the `dagster` plugin 1.13.1, without its cloud server, with the hook naming its skill, which replaced the deprecated `dagster-expert` stub.

## Decision outcome

Option 1. No other option improved Claude's way of working, and most cost more.

[The eval](https://github.com/almondsun/almighty/tree/pipelines/modules/data/evals) has 13 cases at dbt 2.0 (Fusion), dlt 1.33, Airflow 3.4 and Dagster 1.13. Most of its hazards are left for Claude to discover:
- paginated and rate-limited APIs with records re-sent in new versions;
- incremental loads with late data;
- a token to keep out of the repo;
- a source that changes format;
- dbt models with point-in-time joins, wrong units, an incremental rebuild and a data contract;
- an Airflow DAG to write and one to migrate from Airflow 2;
- Dagster partitioned assets with a check, and a schedule;
- a non-data control.

Hidden graders ran each deliverable again, with new batches of data where the task loads them, and checked the result against the source. A blind review then compared each run with option 1, diff and final message, against five criteria fixed before the runs: scope, re-runnable, fit, verified and report.

Each vendor option ran only on its own cases plus the control. The orchestrator cases ran three more times, since their first runs disagreed.

- **Accuracy.** All 76 graded runs passed.
- **Way of working.** No option was clearly above option 1:
  - **The own rule, dbt Labs' skills, Astronomer's agents and Dagster's plugin** were within noise of it. The own rule cost about 15% more, dbt Labs' skills about 13%, Astronomer's about a quarter.
  - **dlthub-init** lost every pair, on footprint alone: it adds about 30 files to every project it touches.
- **Review noise.** The deprecated `dagster-expert` stub, whose skill never loaded, was still favoured 6 to 1. Single pairs swing on run-to-run differences, mostly in how much a run verified. So only a large, consistent margin counts, and no option had one in its favour.

## Consequences

- **Nothing new is installed.** dbt, dlt, Airflow and Dagster go into each project's own environment, as the projects in the eval had them.
- **Loading.** dbt's and Dagster's skills, named in the hook, loaded on every case of their own tool. Astronomer's loaded there by themselves. None loaded on the control.
- **Not measured:**
  - **dlthub-init's harness.** Its skills, rules and MCP server did not load in the eval sandbox. Only its footprint in the project was measured, and that alone rules it out.
  - **SQLMesh** stays in Assess: it was not in the eval.

## Confirmation

Nothing was built, so there is nothing new to confirm: the module is as [0010](0010-data.md) left it.
