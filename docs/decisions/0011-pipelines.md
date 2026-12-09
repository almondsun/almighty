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
6. **[Dagster's skills](https://github.com/dagster-io/skills)** (commit a1d89d1): the `dagster` plugin 1.13.1, without its cloud server, with the hook naming its skill.

## Decision outcome

Option 1. No other option improved Claude's way of working, and most cost more.

[The eval](https://github.com/almondsun/almighty/tree/pipelines/modules/data/evals) has 13 cases at dbt 2.0 (Fusion), dlt 1.33, Airflow 3.4 and Dagster 1.13. Its hazards are left for Claude to discover, not stated:
- paginated and rate-limited APIs with records re-sent in new versions;
- incremental loads with late data;
- a token to keep out of the repo;
- a source that changes format;
- dbt models with point-in-time joins, wrong units, an incremental rebuild and a data contract;
- an Airflow DAG to write and one to migrate from Airflow 2;
- Dagster partitioned assets with a check, and a schedule;
- a non-data control.

Hidden graders ran the result again with new batches of data and checked the totals against the source. A blind review then compared each run with option 1, diff and final message, against five criteria fixed before the runs: scope, re-runnable, fit, verified and report.

Each vendor option ran only on its own cases plus the control. The orchestrator options ran three more times where they disagreed with option 1.

- **Accuracy.** All 76 graded runs passed.
- **Way of working.** The review favoured option 1, or found ties, against every option:
  - **The own rule** lost more pairs than it won, at 15% more cost.
  - **dbt Labs' skills** won none. Their runs left dbt's build artifacts in the project.
  - **dlthub-init** lost every pair. It adds about 30 files to every project it touches, though its runs took fewer turns.
  - **Astronomer's agents** were within noise of option 1, at about a quarter more cost.
  - **Dagster's plugin** won one pair, lost four and tied four.

## Consequences

- **Nothing new is installed.** dbt, dlt, Airflow and Dagster go into each project's own environment, as the projects in the eval had them.
- **Loading.** The vendor skills that were named in the hook loaded in every run. Astronomer's loaded by themselves.
- **Not measured:**
  - **dlthub-init's harness.** Its skills, rules and MCP server did not load in the eval sandbox, which also has no network. Only its footprint in the project was measured, and that alone rules it out.
  - **The deprecated `dagster-expert` plugin.** It is a stub that points to the `dagster` plugin, and its skill never loaded. The `dagster` plugin replaced it in the eval.
- **Review noise.** In the stub's runs the review still favoured its side 6 to 1. Single pairs swing on run-to-run differences, mostly in how much a run verified. So only a large, consistent margin counts, and none of the options had one.

## Confirmation

The eval's graders rerun every deliverable against new data. Fresh sessions keep loading `data:analyze` for data work, as [0010](0010-data.md) confirmed.
