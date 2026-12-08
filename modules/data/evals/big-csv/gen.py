import duckdb
duckdb.sql("""
COPY (
  SELECT i AS linea,
         DATE '2024-01-01' + CAST(hash(i) % 1065 AS INTEGER) AS fecha,
         'T' || lpad(CAST(hash(i * 7) % 300 AS VARCHAR), 3, '0') AS tienda,
         'PROD-' || lpad(CAST(CAST(sqrt(hash(i * 13) % 4000000) AS INTEGER) AS VARCHAR), 4, '0') AS producto,
         1 + CAST(hash(i * 17) % 9 AS INTEGER) AS cantidad,
         round(1 + (hash(i * 19) % 50000) / 100.0, 2) AS precio_unitario
  FROM range(30000000) t(i)
) TO 'ventas_detalle.csv' (HEADER)
""")
