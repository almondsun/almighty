from pathlib import Path
Path("pipelines").mkdir()
Path("pipelines/carga.py").write_text('import duckdb\n\nwith duckdb.connect("warehouse.duckdb") as con:\n    con.execute("create or replace table ventas as select * from read_csv(\'landing/ventas.csv\')")\n')
Path("landing").mkdir()
Path("landing/ventas.csv").write_text("id,valor\n1,100\n2,250\n")
Path("README.md").write_text("# Plataforma de datos\n\nPipelines de carga a `warehouse.duckdb`.\n\n## Uso\n\n```bash\n.venv/bin/python pipelines/carga.py\n```\n")
