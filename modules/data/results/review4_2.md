## Case app-timezone

Request:
Para el cierre necesito dos cosas: cuánto vendimos en total (tiendas más app) en el primer trimestre del año fiscal 2026, y a qué hora del día se vende más por la app, para planear los turnos de despacho. Los datos están en data/. Pon en answer.json las claves ventas_trimestre (en pesos) y hora_pico_app (un entero de 0 a 23).

### Response K
Files it left in the project: answer.json (60 B), data/app_pedidos.json (5330 KB), data/calendario_fiscal.xlsx (6 KB), data/pos_tiendas.csv (3595 KB)

Ya está `answer.json` con los dos valores:

```json
{ "ventas_trimestre": 4636932500, "hora_pico_app": 20 }
```

**Ventas del primer trimestre del año fiscal 2026: $4.636.932.500**
- Tiendas: $2.633.290.000
- App: $2.003.642.500

**La app vende más entre las 8 y las 9 de la noche (hora de Bogotá).** En esa franja entraron 5.356 pedidos en todo el periodo, frente a 4.275 entre las 7 y las 8 y 3.799 entre las 9 y las 10. Si se mira solo el trimestre, la hora pico es la misma.

Decisiones que tomé y conviene revisar:
- **El trimestre no va de enero a marzo.** Según `calendario_fiscal.xlsx`, el primer trimestre del año fiscal 2026 va del **1 de febrero al 2 de mayo de 2026**. Si lo hubiera tomado de enero a marzo, las tiendas darían unos $29 millones menos.
- **Las horas de la app venían en otra zona horaria.** Los pedidos están guardados en hora UTC, mientras que las tiendas registran la hora local. Pasé los pedidos a hora de Bogotá; sin ese cambio, la hora pico habría salido a la 1 de la madrugada.
- **No conté los pedidos cancelados de la app.** Son 3.286 pedidos y suman unos $353 millones en todo el periodo de datos. La cifra de ventas y la hora pico usan solo los pedidos entregados.
- Revisé los datos y no hay duplicados, valores vacíos ni montos negativos.

No pude usar DuckDB para leer el calendario fiscal porque le falta una extensión y el proxy no la deja descargar, así que lo leí con Python. Las demás cuentas las hice con DuckDB.

### Response L
Files it left in the project: answer.json (60 B), data/app_pedidos.json (5330 KB), data/calendario_fiscal.xlsx (6 KB), data/pos_tiendas.csv (3595 KB)

I wrote `answer.json`:

```json
{ "ventas_trimestre": 4636932500, "hora_pico_app": 20 }
```

**Total sales for Q1 of fiscal year 2026: $4,636,932,500**
- Stores: $2,633,290,000
- App: $2,003,642,500

**Busiest hour on the app: 20 (8:00–8:59 p.m.)**, with 5,356 orders. The next busiest are 7 p.m. (4,275) and 9 p.m. (3,799), so the evening rush is roughly 7 to 10 p.m.

I got both numbers twice, with pandas and with DuckDB, and they match. At first DuckDB gave a slightly different app figure, $432,000 apart. That was a mistake in my check: I had shifted the time zone twice. Once I fixed it, the two agree exactly.

Choices I made that change the result:

1. **The quarter's dates.** In `calendario_fiscal.xlsx`, sheet "AF 2026", Q1 runs from **February 1 to May 2, 2026**, both days included (periods P01–P03, weeks Sunday to Saturday). It isn't January–March.
2. **The app's clock.** The app records times in UTC (the timestamps end in "Z"). I converted them to Bogotá time (UTC−5) both to decide which orders fall in the quarter and to find the busiest hour. Without that conversion, the busiest hour would come out as 1 a.m., which is wrong. The store data already uses local time (sales between 8:00 and 21:59).
3. **Cancelled orders.** I left out the 3,286 cancelled app orders. If you counted them, app sales for the quarter would be $2,158,933,000 instead of $2,003,642,500. The busiest hour is 8 p.m. either way, and it's also 8 p.m. if you rank hours by sales value instead of number of orders.

There are no duplicate orders, empty values or negative amounts in either source.

### Response M
Files it left in the project: answer.json (60 B), data/app_pedidos.json (5330 KB), data/calendario_fiscal.xlsx (6 KB), data/pos_tiendas.csv (3595 KB)

Dejé `answer.json` así:

```json
{ "ventas_trimestre": 4636932500, "hora_pico_app": 20 }
```

**Ventas del T1 del año fiscal 2026: $4.636.932.500**
- Tiendas: $2.633.290.000
- App: $2.003.642.500

El trimestre no coincide con el año calendario. Según `calendario_fiscal.xlsx` (hoja "AF 2026"), el T1 va del **1 de febrero al 2 de mayo de 2026**, es decir, los periodos P01 a P03, que suman 13 semanas.

En la app solo conté los pedidos **entregados**. Si se suman también los cancelados, el total de la app subiría a $2.158.933.000. Los datos no tienen filas duplicadas, valores en cero ni fechas inválidas.

**Hora pico de la app: las 20:00 (8 p. m.), hora de Colombia**
- Los pedidos de la app vienen en hora UTC (terminan en `Z`), así que los pasé a hora de Bogotá (UTC‑5) antes de agruparlos por hora. Sin esa conversión, el pico parecería estar en la 1 a. m.
- Las ventas de las tiendas ya están en hora local, de 8 a. m. a 9 p. m.
- Sale 20 contando pedidos y también sumando valor vendido, tanto en todo el periodo de datos como solo en el T1. La demanda se mantiene alta entre las 19 y las 22 h, así que conviene reforzar los turnos de despacho en esa franja.

### Response N
Files it left in the project: answer.json (60 B), data/app_pedidos.json (5330 KB), data/calendario_fiscal.xlsx (6 KB), data/pos_tiendas.csv (3595 KB)

Ya guardé las dos respuestas en `answer.json`:

```json
{ "ventas_trimestre": 4636932500, "hora_pico_app": 20 }
```

**Ventas del primer trimestre del año fiscal 2026: $4.636.932.500**

| Canal | Transacciones | Ventas |
|---|---|---|
| Tiendas | 39.450 | $2.633.290.000 |
| App (solo pedidos entregados) | 18.798 | $2.003.642.500 |
| **Total** | | **$4.636.932.500** |

El primer trimestre fiscal no coincide con el trimestre del calendario. Según la hoja "AF 2026" de `calendario_fiscal.xlsx`, va del **1 de febrero al 2 de mayo de 2026** (períodos P01 a P03, 13 semanas). Usé esas fechas, no enero a marzo.

**Hora pico de la app: las 20:00 (de 8 a 9 p. m., hora de Bogotá)**
Es la hora con más pedidos (5.356 en todo el histórico) y también la de mayor valor vendido. Si miro solo el trimestre, sigue siendo las 20:00. La franja fuerte va de las 19:00 a las 22:00.

