from pathlib import Path

import dagster as dg
import duckdb

HERE = Path(__file__).resolve().parent
DB = str(HERE / "warehouse.duckdb")
diario = dg.DailyPartitionsDefinition(start_date="2026-11-01")


@dg.asset(partitions_def=diario)
def ventas_raw(context: dg.AssetExecutionContext) -> None:
    dia = context.partition_key
    with duckdb.connect(DB) as con:
        con.execute("create table if not exists ventas_raw (id varchar, tienda varchar, valor bigint, dia date)")
        con.execute("delete from ventas_raw where dia = ?", [dia])
        con.execute(f"insert into ventas_raw select id, tienda, valor, '{dia}'::date from read_csv('{HERE}/landing/ventas_{dia}.csv')")


@dg.asset_check(asset=ventas_raw)
def sin_valores_negativos(context: dg.AssetCheckExecutionContext) -> dg.AssetCheckResult:
    dia = context.run.tags.get("dagster/partition")
    with duckdb.connect(DB, read_only=True) as con:
        n = con.execute("select count(*) from ventas_raw where dia = ? and valor < 0", [dia]).fetchone()[0]
    return dg.AssetCheckResult(passed=n == 0, metadata={"negativos": n})


@dg.asset(partitions_def=diario, deps=[ventas_raw])
def ventas_diarias(context: dg.AssetExecutionContext) -> None:
    dia = context.partition_key
    with duckdb.connect(DB) as con:
        con.execute("create table if not exists ventas_diarias (dia date, ventas bigint, total bigint)")
        con.execute("delete from ventas_diarias where dia = ?", [dia])
        con.execute("insert into ventas_diarias select dia, count(*), sum(valor) from ventas_raw where dia = ? group by dia", [dia])


defs = dg.Definitions(assets=[ventas_raw, ventas_diarias], asset_checks=[sin_valores_negativos])
