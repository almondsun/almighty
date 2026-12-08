---
name: data
description: Use first for any work with data - answering questions from CSV, Excel, JSON, Parquet or databases, cleaning, joining or summarising tables, statistics and A/B tests, forecasting, machine learning models, SQL, large files, charts and notebooks. Routes the work to Anthropic's data skills.
---

# Data

Load the skill for the job, then follow it:

| Job | Skill |
|---|---|
| Answer a question from data, analyse, clean or model it, or deliver a notebook | `data:analyze` |
| A chart as the deliverable | `data:create-viz` |

Installed: DuckDB (the `duckdb` CLI and Python), pandas, Polars, Arrow, SciPy, statsmodels, scikit-learn, matplotlib, seaborn, and the `sqlite3`, `psql` and `mariadb` clients. Run another library with `uv run --with <library> python script.py`.

- **Memory is limited:** query a file over about 500 MB with DuckDB or Polars in lazy mode, never with `pandas.read_csv`.
- **DuckDB 2 changed its Python API:** a relation keeps no result, so use `duckdb.execute(sql).fetchall()` or `duckdb.sql(sql).df()`.