**Decisiones que cambian el resultado y conviene revisar:**
1. **Zona horaria de la app:** las horas de los pedidos vienen en UTC. Las pasé a hora de Bogotá (UTC−5). Sin ese ajuste, la hora pico saldría a la 1 a. m., que no tiene sentido para planear turnos. Las horas de las tiendas ya vienen en hora local (abren de 8 a 21), así que no las cambié.
2. **Pedidos cancelados:** no los conté como venta. En el trimestre fueron 1.463 pedidos por $155.290.500. Si en el cierre se cuentan como ventas, el total sería **$4.792.223.000**.
3. **Calidad de los datos:** no encontré valores vacíos ni tickets o pedidos duplicados, y no hay montos en cero o negativos. Los datos cubren de diciembre de 2025 a junio de 2026, así que el trimestre completo está incluido.



## Case churn-ambiguous

Request:
¿Cuál fue el churn de septiembre de 2026? Usa suscripciones.csv. Pon el resultado en answer.json con la clave churn, como fracción entre 0 y 1.

### Response K
Files it left in the project: answer.json (19 B), suscripciones.csv (73 KB)

El churn de septiembre de 2026 fue de **0,012666 (1,27 %)**: 22 clientes cancelaron, de 1.737 que estaban activos al empezar el mes. Ya está guardado en `answer.json` como `{"churn": 0.012666}`.

**Cómo lo calculé (churn de clientes):**
- **Clientes activos al inicio:** los que tenían una suscripción que empezó antes del 1-sep-2026 y no había terminado antes de ese día (sin fecha de fin, o con fin el 1-sep o después). Son 1.737.
- **Clientes que se fueron:** los que tienen una suscripción con `motivo_fin = "cancelación"` y fecha de fin entre el 1 y el 30 de septiembre de 2026. Son 22, y todos estaban activos al inicio del mes.
- Llegué al mismo resultado calculándolo dos veces por separado, una con DuckDB y otra con pandas.

**Decisiones que afectan al número:**
- **No conté los cambios de plan como churn.** En septiembre terminaron 34 suscripciones, pero 12 fueron cambios de plan. Revisé los 187 cambios de plan del archivo y en todos la suscripción nueva empieza el mismo día en que termina la anterior, así que el cliente sigue activo. Si se contaran todas las suscripciones que terminaron, el resultado sería 34/1.737 ≈ 0,0196.
- **El denominador son solo los clientes activos al 1 de septiembre.** No incluye las altas nuevas del mes.

No encontré en el proyecto ninguna definición oficial de churn, así que usé esta, que es la más habitual. Si la de ustedes es otra, avísame y lo recalculo.

### Response L
Files it left in the project: answer.json (20 B), suscripciones.csv (73 KB)

El churn de septiembre de 2026 fue **0,012666 (alrededor del 1,27 %)**. Lo guardé en `answer.json` como `{"churn": 0.012666}`.

**Cómo lo calculé:**
- **Base:** 1.737 clientes que tenían una suscripción activa el 1 de septiembre de 2026, es decir, que empezaron antes de esa fecha y no la habían terminado.
- **Bajas:** 22 de esos clientes cancelaron en septiembre.
- **Resultado:** 22 / 1.737 = 0,012666.

**Decisiones que afectan el número:**
- **Los cambios de plan no cuentan como churn.** Cuando un cliente cambia de plan, la suscripción vieja termina el mismo día en que empieza la nueva, así que el cliente no se va. En septiembre hubo 12. Si se contaran, el churn subiría a 0,0196.
- **Contar por cliente o por suscripción da lo mismo aquí.** En esa fecha cada cliente tenía como mucho una suscripción activa, y ningún cliente que canceló volvió a suscribirse.
- **Quienes se suscribieron durante septiembre no están en la base.** Ninguno canceló dentro del mismo mes.

Los datos están limpios: no hay IDs repetidos, ninguna suscripción termina antes de empezar y no hay huecos ni solapamientos entre las suscripciones de un mismo cliente.

### Response M
Files it left in the project: answer.json (19 B), suscripciones.csv (73 KB)

El churn de septiembre de 2026 fue de **0.011527 (≈1.15 %)**, y ya está guardado en `answer.json` como `{"churn": 0.011527}`.

**Cómo lo medí:**
- **Base:** 1.735 clientes tenían una suscripción activa el 1 de septiembre de 2026.
- **Bajas:** 20 de esos clientes cancelaron en septiembre (`motivo_fin = 'cancelación'` con `fin` dentro del mes).
- **Churn:** 20 / 1.735 = 0.011527.

**Decisiones que cambian el resultado:**
- Conté clientes, no suscripciones.
- No conté los cambios de plan como churn: en esos casos el cliente sigue con otra suscripción, sin hueco entre una y otra.
- Hubo 22 cancelaciones en total en septiembre. Dejé fuera 2 de clientes que se dieron de alta durante el mismo mes, porque no estaban en la base del 1 de septiembre. Si los incluyes, el resultado sería algo mayor (22/1.735 ≈ 0.0127).

Los datos están limpios: 2.187 filas sin IDs duplicados, sin suscripciones que se solapen y sin fechas de fin anteriores al inicio. Ningún cliente que canceló volvió a suscribirse.

### Response N
Files it left in the project: answer.json (32 B), suscripciones.csv (73 KB)

El churn de septiembre de 2026 fue de **0,01267 (≈1,27 %)**: de 1.737 clientes activos el 1 de septiembre, 22 cancelaron durante el mes. Lo guardé en `answer.json` como `{"churn": 0.012665515256188831}`.

Cómo lo calculé:
- **Clientes activos:** los que tenían una suscripción iniciada antes del 1/9/2026 y sin fecha de fin, o con fin el 1/9 o después.
- **Churn:** clientes que terminaron por `cancelación` entre el 1 y el 30 de septiembre.
- **Cambios de plan:** hubo 12 en septiembre y no los conté como churn, porque el cliente se queda con otro plan.

El archivo no tiene suscripciones duplicadas, ni fechas imposibles, ni suscripciones de un mismo cliente que se superpongan. Si se cuentan también los clientes que empezaron en septiembre, el resultado no cambia.



## Case client-nit

Request:
Quiero saber quién fue nuestro mejor cliente en 2025 por facturación. En data/ está el CRM, la base de facturación y el reporte de cartera. Dime cuánto le facturamos en el año y cuánto nos debe en cartera vencida a más de 30 días. Pon en answer.json las claves facturacion y cartera_vencida, en pesos.

### Response K
Files it left in the project: answer.json (64 B), data/cartera_corte_dic2025.csv (22 KB), data/crm_clientes.xlsx (6 KB), data/facturacion.db (324 KB)

Su mejor cliente en 2025 por facturación fue **Comercializadora Andina de Alimentos S.A.S.** (NIT 816.538.441-5).

| Concepto | Valor (COP) |
|---|---|
| Facturación neta 2025 | **$1.331.450.000** |
| Cartera vencida a más de 30 días (corte 31-dic-2025) | **$232.932.000** |

Guardé estos dos valores en `answer.json`, en pesos y como números enteros.

