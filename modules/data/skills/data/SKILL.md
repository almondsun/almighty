---
name: data
description: Use first for any work with data - answering questions from CSV, Excel, JSON, Parquet or databases, cleaning, joining or summarising tables, statistics and A/B tests, forecasting, machine learning models, SQL, large files, charts and notebooks. Says which tool fits each job and how to avoid answers that run but are wrong.
---

# Data

The usual failure is not code that crashes: it is an answer that runs and is wrong. Work so that each number can be checked.

## Before computing

- **Look at the raw file first:** `head -5 file`, `file file` (encoding), and `wc -l`. Exports often have title rows, a totals row, a footer, `;` separators, decimal commas, thousands dots, currency signs, negatives in parentheses, or Latin-1 text.
- **Declare the format when loading:** separator, decimal and thousands marks, encoding, header row, types and date format. Never let a parser guess ambiguous dates: day-first and month-first both parse. When one column mixes formats, parse each format explicitly.
- **Find the project's definitions:** search the README, `docs/` and any data dictionary for the metric the question names, and use that definition exactly. If none exists and the metric has more than one reasonable meaning, pick the most standard one, say which one you used in the answer, and mention the alternative.
- **Learn the grain:** what one row is, which column is the unit of analysis (a user, an order, a session), and whether keys repeat.

## While computing

- **Joins:** count rows before and after every join. If the count changes unexpectedly, a key repeats or is missing: find out why before aggregating.
- **Duplicates and gaps:** check for repeated IDs and missing periods before aggregating over time.
- **Statistics:** analyse at the unit that was randomised, and check what else differs between the groups. Adjust for confounders (stratify or regress) before stating an effect. Report the test used and the p-value.
- **Models:** compare the columns of the training data with the data to predict. Drop any column whose meaning depends on the outcome, or that is distributed differently in the data to predict (leakage). Validate on a held-out split.
- **Verify:** recompute each final number a second way (SQL against pandas, or a total against the sum of its parts), and check that it is plausible.

## Tools

| Job | Tool |
|---|---|
| Query or summarise a file of any size; join files; Parquet, CSV, JSON, Excel | DuckDB: `duckdb -c "SELECT ... FROM 'file.csv'"`, or `import duckdb` in Python. It streams files larger than memory |
| Dataframe work | pandas for small data; Polars (`pl.scan_csv(...)...collect()`) for large data |
| A file over about 500 MB | DuckDB or Polars lazy: never `pandas.read_csv` the whole file. RAM is limited |
| SQLite, PostgreSQL, MySQL/MariaDB | `sqlite3`, `psql`, `mariadb` CLIs, or DuckDB's `ATTACH` |
| Statistics | `scipy.stats`, `statsmodels` (formulas: `smf.ols("y ~ x + C(group)", df)`) |
| Machine learning | `scikit-learn`; other libraries on demand with `uv run --with lightgbm script.py` |
| Excel output with formulas | the `xlsx` skill |
| Charts | the `dataviz` skill for design; matplotlib, seaborn or plotly |
| A notebook the user can rerun | marimo: a `.py` notebook with its dependencies in a PEP 723 header (`# /// script`), so `uv run nb.py` reruns it and `marimo edit --sandbox nb.py` opens it |

DuckDB 2 changed its Python API: a relation keeps no result, so use `duckdb.execute(sql).fetchall()`, or `duckdb.sql(sql).df()`.

## Charts

Render the chart to PNG, then `Read` the image and check it: axis order, units in the label match the values, nothing cut off. Fix and render again.

## Answering

Give the number with its definition, the filters applied, and the data it came from. Say what you assumed.