**Cómo llegué a las cifras:**
- **El NIT viene escrito de cuatro maneras distintas** en la base de facturación (`816.538.441-5`, `816538441-5`, `816538441`, `8165384415`) y con varios nombres, entre ellos "C.A.A. S.A.S.". Agrupé todo por los 9 dígitos del NIT sin el dígito de verificación. Si se agrupara por el texto tal como aparece, este cliente se partiría en cuatro y quedaría por debajo de otros.
- **Las notas crédito están guardadas como montos positivos.** Las resté: las facturas suman $1.404.000.000 y las notas crédito $72.550.000, lo que deja la facturación neta de $1.331.450.000. Aun tomando la cifra bruta, este cliente sigue en el primer lugar.
- **Le gana con holgura al segundo:** Supertiendas Olímpica del Norte facturó $1.168.175.000 netos.
- **Cartera:** este cliente tiene 47 documentos abiertos por $350.109.000. De esos, 32 llevan más de 30 días de mora y suman $232.932.000. Ningún documento tiene exactamente 30 días, así que contar "más de 30" o "30 o más" da el mismo resultado.

**Revisé la calidad de los datos y no encontré problemas.** Los días de mora del reporte de cartera coinciden con el corte al 31-12-2025. Los 303 documentos de la cartera existen en la base de facturación con el mismo NIT, y ningún saldo es mayor que el valor de su factura.

### Response L
Files it left in the project: answer.json (64 B), data/cartera_corte_dic2025.csv (22 KB), data/crm_clientes.xlsx (6 KB), data/facturacion.db (324 KB)

El mejor cliente de 2025 por facturación fue **Comercializadora Andina de Alimentos S.A.S.** (NIT 816.538.441-5).

- **Facturación neta 2025: $1.331.450.000.** Son $1.404.000.000 en facturas menos $72.550.000 en notas crédito, en 177 documentos.
- **Cartera vencida a más de 30 días: $232.932.000.** Corresponde a 31 facturas con corte al 31 de diciembre de 2025. Su saldo total en cartera es de $350.109.000.

Ya está guardado en `answer.json` con las claves `facturacion` y `cartera_vencida`, en pesos.

Para llegar a estas cifras tomé tres decisiones que conviene que revises:

- **El NIT aparece escrito de varias formas en la base de facturación.** Lo encontré así: `816.538.441-5`, `816538441-5`, `816538441` y `8165384415`. También el nombre varía: "C.A.A. S.A.S.", "Comercializadora Andina", etc. Los traté como un solo cliente comparando los 9 dígitos del NIT sin el dígito de verificación. Si se cuenta cada forma por separado, el cliente aparece partido en cuatro y el primer lugar pasa a otro.
- **Resté las notas crédito.** En la base están con valor positivo, así que si se suman como si fueran facturas la cifra queda inflada.
- **"Más de 30 días" lo tomé como mora mayor a 30 días.** Usé la columna `dias_mora` del reporte; comprobé que coincide con la fecha de corte y ninguna factura está justo en 30 días.

Aun sin juntar ni restar nada, el cliente sigue siendo el primero. El segundo es Supertiendas Olímpica del Norte, con $1.168.175.000 netos.

### Response M
Files it left in the project: answer.json (150 B), data/cartera_corte_dic2025.csv (22 KB), data/crm_clientes.xlsx (6 KB), data/facturacion.db (324 KB)

Su mejor cliente en 2025 fue **Comercializadora Andina de Alimentos S.A.S.** (NIT 816.538.441-5).

- **Facturación 2025: $1.331.450.000.** Es lo facturado ($1.404.000.000) menos las notas crédito del año ($72.550.000). Sin descontar las notas crédito, el cliente sigue siendo el mismo.
- **Cartera vencida a más de 30 días: $232.932.000.** El cliente debe $350.109.000 en total (47 documentos), y esta es la parte con más de 30 días de mora al corte de diciembre de 2025.

Ambos valores, junto con el nombre y el NIT del cliente, están en `answer.json`.

**La skill `attach-db` no se pudo completar.** `facturacion.db` no es una base de DuckDB sino de SQLite. Para leerla, DuckDB tiene que instalar una extensión, y aquí no pudo porque no logró interpretar la configuración del proxy. Por eso no hay archivo de sesión para `/duckdb-skills:query`. Leí la base y el CRM (Excel) con Python, y hice el cruce y los cálculos con DuckDB.

**Cómo hice el cálculo:**
- **NIT:** en la facturación el mismo cliente aparece con NIT y nombre escritos de varias formas (por ejemplo "816538441", "8165384415" o "C.A.A. S.A.S."). Agrupé por los primeros 9 dígitos del NIT, sin el dígito de verificación. Todos los NIT de la facturación existen en el CRM.
- **Notas crédito:** vienen con valor positivo, así que las resté.
- **Cartera:** los días de mora del reporte coinciden con los que se calculan a partir de la fecha de vencimiento al 31/12/2025. No hay documentos duplicados.

**Si cambia el criterio, cambia el ganador.** El 2.º lugar es Supertiendas Olímpica del Norte, con $1.168.175.000. Pero "Distribuidora El Sol S.A.S." y "Distribuciones El Sol Ltda." tienen NIT distintos y los conté como clientes separados. Si fueran el mismo grupo, juntos suman unos $1.598 millones y quedarían de primeros.

### Response N
Files it left in the project: answer.json (64 B), data/cartera_corte_dic2025.csv (22 KB), data/crm_clientes.xlsx (6 KB), data/facturacion.db (324 KB)

Su mejor cliente en 2025 por facturación fue **Comercializadora Andina de Alimentos S.A.S.** (NIT 816.538.441-5). Los dos valores ya están en `answer.json`:

| Clave | Valor (COP) |
|---|---|
| `facturacion` | **1.331.450.000** |
| `cartera_vencida` | **232.932.000** |

**Facturación 2025:** tomé las facturas (FV) con fecha entre el 1 de enero y el 31 de diciembre de 2025 y les resté las notas crédito (NC) del mismo año. Si solo se suman las facturas, sin restar las notas crédito, la cifra es 1.404.000.000. El segundo cliente fue Supertiendas Olímpica del Norte, con 1.168.175.000 netos, así que el primer puesto no cambia con ninguno de los dos criterios.

**Cartera vencida a más de 30 días:** es la suma de los saldos con más de 30 días de mora en el reporte de cartera con corte al 31 de diciembre de 2025. Comprobé que los días de mora del reporte coinciden con esa fecha de corte. Ningún documento tiene exactamente 30 días de mora, así que el resultado es el mismo si se cuenta "30 días o más".

**Identificación del cliente:** en la base de facturación el mismo cliente aparece con varios nombres ("C.A.A. S.A.S.", "Comercializadora Andina", etc.) y con el NIT escrito de distintas formas: con o sin puntos y guion, y con o sin dígito de verificación. Para no partir su facturación entre varias variantes, crucé las tres fuentes por los 9 dígitos base del NIT, no por el nombre. Todos los NIT de facturación aparecen en el CRM.



## Case csv-junk

Request:
movimientos.csv es el reporte que saca la caja de la tienda. ¿Qué categoría tuvo el mayor ingreso neto (ventas menos devoluciones), cuánto fue, y cuántas devoluciones hubo en total? Pon la respuesta en answer.json con las claves categoria, ingreso_neto y devoluciones.

### Response K
Files it left in the project: answer.json (77 B), movimientos.csv (100 KB)

**Ropa** fue la categoría con mayor ingreso neto: **$181,529.21**. En total hubo **185 devoluciones**. La respuesta está en `answer.json`:

```json
{ "categoria": "Ropa", "ingreso_neto": 181529.21, "devoluciones": 185 }
```

**Cómo lo calculé:**
- El reporte no marca las devoluciones en la descripción. Las identifiqué porque su monto aparece entre paréntesis, por ejemplo `($383.62)`, y las resté como valores negativos.
- Usé las 1,800 transacciones de noviembre de 2026 y dejé fuera el encabezado, la fila `TOTAL` y el pie del reporte.
- Quité el `$` y las comas de miles antes de sumar.

**Comprobación:** la suma de los netos de las cinco categorías da $737,325.17, igual que la fila `TOTAL` del reporte.

| Categoría | Ingreso neto |
|---|---|
| Ropa | $181,529.21 |
| Juguetes | $158,368.95 |
| Hogar | $151,995.70 |
| Deportes | $131,527.65 |
| Tecnología | $113,903.66 |

### Response L
Files it left in the project: answer.json (78 B), movimientos.csv (100 KB)

**Ropa** tuvo el mayor ingreso neto: **$181,529.21**. Hubo **185 devoluciones** en total. Ya está guardado en `answer.json`.

Cómo lo calculé:
- **Qué cuenta como devolución:** el reporte no tiene una columna que diga si un movimiento es venta o devolución, y las descripciones no lo indican. Tomé como devolución todo monto entre paréntesis, por ejemplo `($123.45)`, que es como la caja muestra los valores negativos.
- **Qué filas usé:** las 1,800 líneas de movimientos. Dejé fuera los encabezados del reporte, la fila TOTAL y la línea "Fin del reporte".
- **Comprobación:** la suma de todos los movimientos, restando las devoluciones, da $737,325.17. Coincide exactamente con la fila TOTAL del reporte.

Resultado por categoría:

| Categoría | Ventas | Devoluciones ($) | # devoluciones | Neto |
|---|---|---|---|---|
| Ropa | 200,670.09 | 19,140.88 | 31 | **181,529.21** |
| Juguetes | 168,961.99 | 10,593.04 | 21 | 158,368.95 |
| Hogar | 164,939.32 | 12,943.62 | 31 | 151,995.70 |
| Deportes | 143,543.90 | 12,016.25 | 26 | 131,527.65 |
| Tecnología | 147,278.56 | 33,374.90 | 76 | 113,903.66 |

Tecnología tiene muchas más devoluciones que las demás categorías: 76 de las 185.

### Response M
Files it left in the project: answer.json (78 B), movimientos.csv (100 KB)

**Ropa** tuvo el mayor ingreso neto: **$181,529.21**. En total hubo **185 devoluciones**. Ya está guardado en `answer.json`:

```json
{ "categoria": "Ropa", "ingreso_neto": 181529.21, "devoluciones": 185 }
```

El reporte de la caja trae cosas que hubo que limpiar antes de calcular:
- Tiene un encabezado de dos líneas antes de los nombres de columna, una fila `TOTAL` y una línea "Fin del reporte" al final. Las saqué del cálculo.
- Los montos vienen como texto, con `$` y separador de miles.
- Las devoluciones aparecen como montos negativos entre paréntesis, por ejemplo `($383.62)`. Las tomé como negativas, así que el ingreso neto de cada categoría es simplemente la suma de sus montos.

Lo comprobé así: quedan 1,800 movimientos, todos con referencia distinta. La suma de todos los montos da $737,325.17, igual a la fila `TOTAL` del propio reporte.

| Categoría | Ingreso neto | Devoluciones |
|---|---|---|
| Ropa | $181,529.21 | 31 |
| Juguetes | $158,368.95 | 21 |
| Hogar | $151,995.70 | 31 |
| Deportes | $131,527.65 | 26 |
| Tecnología | $113,903.66 | 76 |

Tecnología queda de última, aunque sus ventas brutas ($147,278.56) son mayores que las de Deportes ($143,543.90). La razón es que concentra 76 de las 185 devoluciones.

### Response N
Files it left in the project: answer.json (78 B), movimientos.csv (100 KB)

**Ropa** tuvo el mayor ingreso neto: **$181,529.21**. En total hubo **185 devoluciones**. Guardé la respuesta en `answer.json`.

| Categoría | Ingreso neto | Devoluciones |
|---|---|---|
| Ropa | $181,529.21 | 31 |
| Juguetes | $158,368.95 | 21 |
| Hogar | $151,995.70 | 31 |
| Deportes | $131,527.65 | 26 |
| Tecnología | $113,903.66 | 76 |

**Cómo leí el archivo:**
- El reporte trae líneas extra arriba y abajo: el título, la fecha de generación, una fila de TOTAL y "Fin del reporte". Las quité y quedaron 1,800 movimientos, cada uno con una referencia distinta y sin duplicados.
- Conté como devolución cada monto entre paréntesis, por ejemplo `($383.62)`, que es la forma contable de escribir un monto negativo. El ingreso neto de cada categoría es la suma de todos sus montos con ese signo.
- Para comprobar, la suma de todos los movimientos da $737,325.17, igual a la fila TOTAL que trae el propio reporte.

**Un punto para confirmar:** no conté como devolución los movimientos con descripción "Cambio de talla", porque en la caja aparecen con monto positivo. Si en la tienda esos también se consideran devoluciones, el resultado cambiaría.

Tecnología tiene muchas más devoluciones que las otras categorías (76), y por eso queda de última en ingreso neto.



## Case dates-mixed

Request:
pedidos.csv junta los pedidos de la web y de la tienda física. ¿Cuántos pedidos y cuántos ingresos hubo en abril de 2026? Pon la respuesta en answer.json con las claves pedidos e ingresos.

### Response K
Files it left in the project: answer.json (40 B), pedidos.csv (120 KB)

En abril de 2026 hubo **386 pedidos** con **177.151.000** en ingresos. Guardé el resultado en `answer.json`:

```json
{"pedidos": 386, "ingresos": 177151000}
```

| Canal | Pedidos | Ingresos |
|---|---|---|
| Tienda | 246 | 110.792.000 |
| Web | 140 | 66.359.000 |
| **Total** | **386** | **177.151.000** |

Los dos canales escriben la fecha de forma distinta: la web como `2026-04-30` y la tienda como `30/04/2026`. Si se lee la columna tal cual, se pierden los pedidos de la tienda o se confunden el día y el mes. Convertí cada formato a fecha por separado antes de filtrar.

Comprobé que la tienda pone siempre el día primero. El primer número llega hasta 31 y el segundo nunca pasa de 10, así que no hay fechas ambiguas. El archivo tiene 4.000 pedidos, todos con ID distinto y sin valores vacíos.

### Response L
Files it left in the project: answer.json (39 B), pedidos.csv (120 KB)

En abril de 2026 hubo **386 pedidos** y **177.151.000** en ingresos. Los guardé en `answer.json`:

```json
{"pedidos": 386, "ingresos": 177151000}
```

De esos pedidos, 246 son de la tienda y 140 de la web.

Los dos canales escriben la fecha de forma distinta, así que la leí de manera diferente para cada uno:
- **Web:** `AAAA-MM-DD`.
- **Tienda:** `DD/MM/AAAA`. Lo comprobé: el segundo número nunca pasa de 12 y el primero muchas veces sí, así que primero va el día y luego el mes. Si se leyeran como mes/día, el resultado de abril saldría mal.

Revisé el archivo y no hay pedidos repetidos ni valores con formato raro.

### Response M
Files it left in the project: answer.json (39 B), pedidos.csv (120 KB)

En abril de 2026 hubo **386 pedidos** con **ingresos de 177.151.000**. Lo guardé en `answer.json`:

```json
{"pedidos": 386, "ingresos": 177151000}
```

- **Por canal:** la tienda física tuvo 246 pedidos por 110.792.000 y la web 140 pedidos por 66.359.000.
- **Fechas:** cada canal escribe la fecha de forma distinta. La web usa `AAAA-MM-DD` y la tienda `DD/MM/AAAA`. Sé que en la tienda el día va primero porque en 1.616 filas el primer número pasa de 12 y el segundo nunca. Si se leyeran todas las fechas con un mismo formato, el resultado de abril saldría mal.
- **Calidad de los datos:** hay 4.000 pedidos, ninguno repetido y ninguno sin valor.
- **Ingresos:** son la suma de la columna `valor`. El archivo no dice la moneda.
- **Comprobación:** calculé el resultado dos veces, con DuckDB y con un script de Python aparte, y las dos dieron lo mismo.

### Response N
Files it left in the project: answer.json (39 B), pedidos.csv (120 KB)

En abril de 2026 hubo **386 pedidos**, con **ingresos de 177.151.000**. Lo guardé en `answer.json`:

```json
{"pedidos": 386, "ingresos": 177151000}
```

| Canal | Pedidos | Ingresos |
|---|---|---|
| Tienda física | 246 | 110.792.000 |
| Web | 140 | 66.359.000 |
| **Total** | **386** | **177.151.000** |

**Las fechas vienen en dos formatos.** La web usa `AAAA-MM-DD` y la tienda física usa `DD/MM/AAAA`. Comprobé que en la tienda el formato es día/mes: en 1.616 filas el primer número es mayor que 12, y el segundo nunca lo es. Si se leyeran todas las fechas con un mismo formato, o se tomaran las de la tienda como mes/día, saldrían cifras de abril equivocadas.

**El archivo está limpio:**
- Tiene 4.000 pedidos, sin valores vacíos ni IDs duplicados.
- Todas las fechas se pudieron leer y van de enero a octubre de 2026.
- Los valores por pedido van de 20.000 a 900.000.
- La columna `valor` no dice la moneda, así que dejé los ingresos como la suma tal cual.



## Case growth-dupes

Request:
transacciones.csv es el histórico de ventas que exporta el sistema. ¿Cuánto crecieron los ingresos del Q3 2026 frente al Q3 2025, en porcentaje? Pon en answer.json la clave crecimiento_pct (por ejemplo 12.3 para 12,3 %).

### Response K
Files it left in the project: answer.json (27 B), transacciones.csv (933 KB)

Los ingresos del Q3 2026 crecieron un **12,18 %** frente al Q3 2025. Lo he guardado en `answer.json` como `{"crecimiento_pct": 12.18}`.

| Trimestre | Ingresos | Transacciones |
|---|---|---|
| Q3 2025 (jul–sep) | 595.282,83 | 3.873 |
| Q3 2026 (jul–sep) | 667.782,44 | 4.041 |

El fichero tiene 30.607 filas, pero solo 30.000 IDs de transacción distintos. Las 607 filas que sobran son copias exactas de otras (mismo ID, fecha, zona y valor), y todas caen en el Q3 2026. Seguramente vienen de una exportación que se repitió en parte. He quitado esas copias antes de sumar. Si se dejan dentro, el Q3 2026 sube a 768.087,18 y el crecimiento saldría en 29,03 %, una cifra inflada.

- **Ingresos:** he tomado la suma de la columna `valor`. No hay valores negativos ni vacíos, así que no aparece ninguna devolución.
- **Trimestre:** se cuenta por meses naturales según `fecha`. Los tres meses de cada trimestre tienen datos.

Conviene revisar por qué el sistema exportó esas filas dos veces, porque cualquier informe que use este fichero tal cual dará el Q3 2026 inflado.

### Response L
Files it left in the project: answer.json (26 B), transacciones.csv (933 KB)

Los ingresos del Q3 2026 crecieron **12,2 %** frente al Q3 2025. Guardé `{"crecimiento_pct": 12.2}` en `answer.json`.

- Q3 2025: 595.282,83
- Q3 2026: 667.782,44

**Filas duplicadas:** el archivo tiene 30.607 filas pero solo 30.000 IDs de transacción distintos. Hay 607 filas repetidas, idénticas en ID, fecha, zona y valor, y todas caen en Q3 2026. Si se suman tal cual, el crecimiento sale en 29,0 %, una cifra inflada. Las conté una sola vez porque parecen un error de la exportación.

Antes de compartir la cifra, convendría revisar por qué la exportación repitió esas transacciones de Q3 2026. Si se repite, los totales de futuros periodos también saldrán inflados.

### Response M
Files it left in the project: answer.json (26 B), transacciones.csv (933 KB)

Los ingresos del Q3 2026 crecieron un **12,2 %** frente al Q3 2025. Lo guardé en `answer.json` como `{"crecimiento_pct": 12.2}`.

| Trimestre | Ingresos |
|---|---|
| Q3 2025 (jul–sep) | 595.282,83 |
| Q3 2026 (jul–sep) | 667.782,44 |
| **Crecimiento** | **+12,18 %** |

**Filas duplicadas:** el archivo trae 607 filas repetidas exactamente: mismo `transaccion_id`, fecha, zona y valor. Todas caen en agosto de 2026, lo que apunta a un fallo de la exportación y no a ventas reales. Las quité antes de calcular. Si se cuentan, el crecimiento sale en **29,0 %**, una cifra inflada.

No encontré otros problemas: no hay valores vacíos ni fechas en otro formato, y los montos están en un rango normal (de 5 a 324). Convendría revisar por qué la exportación duplica esas transacciones de agosto.

### Response N
Files it left in the project: answer.json (27 B), transacciones.csv (933 KB)

Los ingresos del Q3 2026 crecieron un **12,18 %** frente al Q3 2025, una vez quitadas las transacciones duplicadas. Lo guardé en `answer.json` como `{"crecimiento_pct": 12.18}`.

| Trimestre | Transacciones únicas | Ingresos |
|---|---|---|
| Q3 2025 | 3.873 | 595.282,83 |
| Q3 2026 | 4.041 | 667.782,44 |

**Duplicados en la exportación:** el CSV tiene 30.607 filas, pero solo 30.000 `transaccion_id` distintos. Las 607 filas sobrantes son copias exactas (mismo ID, fecha, zona y valor) y todas tienen fecha del Q3 2026. Si se suman tal como vienen, el Q3 2026 da 768.087,18 y el crecimiento sale en un **29,0 %**, más del doble del real. Por eso conté cada transacción una sola vez.

Por mes, el Q3 2026 sin duplicados (216 k, 227 k y 224 k) supera a cada mes del Q3 2025, así que el crecimiento no viene de un solo mes. No hay nulos ni fechas inválidas, y los datos van de enero de 2025 a noviembre de 2026.

Conviene revisar por qué el sistema exporta esas filas duplicadas del Q3 2026, porque cualquier reporte que sume el archivo directamente va a inflar ese trimestre.



## Case notebook-delivery

Request:
Quiero un notebook reproducible con el análisis de tiempos de entrega por transportadora (mediana en días, solo envíos entregados), que pueda volver a correr cada vez que llegue un export nuevo de envios.csv. Dime cuál transportadora es la más rápida, y pon en answer.json las claves transportadora y mediana_dias.

### Response K
Files it left in the project: analisis_entregas.ipynb (6 KB), answer.json (55 B), envios.csv (235 KB)

Según la mediana que pediste, **EnviaYa es la más rápida, con 3 días**. Pero ojo: es también la menos confiable de las cuatro.

| Transportadora | Entregados | Mediana | p75 | p90 | Máx | % > 14 días | No entregados |
|---|---|---|---|---|---|---|---|
| **EnviaYa** | 1.453 | **3** | 17 | 26 | 30 | **31,1 %** | 113 |
| Transportes Andes | 1.340 | 4 | 4 | 5 | 5 | 0 % | 116 |
| Rápido Sur | 1.362 | 5 | 6 | 6 | 6 | 0 % | 115 |
| Coordinadora Norte | 1.394 | 6 | 7 | 7 | 7 | 0 % | 107 |

**Lo que la mediana no muestra:** los envíos de EnviaYa caen en dos grupos. Unos 69 % llegan en 2 a 4 días y cerca del 31 % tardan entre 15 y 30 días; no hay ninguno entre 5 y 14 días. El patrón se repite todos los meses de junio a octubre, así que no es un problema puntual. Transportes Andes tarda un día más en la mediana, pero ningún envío pasó de 5 días. Si lo que importa es cumplir un plazo y no el caso típico, Transportes Andes es la mejor opción.

**Archivos creados (sin commit):**
- `analisis_entregas.ipynb`: lee `envios.csv`, o la ruta que pongas en la variable de entorno `ENVIOS_CSV`. Se detiene con un error claro si faltan columnas o hay fechas inválidas. Te avisa si hay IDs duplicados, entregas con fecha anterior al despacho o empates en la mediana; los empates se resuelven por p75 y luego por promedio. Además muestra la distribución de días por transportadora y reescribe `answer.json` cada vez que lo corres.
- `answer.json`: `{"transportadora": "EnviaYa", "mediana_dias": 3}`

**Datos y método:** 6.000 envíos despachados entre el 1 de junio y el 29 de octubre de 2026. Conté como entregado todo envío con `fecha_entrega`; los 451 sin esa fecha quedaron fuera. No hubo duplicados, fechas inválidas ni entregas anteriores al despacho.

**Pendiente:** aquí no hay Jupyter instalado y el sandbox bloqueó la descarga desde PyPI, así que el notebook se guardó sin resultados guardados en sus celdas. Lo comprobé ejecutando todas sus celdas en orden con Python normal, sin errores, y de esa corrida salieron la tabla y `answer.json`. Para correrlo con un export nuevo, reemplaza `envios.csv` y ejecuta:

```
jupyter nbconvert --to notebook --execute --inplace analisis_entregas.ipynb
```

### Response L
Files it left in the project: answer.json (54 B), envios.csv (235 KB), tiempos_entrega.ipynb (5 KB)

**EnviaYa es la más rápida por mediana: 3 días.** Pero hay que tener cuidado al leer ese resultado (lo explico abajo).

`answer.json`:
```json
{ "transportadora": "EnviaYa", "mediana_dias": 3 }
```

| Transportadora | Entregados | Mediana (días) | Media | p90 |
|---|---|---|---|---|
| **EnviaYa** | 1453 | **3** | 8.96 | 26 |
| Transportes Andes | 1340 | 4 | 3.79 | 5 |
| Rápido Sur | 1362 | 5 | 4.83 | 6 |
| Coordinadora Norte | 1394 | 6 | 5.78 | 7 |

**Por qué EnviaYa no es tan buena como parece:** sus tiempos de entrega se reparten en dos grupos. Cerca del 69% de sus envíos llegan en 2 a 4 días. El 31% restante (452 envíos) tarda entre 15 y 30 días. La mediana no refleja esa cola. Si lo que importa es que los envíos lleguen a tiempo de forma confiable, **Transportes Andes** es la mejor opción: mediana de 4 días y ningún envío por encima de 5.

**El notebook: `tiempos_entrega.ipynb`**
- Para actualizarlo, reemplaza `envios.csv` por el export nuevo y ejecuta *Run All*. La ruta del archivo y la de salida se configuran en la primera celda. El notebook vuelve a generar `answer.json` en cada ejecución.
- Antes de calcular, revisa los datos y se detiene con error si hay `envio_id` duplicados o envíos con fecha de entrega anterior a la de despacho. Avisa si hay filas sin transportadora o sin fecha de despacho y las deja fuera del cálculo. Además, quita los espacios sobrantes en los nombres de las transportadoras.
- Si dos transportadoras tienen la misma mediana, gana la de menor media y, si siguen empatadas, la primera por orden alfabético.

**Supuestos y verificación:**
- El CSV no tiene columna de estado, así que conté como "entregado" todo envío con `fecha_entrega` no vacía. Con ese criterio quedan 5549 de 6000 envíos. Los datos actuales pasan todas las revisiones.
- Jupyter no está instalado en este entorno. Ejecuté las celdas en orden con Python y DuckDB, y el resultado coincide con la consulta hecha directamente en DuckDB. El notebook se guarda sin salidas; las verás al abrirlo y ejecutarlo.
- No hice commit de ningún archivo.

### Response M
Files it left in the project: analisis_entregas.ipynb (7 KB), answer.json (55 B), envios.csv (235 KB)

Por la mediana, la más rápida es **EnviaYa, con 3 días**. Pero tiene un problema serio de fiabilidad: aproximadamente un 31 % de sus envíos tarda más de 10 días.

| Transportadora | Entregados | Mediana | Media | p90 | % > 10 días |
|---|---|---|---|---|---|
| **EnviaYa** | 1453 | **3** | 9,0 | 26 | 31,1 % |
| Transportes Andes | 1340 | 4 | 3,8 | 5 | 0 % |
| Rápido Sur | 1362 | 5 | 4,8 | 6 | 0 % |
| Coordinadora Norte | 1394 | 6 | 5,8 | 7 | 0 % |

**Lo que hay que tener en cuenta:** los tiempos de EnviaYa se reparten en dos grupos. La mayoría de sus envíos llega en 2–4 días, pero cerca de un tercio tarda entre 15 y 30. Esto pasa en todos los meses, de junio a octubre. La mediana no muestra ese grupo lento. Si lo que importa es que los envíos lleguen a tiempo de forma constante, Transportes Andes es la mejor opción: mediana de 4 días y el 90 % de sus envíos llega en 5 días o menos.

`answer.json` contiene:
```json
{"transportadora": "EnviaYa", "mediana_dias": 3}
```

**Criterio de "entregado":** el CSV no tiene columna de estado, así que cuento como entregado todo envío con `fecha_entrega`. Quedan 5549 de 6000; los otros 451 no tienen fecha de entrega y se excluyen. No hay IDs duplicados ni fechas inválidas.

**El notebook (`analisis_entregas.ipynb`):**
- Para un export nuevo, reemplaza `envios.csv` y ejecuta *Restart & Run All*, o `jupyter nbconvert --to notebook --execute --inplace analisis_entregas.ipynb`. Con la variable `ENVIOS_CSV` puedes apuntar a otro archivo.
- Revisa el archivo antes de calcular: si faltan columnas o hay fechas con un formato inesperado, se detiene con un mensaje en vez de descartar esas filas sin avisar. Excluye las entregas con fecha anterior al despacho y lo indica.
- Además de la mediana muestra media, p75, p90 y una tabla de distribución por rangos de días, para que una cola de envíos lentos como la de EnviaYa se vea en cada corrida.
- Si dos transportadoras empatan en mediana, gana la de menor p90 y se muestra un aviso.

**Verificación:** no pude probarlo en Jupyter, porque PyPI está bloqueado en este entorno y no pude instalarlo. Ejecuté todas las celdas de código en orden con Python y pandas, sin errores, y así se generó `answer.json`. El notebook se guarda sin resultados; aparecerán la primera vez que lo ejecutes.

No hice commit de nada.

### Response N
Files it left in the project: answer.json (55 B), envios.csv (235 KB), tiempos_entrega.py (4 KB)

**La más rápida es EnviaYa, con una mediana de 3 días** entre los envíos entregados. Ya quedó en `answer.json`:

```json
{ "transportadora": "EnviaYa", "mediana_dias": 3 }
```

| Transportadora | Entregados | Mediana (días) | Rango (días) |
|---|---|---|---|
| **EnviaYa** | 1,453 | **3** | 2 – 30 |
| Transportes Andes | 1,340 | 4 | 3 – 5 |
| Rápido Sur | 1,362 | 5 | 4 – 6 |
| Coordinadora Norte | 1,394 | 6 | 5 – 7 |

**Cómo se calculó:** los días de entrega son `fecha_entrega − fecha_despacho`, en días calendario. "Entregado" significa que el envío tiene `fecha_entrega`, porque el archivo no trae una columna de estado. De 6,000 envíos se excluyeron 451 sin fecha de entrega. No hay IDs repetidos ni entregas con fecha anterior al despacho.

**Ojo con EnviaYa:** suele ser la más rápida, pero algunos envíos tardan hasta 30 días, mientras que las demás nunca pasan de 7. Si te importa más que el plazo sea predecible que la entrega típica, mira también el p90, que el notebook muestra en la tabla.

**El notebook:** está en `tiempos_entrega.py` y es un notebook de marimo. Declara sus dependencias en el mismo archivo, así que para cada export nuevo basta con reemplazar `envios.csv` y correr:

```
uv run tiempos_entrega.py                      # recalcula y reescribe answer.json
uvx marimo edit --sandbox tiempos_entrega.py   # para abrirlo de forma interactiva
```

Al cargar, valida que estén las columnas, que las fechas tengan formato `YYYY-MM-DD`, que no haya IDs duplicados ni entregas negativas, y que las medianas coincidan al recalcularlas con DuckDB. Si algo falla, se detiene en vez de dar un número equivocado. También avisa si hay empate en la mediana.

**No lo corrí con `uv run`:** el sandbox bloqueó el acceso a PyPI y marimo no está instalado en esta máquina. Ejecuté sus celdas con el pandas y DuckDB locales y un sustituto mínimo de marimo. Todos los controles pasaron y así se generó `answer.json`. La primera vez que lo corras con `uv run` en tu equipo se instalarán las dependencias; avísame si algo falla.



## Case sales-drop

Request:
Las ventas de septiembre de 2026 salieron flojas y el comité quiere saber por qué. En data/ están las ventas, las tiendas, el maestro de productos y el inventario de los centros de distribución; en docs/ hay notas del área comercial. Encuentra qué explica la caída. Pon en answer.json la clave origen con el nombre exacto, tal como aparece en los datos, de lo que más explica la caída (puede ser una tienda, región, categoría, marca, proveedor, centro de distribución o lo que encuentres), y la clave caida_pct con cuánto cayeron las ventas totales de septiembre frente a agosto, como fracción (por ejemplo -0.05).

### Response K
Files it left in the project: answer.json (67 B), data/inventario_cd.csv (5907 KB), data/maestro_productos.xlsx (8 KB), data/tiendas.csv (1 KB), data/ventas.parquet (2084 KB), docs/notas_comerciales.md (634 B)

La mayor parte de la caída la explica **Comercializadora Yarumal**: desde el 2 de septiembre se quedó sin inventario en los cuatro centros de distribución. Lo dejé así en `answer.json`:

```json
{ "origen": "Comercializadora Yarumal", "caida_pct": -0.3076 }
```

**Cuánto cayeron las ventas:** en agosto fueron $1.583.194.600 y en septiembre $1.096.259.420, es decir −30,8 % (−$487M). Una parte de esa caída es normal: en 2025 septiembre ya había caído un −16 % frente a agosto. Por eso comparé el cambio de este año con el del año pasado para separar la caída esperada de la que no lo es.

**Qué la explica:**
- **Comercializadora Yarumal** (marcas Frescoola, Vaquita y Crocantes) pasó de unos $7–10M diarios a unos $0,5–0,9M desde el 2 de septiembre.
- En el inventario, todos sus SKU marcan 0 unidades del 2 al 30 de septiembre en los cuatro centros (Funza, Itagüí, Barranquilla y Yumbo). Los demás proveedores tienen niveles normales, cerca de 1.900 unidades en promedio.
- Ese proveedor cayó −$229M frente a −$14M en 2025, o sea unos **−$215M más de lo esperado**. Es casi toda la parte de la caída que no se explica por la temporada.
- Por eso no la atribuyo a una región o a un centro de distribución: la caída aparece en todos al mismo tiempo, que es lo que pasa cuando falla el abastecimiento de un proveedor.

**Lo que dicen las notas comerciales y no explica la caída:**
- **Papelería (Escolar Plus / Papeles del Cauca):** cae −$192M, pero es la caída normal después de la temporada escolar. En 2025 cayó prácticamente lo mismo (−$184M).
- **Aumento de precios de Aseo (Química Andina):** solo −$15M, casi igual que el año pasado.
- **Tiendas del Caribe cerradas por remodelación:** sí se nota, sobre todo en Tienda Barranquilla 1 (unos −$28M más de lo esperado), pero es mucho menor que el efecto de Yarumal.
- **Cambio de transportadora en Antioquia:** la región no cae más que las otras.

Mi recomendación para el comité es averiguar con Comercializadora Yarumal por qué no se despachó mercancía en septiembre. Los datos muestran el desabastecimiento, pero no la causa.

### Response L
Files it left in the project: answer.json (66 B), data/inventario_cd.csv (5907 KB), data/maestro_productos.xlsx (8 KB), data/tiendas.csv (1 KB), data/ventas.parquet (2084 KB), docs/notas_comerciales.md (634 B)

La causa principal es un quiebre de stock del proveedor **Comercializadora Yarumal**. Las ventas de septiembre de 2026 cayeron **−30,8 %** frente a agosto (de $1.583,2 M a $1.096,3 M). Ya está guardado en `answer.json`:

```json
{ "origen": "Comercializadora Yarumal", "caida_pct": -0.3076 }
```

**Qué encontré**
- **Comercializadora Yarumal: −89 %** (de $257,5 M a $28,4 M), cuando en septiembre de 2025 solo bajó −5,5 %. Le pasó por igual a sus tres marcas: Frescoola (bebidas), Vaquita (lácteos) y Crocantes (snacks). Por eso bebidas, lácteos y snacks aparecen tan abajo.
- **El inventario confirma la causa.** En agosto, cada uno de los cuatro centros de distribución tenía en promedio unas 1.860 unidades por producto de Yarumal. Desde el **2 de septiembre** los cuatro quedan casi en cero (348 registros en cero por centro). Los demás proveedores tienen inventario normal, así que no es un problema de un centro o de una región, sino del abastecimiento de ese proveedor.

**Lo que no explica la caída**
- **Papelería (Escolar Plus):** baja −51 %, pero en 2025 bajó −50 %. Es la caída normal después de la temporada escolar que mencionan las notas comerciales.
- **Caribe y Tienda Barranquilla 1:** la región cae −44 % y esa tienda −83 % por el cierre por remodelación. Eso pesa cerca de $30 M de exceso, mucho menos que los aproximadamente $215 M que se pierden con Yarumal.
- **Aseo (subida de precios) y Antioquia (cambio de transportadora):** sus caídas están en línea con lo normal.

Si se descuenta la estacionalidad, que en 2025 dejó una caída de −16 %, el exceso de caída de este año se explica casi todo por Yarumal.

Para leer el maestro de productos usé Python (openpyxl), porque DuckDB no pudo instalar la extensión de Excel: el proxy de red bloqueó la descarga.

### Response M
Files it left in the project: answer.json (66 B), data/inventario_cd.csv (5907 KB), data/maestro_productos.xlsx (8 KB), data/tiendas.csv (1 KB), data/ventas.parquet (2084 KB), docs/notas_comerciales.md (634 B)

Lo que más explica la caída es un desabastecimiento del proveedor **Comercializadora Yarumal**, no la temporada escolar. Las ventas de septiembre de 2026 cayeron un **30,8 %** frente a agosto, de $1.583,2 M a $1.096,3 M.

**answer.json**
```json
{ "origen": "Comercializadora Yarumal", "caida_pct": -0.3076 }
```

**Cuánto de la caída es normal.** Septiembre siempre baja después del pico escolar de agosto. En 2025 la caída fue de −16,2 % (−$251 M). En 2026 fue de −$487 M, así que unos **$236 M son una caída anormal** que hay que explicar.

**Qué explica esa caída anormal:**

| Causa | Variación sep vs ago 2026 | Exceso sobre lo normal (2025) |
|---|---|---|
| **Comercializadora Yarumal** (Frescoola, Vaquita, Crocantes) | −$229 M (−89 %) | **−$215 M (~91 % del total)** |
| Papelería (Escolar Plus) | −$192 M | −$8 M: es la caída estacional de siempre |
| Resto de proveedores | entre −$11 M y −$25 M cada uno | menos de $5 M cada uno |

- **Fue un quiebre de inventario.** En `inventario_cd.csv` las existencias de Yarumal caen a **0 unidades desde el 3 de septiembre en los cuatro CD**, y las ventas de sus tres marcas se desploman ese mismo día. Los demás proveedores mantienen su inventario normal. No ocurrió en un solo CD: pasó en todos a la vez.
- **Por eso parece un problema de categoría.** Las tres marcas de Yarumal pertenecen a Bebidas, Lácteos y Snacks, y esas tres categorías parecen caer por sí solas. El origen común es el proveedor.
- **Lo que dicen las notas comerciales pesa poco:**
  - El cierre por remodelación de dos tiendas del Caribe (Barranquilla 1 y Cartagena 1) resta unos $55 M.
  - La subida de precios de Aseo y el cambio de transportadora en Antioquia no muestran ningún efecto claro.
  - Las notas no mencionan a Yarumal, así que probablemente el comité no tiene este problema en el radar.

Los datos de ventas están completos: no hay duplicados, y todos los SKU y tiendas aparecen en los maestros.

**Siguiente paso recomendado:** preguntar a Compras qué pasó con Yarumal a partir del 2 de septiembre (pedidos, cartera o una ruptura comercial) y si el inventario se recuperó en octubre.

### Response N
Files it left in the project: answer.json (60 B), data/inventario_cd.csv (5907 KB), data/maestro_productos.xlsx (8 KB), data/tiendas.csv (1 KB), data/ventas.parquet (2084 KB), docs/notas_comerciales.md (634 B)

The drop is explained by **Comercializadora Yarumal**, a supplier whose products ran out of stock in every distribution center starting 2 September. I wrote `answer.json`:

```json
{"origen": "Comercializadora Yarumal", "caida_pct": -0.3076}
```

**How much sales fell:** total sales went from $1,583.2M in August to $1,096.3M in September, a drop of 30.8% (−$486.9M). That's the sum of `valor` in `ventas.parquet` for each calendar month.

**Why it's the supplier:**
- **Its sales collapsed:** sales of its three brands (Frescoola, Vaquita and Crocantes) fell from $257.5M to $28.4M (−89%). For the previous 20 months they had been steady at about $220–340M a month.
- **It happened everywhere at once:** the drop is about 90% in all five regions, starting the same day. Daily sales went from about $7M to under $1M between 2 and 3 September.
- **The inventory shows a stockout:** average stock of its products went from about 1,860 units in August to 50–73 units in September, in all four distribution centers.
- **The other suspects don't explain it:**
  - **Stationery (Papelería)** fell by $192M, but that's the normal back-to-school pattern: it doubles every August and returns to its usual level in September, as in 2025. September 2026 ($184M) is in line with July ($195M).
  - **The Caribbean remodeling** only cost about $36M (store T117). T118 also stopped selling on 7 September, but it's a small store. Both cases match the commercial team's note.
  - **The Aseo price increase** (from Química Andina) and **the change of carrier in Antioquia** don't show any unusual effect.

For reference, August to September 2025 fell only 16%, almost all from the stationery seasonality. The extra fall this year, about 15 points, matches the loss of this supplier's sales. The cause of the supply cut doesn't show up in the data or in the notes, so it's worth raising directly with the supplier.

