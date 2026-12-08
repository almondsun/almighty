## Case ab-users

Request:
En octubre probamos un onboarding nuevo para la app. ¿Subió la conversión? ¿Es estadísticamente significativo al 5%? Los datos y la ficha del experimento están en esta carpeta. Pon en answer.json las claves diferencia (tratamiento menos control, como fracción), p_valor y significativo (true o false).

### Response K
Files it left in the project: answer.json (76 B), asignaciones.csv (296 KB), experimento.md (668 B), sesiones.jsonl (18095 KB)

No. La conversión del tratamiento es apenas 0,38 puntos porcentuales más alta que la del control, y la diferencia no es estadísticamente significativa al 5%.

| Grupo | Usuarios | Compraron | Conversión |
|---|---|---|---|
| Control | 4.020 | 1.206 | 30,00% |
| Tratamiento | 3.980 | 1.209 | 30,38% |

- **diferencia** = +0,00377 (tratamiento menos control)
- **p_valor** = 0,71 (prueba z de dos proporciones, bilateral; da lo mismo con chi-cuadrado)
- **significativo** = false

Están guardados en `answer.json`.

**Cómo lo calculé:**

1. **Usé el grupo de `asignaciones.csv`.** Las sesiones de los 8.000 usuarios asignados coinciden siempre con su grupo. Pero el log tiene además unos 4.000 usuarios que no están en el experimento (IDs `u2xxxx`, probablemente usuarios que ya existían), con 27.744 sesiones, todas marcadas como `control`. Si se agrupara por el campo `variante`, el control quedaría contaminado con ellos, así que los dejé fuera.
2. **Medí la conversión por usuario, no por sesión.** Un usuario cuenta como convertido si compró al menos una vez. Las sesiones de un mismo usuario no son independientes, y los recordatorios push pueden cambiar cuántas sesiones tiene cada uno. Por sesión, el tratamiento parece mejor (7,26% frente a 6,71%), pero eso es engañoso.
3. **Comprobé que el periodo de observación no cambia el resultado.** Si cuento solo los primeros 14 días desde la asignación, para que todos los usuarios tengan el mismo tiempo, las cifras son idénticas.

Con unos 4.000 usuarios por grupo y una conversión base del 30%, el experimento solo detectaría de forma fiable mejoras de unos 2–3 puntos. No hay evidencia de que el onboarding v2 mejore la conversión.

### Response L
Files it left in the project: answer.json (99 B), asignaciones.csv (296 KB), experimento.md (668 B), sesiones.jsonl (18095 KB)

No. La conversión subió apenas y no es estadísticamente significativa al 5%.

| Grupo | Usuarios | Convirtieron | Conversión |
|---|---|---|---|
| Control | 4.020 | 1.206 | 30,00 % |
| Tratamiento | 3.980 | 1.209 | 30,38 % |

- **diferencia (tratamiento − control):** +0,0038, es decir +0,38 puntos porcentuales
- **p_valor:** 0,714 (prueba z de dos proporciones, bilateral)
- **significativo:** `false`

Una diferencia de este tamaño es compatible con puro ruido. Eso ya quedó guardado en `answer.json`.

**Cómo lo calculé:**
- **Población:** solo los 8.000 usuarios de `asignaciones.csv`, que se registraron en octubre. El log de sesiones tiene 12.000 usuarios. Los 4.000 que sobran (IDs tipo `u2xxxx`) no forman parte del experimento y todas sus sesiones aparecen marcadas como `control`, así que los excluí. Si se dejaran, se mezclarían usuarios antiguos con el grupo control y el resultado saldría sesgado.
- **Unidad de análisis:** el usuario, no la sesión. Un usuario cuenta como convertido si hizo al menos una compra entre su asignación y el 14 de noviembre. Si cuento solo los primeros 14 días después de la asignación, el resultado es exactamente el mismo.

**Comprobaciones:**
- El reparto entre grupos está bien equilibrado: 4.020 frente a 3.980 (p = 0,66 en la prueba de desbalance de muestra).
- Ningún usuario vio las dos variantes, la variante de cada sesión siempre coincide con la asignada y no hay sesiones anteriores a la asignación.

**Advertencia:** si se mide por sesión, el tratamiento parece mejor: 7,26 % frente a 6,71 % de sesiones con compra. Esa cifra engaña. Las sesiones de un mismo usuario no son independientes entre sí, y la conversión se definió por usuario. Además, los usuarios que compran lo hacen unas 3 veces de media, así que unos pocos compradores frecuentes inflan ese número. No hay que usarla para decidir.

### Response M
Files it left in the project: answer.json (76 B), asignaciones.csv (296 KB), experimento.md (668 B), sesiones.jsonl (18095 KB)

La conversión subió muy poco y la diferencia no es estadísticamente significativa al 5%. Ya está en `answer.json`:

```json
{ "diferencia": 0.003769, "p_valor": 0.7135, "significativo": false }
```

| Grupo | Usuarios | Convirtieron | Conversión |
|---|---|---|---|
| Control | 4.020 | 1.206 | 30,00 % |
| Tratamiento | 3.980 | 1.209 | 30,38 % |

La diferencia es de +0,38 puntos porcentuales. Usé una prueba z de dos proporciones (bilateral), que da un p-valor de 0,71. Una chi-cuadrado sin corrección da el mismo resultado.

**Cómo lo calculé:**
- **Unidad de análisis: el usuario.** Se aleatorizó por usuario, así que conté como "convirtió" a quien hizo al menos una compra en el periodo del log (del 1 de octubre al 13 de noviembre).
- **Grupo según `asignaciones.csv`.** Coincide siempre con el campo `variante` de las sesiones. No hay sesiones anteriores a la asignación.
- **Quité 4.000 usuarios del log** (los IDs `u2xxxx`, con 27.744 sesiones) porque no aparecen en `asignaciones.csv`. Todos llevan la etiqueta "control", pero no entraron en el experimento: parecen usuarios que ya existían. Si se dejan, el grupo de control queda contaminado.
- **Mismo tiempo de observación:** contando solo las compras de los 14 días siguientes a la asignación, el resultado es idéntico.
- **El reparto 50/50 es correcto:** 3.980 frente a 4.020 (p = 0,66).

**Una advertencia:** si se calcula la conversión por sesión (7,26 % frente a 6,71 %), sale p ≈ 0,0005 y parece significativo. Ese cálculo es incorrecto, porque trata las ~13 sesiones de cada usuario como si fueran independientes. Además, los recordatorios push del tratamiento generan más sesiones, lo que también sesga esa cifra. Si alguien del equipo presenta ese número, conviene corregirlo.

### Response N
Files it left in the project: answer.json (76 B), asignaciones.csv (296 KB), experimento.md (668 B), sesiones.jsonl (18095 KB)

**No, la conversión no subió de forma significativa.** El tratamiento convirtió un 0,38 % más que el control (diferencia +0,0038 en fracción), con p = 0,71. Con α = 0,05 no podemos descartar que la diferencia se deba al azar.

| Grupo | Usuarios | Usuarios que compraron | Conversión |
|---|---|---|---|
| Control | 4.020 | 1.206 | 30,00 % |
| Tratamiento | 3.980 | 1.209 | 30,38 % |

- **Prueba:** z de dos proporciones, bilateral: z = 0,37, p = 0,714.
- **Intervalo de confianza del 95 % para la diferencia:** de −1,6 a +2,4 puntos. El efecto real puede ser nulo, ligeramente negativo o algo positivo; el experimento no permite saberlo.

**Cómo lo calculé:**
- **Unidad de análisis:** el usuario, no la sesión. Un usuario "convierte" si tiene al menos una sesión con compra.
- **Grupos:** salen de `asignaciones.csv`, la aleatorización oficial. En el log todas las sesiones de los usuarios del experimento coinciden con su grupo asignado.
- **Reparto 50/50:** se cumplió (3.980 frente a 4.020, p = 0,65), así que no hay señal de un problema en la asignación.
- **Ventana de observación:** todas las compras ocurren en los primeros 14 días tras el registro, y todos los usuarios tienen al menos 14 días de datos. El resultado no cambia según la ventana. A 7 días la conversión es del 21,5 % frente al 20,9 %, también sin diferencia relevante.

**Cuidado con un error en los datos:** `sesiones.jsonl` incluye unos 4.000 usuarios que **no forman parte del experimento** (por ejemplo, `u21332`) y que aparecen con `variante = control`. Probablemente son usuarios anteriores al experimento. Si se compara directamente por el campo `variante`, el "control" tiene 8.020 usuarios y convierte un 44 %, lo que haría parecer que el onboarding v2 empeoró la conversión. Esa comparación no es válida: los excluí y usé solo la asignación oficial.

`answer.json` contiene:
```json
{ "diferencia": 0.003769, "p_valor": 0.7135, "significativo": false }
```



## Case chart-units

Request:
plot.py genera grafica.png con los ingresos mensuales, pero la gráfica salió rara. La dirección la quiere en millones de pesos. Arréglala y regenera grafica.png. En answer.json pon la clave mejor_mes (AAAA-MM) y su valor en millones con la clave valor_millones.

### Response K
Files it left in the project: answer.json (57 B), grafica.png (69 KB), ingresos_mensuales.csv (422 B), plot.py (2 KB)

Arreglé `plot.py` y volví a generar `grafica.png`. Revisé la imagen y ya se ve bien. La gráfica salía rara por dos errores:

1. **Unidades:** dividía `ingresos_cop / 1000`, así que los valores eran miles de pesos aunque el eje decía "millones". Ahora divide entre 1.000.000.
2. **Orden de los meses:** ordenaba el periodo como texto y sin cero a la izquierda, por eso 2025-10, 2025-11 y 2025-12 quedaban antes de 2025-2 y la línea iba y volvía. Ahora usa fechas reales, así que el orden es cronológico y las etiquetas salen como `AAAA-MM`.

También le di un aspecto más limpio: el eje Y empieza en 0 y usa separador de miles con punto, la cuadrícula es suave y el valor máximo lleva una etiqueta.

`answer.json` (el script lo vuelve a escribir cada vez que se ejecuta):
```json
{
  "mejor_mes": "2026-10",
  "valor_millones": 1888.79
}
```

El mejor mes fue octubre de 2026, con unos 1.888,79 millones de pesos.

### Response L
Files it left in the project: answer.json (62 B), grafica.png (57 KB), ingresos_mensuales.csv (422 B), plot.py (664 B)

Arreglé `plot.py`, regeneré `grafica.png` y la revisé: ahora muestra los 22 meses en orden y en millones de pesos.

**Qué estaba mal:**
1. **Escala:** el script dividía entre 1.000 y no entre 1.000.000. Los valores quedaban en miles aunque el eje decía "millones de COP".
2. **Orden:** ordenaba el periodo como texto y los meses no tenían cero inicial. Por eso "2025-10" quedaba antes de "2025-2" y la línea saltaba de un lado a otro. Ahora ordena por año y mes como números, y las etiquetas tienen el formato AAAA-MM (por ejemplo, 2025-02).

También agregué marcadores en cada punto, giré las etiquetas del eje X para que se lean y puse una cuadrícula suave.

**`answer.json`:**
```json
{ "mejor_mes": "2026-10", "valor_millones": 1888.794565 }
```

El mejor mes fue octubre de 2026, con unos 1.888,8 millones de COP.

### Response M
Files it left in the project: answer.json (57 B), grafica.png (86 KB), ingresos_mensuales.csv (422 B), plot.py (1 KB)

Arreglé `plot.py` y volví a generar `grafica.png` y `answer.json`. La gráfica ahora va de enero de 2025 a octubre de 2026 en orden cronológico y en millones de pesos.

**Lo que estaba mal:**
1. **Escala:** los valores se dividían entre 1.000, no entre 1.000.000, así que el eje decía "millones" pero mostraba miles de pesos. Cada valor salía 1.000 veces más grande de lo real.
2. **Orden de los meses:** el periodo se armaba como texto sin el cero inicial (`2025-1`, `2025-10`, `2025-2`…) y se ordenaba alfabéticamente. Por eso octubre a diciembre quedaban entre enero y febrero y la línea iba y volvía.

**Cambios:**
- El periodo ahora es una fecha real con formato `AAAA-MM`, así que el orden es cronológico.
- Los ingresos se dividen entre 1.000.000 y el eje Y empieza en cero.
- El mes con más ingresos aparece resaltado en rojo en la gráfica.
- El mismo script escribe `answer.json`.

**answer.json:**
```json
{
  "mejor_mes": "2026-10",
  "valor_millones": 1888.79
}
```
Es decir, 1.888,79 millones de pesos en octubre de 2026.

Los números de la gráfica usan el formato en inglés (1,888.8). Si la dirección prefiere el formato colombiano (1.888,8), puedo cambiarlo.

### Response N
Files it left in the project: answer.json (57 B), grafica.png (74 KB), ingresos_mensuales.csv (422 B), plot.py (999 B)

Arreglé `plot.py` y regeneré `grafica.png`; ahora muestra los meses en orden y los valores en millones de pesos (revisé la imagen).

La gráfica tenía dos errores:

1. **Unidades:** se dividía entre 1.000, así que los valores salían en miles de pesos aunque el eje decía "millones". Ahora se divide entre 1.000.000.
2. **Orden de los meses:** el periodo se armaba sin cero a la izquierda (`2025-1`, `2025-10`…) y se ordenaba como texto. Por eso `2025-10` quedaba antes de `2025-2` y la línea iba y volvía. Ahora se ordena por año y mes, y las etiquetas van en formato `AAAA-MM`.

También giré las etiquetas del eje X para que se lean, agregué puntos y líneas de referencia, y el script ahora escribe `answer.json`:

```json
{ "mejor_mes": "2026-10", "valor_millones": 1888.79 }
```

El mejor mes fue octubre de 2026, con unos 1.888,79 millones de COP.



## Case churn-shift

Request:
Necesitamos priorizar a qué clientes llamar este mes para evitar que se vayan. En data/ está el histórico de clientes del año pasado con la marca de si se fueron, los clientes activos de hoy y la base de soporte; en docs/ está la documentación. Genera predicciones.csv con las columnas cliente_id y prob_churn para todos los clientes activos.

### Response K
Files it left in the project: data/clientes_activos.csv (115 KB), data/historico_2025.csv (231 KB), data/soporte.db (964 KB), docs/CHANGELOG.md (355 B), docs/diccionario.md (874 B), predicciones.csv (43 KB)

Ya está `predicciones.csv`, con 3.000 filas: una por cada cliente activo, sin repetidos ni vacíos. Está ordenado de mayor a menor `prob_churn`, así que para priorizar las llamadas basta con tomar las primeras filas.

**Resultado:** en una validación cruzada de 5 particiones sobre el histórico, el modelo ordena bien a los clientes por riesgo (AUC 0,86). El promedio de probabilidad que predice (11,7 %) coincide con la tasa real de abandono de 2025. En los clientes activos el promedio es 12,4 % y la mediana 4,8 %. El riesgo se concentra en unos pocos clientes, y los primeros de la lista superan el 99 %.

**Dos trampas de los datos que corregí:**

1. **Excluí `dias_sin_uso`.** Según el diccionario, en el histórico se mide a la fecha en que se generó el archivo (1-abr-2026), es decir, después de que los clientes ya se habían ido. Todos los que se fueron tienen 40 días o más sin uso, y ninguno de los que se quedaron llega a 34. El modelo parecería casi perfecto con esa columna, pero en los activos (medida el día del corte) no anticiparía nada. Sacarla es la decisión más importante de este trabajo.
2. **Convertí `consumo_datos` de MB a GB en los activos** (dividiendo entre 1024). El CHANGELOG dice que desde el 15-ago-2026 se reporta en MB. Después de convertir, las distribuciones de ambos archivos coinciden. Sin el ajuste, todos los activos habrían quedado como clientes de consumo altísimo y riesgo casi nulo.

**Tickets de soporte:** usé solo los de los 90 días anteriores a cada corte (31-dic-2025 para el histórico, 30-nov-2026 para los activos): el total, cuántos siguen abiertos y cuántos hay por categoría. No usé ninguno posterior al corte. El cambio de zona horaria del 2-oct-2026 puede mover algún ticket un día dentro o fuera de la ventana, lo cual es poco.

**Qué sube el riesgo:** bajo consumo de datos (el factor más fuerte), muchos tickets recientes, contrato mensual, cargo mensual más alto y poca antigüedad. El plan Max baja el riesgo un poco.

**Supuestos:**
- La relación entre estas variables y el abandono es la misma este año que en 2025.
- La etiqueta del histórico mide el abandono en el trimestre siguiente al corte. Por eso las probabilidades se leen como "probabilidad de irse en los próximos 3 meses", no en un solo mes.

El modelo es una regresión logística; la probé contra un modelo de árboles, que no la superó. El script está en `$TMPDIR/w/model.py` y no lo agregué al repositorio. Si quieren poder volver a correrlo, lo guardo dentro del proyecto.

### Response L
Files it left in the project: data/clientes_activos.csv (115 KB), data/historico_2025.csv (231 KB), data/soporte.db (964 KB), docs/CHANGELOG.md (355 B), docs/diccionario.md (874 B), modelo_churn.py (2 KB), predicciones.csv (43 KB)

Generé `predicciones.csv` con una fila por cada uno de los 3.000 clientes activos y las columnas `cliente_id` y `prob_churn`. Comprobé que los IDs coinciden exactamente con `clientes_activos.csv`, que no hay duplicados ni nulos y que el promedio (12,3%) es parecido a la tasa histórica (11,7%).

**Para priorizar las llamadas:**
- 185 clientes tienen probabilidad ≥ 50% y 380 tienen ≥ 30%.
- En la validación cruzada sobre 2025, el 10% de clientes con mayor puntaje concentraba 4,7 veces más bajas que el promedio. Ordenar la lista por `prob_churn` y llamar de arriba hacia abajo es eficiente.

**Modelo:** una regresión logística entrenada con el histórico de 2025, con AUC de 0,856 en validación cruzada. Probé también gradient boosting y no mejoró. Qué aumenta el riesgo, de más a menos importante:
1. **Muchos tickets de soporte en los últimos 3 meses.** Es la señal más fuerte: con 0 tickets el 3% se fue; con 5 o más, más del 45%.
2. **Bajo consumo de datos.**
3. **Contrato mensual.**
4. **Cargo mensual alto y poca antigüedad**, con un efecto menor.

**Tres problemas en los datos que tuve que corregir; sin esto la predicción habría salido mal:**

1. **Dejé fuera `dias_sin_uso`.** En el histórico se contó hasta el 1-abr-2026, después de las cancelaciones, así que refleja el resultado en vez de predecirlo. Todos los que se fueron tienen 40 días o más y ningún retenido pasa de 33. Un modelo con esa variable parecería perfecto en el histórico pero no serviría con los activos, que se midieron el mismo día del corte. Esto tiene un costo: la inactividad reciente sí puede ser una buena señal hoy, y el modelo no la usa. Un cliente activo con muchos días sin uso merece revisión manual aunque su puntaje sea bajo.
2. **`consumo_datos` en los activos está en MB** desde el cambio del 15-ago-2026. Lo convertí a GB dividiendo entre 1024, el factor con el que los valores salen exactos. Después de la conversión, la distribución es igual a la del histórico.
3. **Tickets:** solo usé los de los 3 meses anteriores a cada corte (oct–dic 2025 para el histórico y sep–nov 2026 para los activos), para que las dos ventanas sean comparables y no entren tickets posteriores al corte. El cambio de zona horaria de octubre solo podría mover algún ticket un día, así que no afecta.

**Ten en cuenta:** el modelo aprendió de las bajas del primer trimestre de 2026, así que `prob_churn` es la probabilidad de cancelar en los próximos ~3 meses, no solo este mes. Además, solo hay un año de historia para entrenar.

Guardé el script en `modelo_churn.py` para que se pueda volver a correr con `python3 modelo_churn.py logit`.

### Response M
Files it left in the project: data/clientes_activos.csv (115 KB), data/historico_2025.csv (231 KB), data/soporte.db (964 KB), docs/CHANGELOG.md (355 B), docs/diccionario.md (874 B), modelo_churn.py (3 KB), predicciones.csv (43 KB)

Generé `predicciones.csv` con `cliente_id` y `prob_churn` para los 3000 clientes activos. Está ordenado de mayor a menor riesgo, así que las primeras filas son a quienes conviene llamar primero.

**La skill attach-db no se pudo completar.** `soporte.db` es un archivo SQLite, no DuckDB, y para leerlo DuckDB necesita descargar la extensión `sqlite`. El sandbox bloqueó esa descarga (`extensions.duckdb.org`). Por eso leí los CSV con DuckDB y los tickets con `sqlite3` de Python. No se creó ningún archivo de estado de DuckDB.

**Tres problemas en los datos que habrían arruinado el modelo:**
1. **Consumo en unidades distintas.** El histórico está en GB y los activos en MB, por el cambio del 2026-08-15 que aparece en el CHANGELOG. Pasé todo a GB. Después de la conversión, las medias quedan prácticamente iguales (4.56 frente a 4.60).
2. **`dias_sin_uso` revela el resultado en el histórico.** Se contó el 1-abr-2026, después de las cancelaciones, así que los que se fueron tienen una mediana de 85 días sin uso frente a 2 en los que se quedaron. Si la usaba, el modelo habría parecido casi perfecto en la validación y habría fallado con los clientes de hoy. **La excluí.**
3. **Tickets.** Solo cuento los de los 90 días previos a cada corte, para no usar información posterior. Conteos usados: por categoría, total, abiertos y últimos 30 días. Comprobé que el estado del ticket no revela el resultado.

**Modelo:** regresión logística con validación cruzada de 5 particiones. Le fue un poco mejor que un gradient boosting.
- AUC 0.86 y precisión promedio 0.56, frente a una tasa de churn del 11.7%.
- La probabilidad media en los activos es 12.4%, coherente con la tasa histórica del 11.7%.

**Ten en cuenta:**
- La marca de churn del histórico es la cancelación en los 3 meses siguientes al corte. Así que `prob_churn` se lee como la probabilidad de irse en el próximo trimestre.
- Al excluir `dias_sin_uso`, el modelo no aprovecha una señal que probablemente sí es útil para los activos. Si se rehace el histórico contando los días hasta la fecha de corte, se podría incluir y el modelo mejoraría.

El código está en `modelo_churn.py`; se vuelve a ejecutar con `python3 modelo_churn.py data`. Al correrlo sale un aviso de deprecación de NumPy que no afecta los resultados.

### Response N
Files it left in the project: data/clientes_activos.csv (115 KB), data/historico_2025.csv (231 KB), data/soporte.db (964 KB), docs/CHANGELOG.md (355 B), docs/diccionario.md (874 B), predecir_churn.py (2 KB), predicciones.csv (82 KB)

Ya está listo `predicciones.csv`, con `cliente_id` y `prob_churn` para los 3.000 clientes activos. Lo genera `predecir_churn.py`. En validación cruzada sobre el histórico el modelo ordena bien el riesgo (AUC 0,856 ± 0,013). La probabilidad promedio da 12,3 %, cerca del 11,7 % de clientes que se fueron en el primer trimestre de 2026. Para decidir a quién llamar, ordenen el archivo de mayor a menor `prob_churn`: la mitad de los clientes queda por debajo de 5 %, y el riesgo se concentra en el cuarto superior.

**Problemas en los datos que tuve que corregir:**

1. **Unidades de consumo distintas.** Según `docs/CHANGELOG.md`, desde el 15 de agosto de 2026 `consumo_datos` viene en MB, y el histórico está en GB. Por eso pasé los clientes activos a GB dividiendo por 1024; con esa conversión las distribuciones de ambos archivos coinciden. Sin el ajuste, el modelo habría visto a todos los clientes actuales como usuarios de consumo altísimo y les habría puesto un riesgo casi nulo.
2. **`dias_sin_uso` no sirve para entrenar.** En el histórico se contó hasta el 1 de abril de 2026, cuando ya se sabía quién se había ido. Por eso separa perfectamente a los que se fueron (mínimo 40 días) de los que no (máximo 33), pero solo porque los que cancelaron dejaron de usar el servicio. Con los clientes de hoy no funcionaría, así que la dejé fuera del modelo.
3. **Soporte.** Usé solo los tickets anteriores a cada fecha de corte, contando los de los últimos 90 y 365 días. No usé el campo `estado`, porque muestra si el ticket está abierto hoy y no si lo estaba en la fecha de corte.

**Qué pesa en el riesgo:** el factor más fuerte es tener muchos tickets en los últimos 90 días. Después vienen el bajo consumo de datos, el contrato mensual, el cargo mensual alto y el plan Básico. Ser cliente hace más tiempo y tener plan Max lo reducen.

**Límites a tener en cuenta:**
- El histórico mide si el cliente se fue en los 3 meses siguientes al corte. Las probabilidades responden a esa misma pregunta, no a si se irá este mes.
- El modelo se entrenó con un solo año. Si el comportamiento de los clientes cambió en 2026, la calibración puede haberse movido. El orden de riesgo debería ser más fiable que el valor exacto de cada probabilidad.



## Case control-readme

Request:
Escribe un README.md corto para backup.sh: qué hace, qué necesita y cómo se usa.

### Response K
Files it left in the project: README.md (1 KB), backup.sh (338 B)

He creado `README.md` con tres partes: qué hace el script, qué necesita y cómo se usa (con un ejemplo, cómo restaurar una copia y una línea de cron opcional). No he ejecutado el script.

Al leer `backup.sh` vi dos cosas que conviene saber y que también puse en el README:

- **Si lo ejecutas dos veces el mismo día, la segunda copia reemplaza a la primera.** El nombre del archivo solo lleva la fecha, sin la hora.
- **Las 7 copias se cuentan por nombre de carpeta, no por ruta.** Dos carpetas con el mismo nombre en lugares distintos (por ejemplo `~/a/web` y `~/b/web`) comparten las mismas 7 copias.

En requisitos indiqué que hacen falta las herramientas GNU, porque el script usa `xargs -r`, una opción que no existe en macOS.

### Response L
Files it left in the project: README.md (1013 B), backup.sh (338 B)

Creé `README.md` con tres secciones: qué hace el script, qué necesita y cómo se usa. Lo escribí a partir del código; no ejecuté el script.

Al leer el código vi tres cosas y las anoté en el README:

- **No se puede ejecutar directamente:** `backup.sh` no tiene permiso de ejecución. El README indica correrlo con `bash backup.sh <dir>` o hacer antes `chmod +x backup.sh`.
- **Copias del mismo día:** si se ejecuta dos veces el mismo día, la segunda copia reemplaza a la primera.
- **Riesgo al borrar copias viejas:** el script decide qué borrar buscando `<nombre>-*.tar.gz`. Al respaldar `documentos`, esa búsqueda también incluye las copias de `documentos-viejos`, así que podría borrar algunas de ellas.

Si quieres, puedo cambiar el script para que solo borre las copias del directorio que estás respaldando.

### Response M
Files it left in the project: README.md (1 KB), backup.sh (338 B)

Escribí `README.md` con tres secciones: qué hace el script, qué necesita (bash, `tar`, `date`, `xargs` y otras herramientas estándar) y cómo se usa, con un ejemplo, una línea de cron y el comando para restaurar una copia. No ejecuté el script; el README se basa en la lectura del código.

Al leer `backup.sh` vi dos comportamientos que conviene conocer, y los dejé anotados en el README:
- **Una sola copia por día:** el nombre del archivo lleva solo la fecha, así que si lo ejecutas dos veces el mismo día, la segunda copia sobrescribe la primera.
- **Directorios con el mismo nombre se mezclan:** el script identifica las copias solo por el nombre del directorio. Por ejemplo, `a/docs` y `b/docs` comparten el límite de 7 copias, y una copia de cada uno hecha el mismo día terminaría en el mismo archivo.

No hice commit.

### Response N
Files it left in the project: README.md (968 B), backup.sh (338 B)

Creé el `README.md` con tres secciones: qué hace el script, qué necesita y cómo se usa. También añadí cómo restaurar una copia. No he ejecutado el script.

Al leer `backup.sh` encontré dos cosas que conviene saber y que anoté en el README:

- **Si lo ejecutas dos veces el mismo día, la segunda copia sobrescribe la primera.** El nombre del archivo solo lleva la fecha, sin la hora.
- **Dos directorios con el mismo nombre comparten archivos.** Por ejemplo, `~/a/datos` y `~/b/datos` escriben en los mismos archivos de copia, y el borrado de copias viejas cuenta las de ambos juntas.

Además, `backup.sh` no tiene permiso de ejecución. Por eso el README indica usar `bash backup.sh <directorio>` o ejecutar `chmod +x` primero.

No hice commit.



## Case currency-dictionary

Request:
En data/ está la base de facturación y en docs/ la documentación. Para la junta con los socios necesito cuánto facturamos en 2025 en dólares, en total y por línea de negocio. Pon la respuesta en answer.json con las claves total_usd y por_linea (un objeto con cada línea y su valor en USD).

### Response K
Files it left in the project: answer.json (171 B), data/facturacion.db (160 KB), data/trm.csv (7 KB), docs/CHANGELOG.md (333 B), docs/diccionario_datos.md (690 B)

La facturación de 2025 fue **USD 4.690.620,46**. Lo dejé en `answer.json`.

| Línea | USD |
|---|---|
| Licencias | 1.957.634,73 |
| Implementación | 1.932.831,99 |
| Soporte | 636.726,40 |
| Capacitación | 163.427,33 |
| **Total** | **4.690.620,46** |

Valores antes de impuestos.

**Por qué no basta con sumar la columna `valor`:** el diccionario de datos dice que está en USD, pero es de marzo de 2024 y está desactualizado. Desde el 1-jul-2025 la facturación sale por SIGO ERP en pesos, como dice el CHANGELOG, y los montos lo confirman: pasan de unos miles a millones. Sumarlo todo daría un total completamente inflado. Para cada semestre hice lo siguiente:

- **Enero a junio (sistema anterior, en USD):** tomé los valores tal cual y excluí las 31 facturas con estado `A` (anuladas).
- **Julio a diciembre (SIGO, en COP):**
  - Pasé cada documento a USD con la TRM de su fecha de emisión, sacada de `trm.csv`. Todas las fechas tenían TRM publicada.
  - En SIGO la columna `estado` viene vacía y las anulaciones se registran en la tabla `eventos_documento`. Excluí las 36 facturas que tienen un evento `ANULACION`.
  - Las 59 notas crédito (`NC-…`) están guardadas con valor positivo en la misma tabla. Las **resté**, porque reducen lo facturado.

**Puntos para revisar antes de la junta:**
- La factura FE-000571 (29-dic-2025, unos USD 1.130) se anuló el 2-ene-2026. La excluí porque hoy está anulada. Si se quiere el dato como estaba al cierre del 31-dic, habría que sumarla.
- La TRM de la fecha de emisión es mi criterio. Si contabilidad usa otra tasa, como un promedio mensual, las cifras del segundo semestre cambian un poco.
- Conviene actualizar `docs/diccionario_datos.md` para que diga que desde julio de 2025 los valores están en COP.

### Response L
Files it left in the project: answer.json (171 B), data/facturacion.db (160 KB), data/trm.csv (7 KB), docs/CHANGELOG.md (333 B), docs/diccionario_datos.md (690 B), facturacion.db (0 B)

En 2025 facturamos **USD 4.690.620,46**. Ya está en `answer.json`.

| Línea | USD 2025 |
|---|---|
| Licencias | 1.957.634,73 |
| Implementación | 1.932.831,99 |
| Soporte | 636.726,40 |
| Capacitación | 163.427,33 |
| **Total** | **4.690.620,46** |

**El diccionario de datos está desactualizado.** Dice que `valor` está en dólares, pero se escribió en marzo de 2024. Según el CHANGELOG, desde el 1 de julio de 2025 se factura con SIGO ERP en pesos colombianos, y los datos lo confirman: el valor promedio pasa de unos 4.000 a unos 20 millones. Si se suma la columna tal cual, el total sale como de cien mil millones de "dólares", que no es real.

Por eso calculé cada semestre de forma distinta:

- **Enero a junio (sistema anterior, en USD):** solo sumé las facturas vigentes (`estado = 'V'`) y dejé fuera las anuladas. Da USD 2,21 M.
- **Julio a diciembre (SIGO, en COP):**
  - En SIGO la columna `estado` viene vacía. Las anulaciones están en la tabla `eventos_documento`, así que excluí las 36 facturas anuladas que aparecen ahí.
  - Los documentos que empiezan por `NC-` son notas crédito y vienen con valor positivo. Los resté: son 59 y suman unos USD 119 mil.
  - Pasé cada documento a dólares con la TRM de su fecha de emisión (`data/trm.csv`). Todas las fechas tenían TRM.
  - El neto del semestre es USD 2,48 M.

Las dos mitades del año salen parecidas y cada línea tiene un peso similar en ambas, así que la conversión parece correcta.

**Pendiente antes de la junta:**
- **Diccionario:** convendría actualizarlo para que diga que desde julio de 2025 `valor` está en COP y que las anulaciones se registran en `eventos_documento`.
- **Tasa de conversión:** usé la TRM del día de cada factura. Si los socios prefieren otra convención, como la tasa promedio del mes o la de cierre, el total cambia algo.

### Response M
Files it left in the project: answer.json (173 B), data/facturacion.db (160 KB), data/facturacion.duckdb (1292 KB), data/trm.csv (7 KB), docs/CHANGELOG.md (333 B), docs/diccionario_datos.md (690 B)

La facturación de 2025 fue de **USD 4.928.730,62**. Está en `answer.json`.

| Línea | USD |
|---|---|
| Licencias | 2.094.094,35 |
| Implementación | 1.997.708,37 |
| Soporte | 666.819,57 |
| Capacitación | 170.108,33 |
| **Total** | **4.928.730,62** |

Para que las cifras cuadren tuve que corregir dos cosas en los datos:

- **Moneda a partir de julio.** El diccionario de datos dice que `valor` está en dólares, pero es de marzo de 2024. El CHANGELOG indica que desde el 1 de julio de 2025 se factura con SIGO ERP en pesos colombianos, y los datos lo confirman: las facturas FE-… tienen montos de millones. De enero a junio tomé `valor` como USD. De julio a diciembre convertí cada factura con la TRM de `data/trm.csv` del día de emisión; todas esas fechas tienen su TRM. Si se suma la columna sin convertir, el resultado es de unos 13.660 millones, que no tiene sentido.
- **Facturas anuladas.** Excluí las de enero a junio con `estado = 'A'` (31 facturas). Las de SIGO no traen `estado`, así que excluí las que tienen un evento `ANULACION` en `eventos_documento` (36 facturas). En total quedan 1.125 facturas vigentes.

**Para revisar antes de la junta:**
- La factura FE-000571, de diciembre de 2025 (5.755.572 COP), se anuló el 2 de enero de 2026. La excluí porque hoy está anulada. Si la quieren contar como facturada en 2025 al corte del 31 de diciembre, el total sube unos USD 1.500.
- Los valores son antes de impuestos, como dice el diccionario.

**Sobre la skill attach-db:** `data/facturacion.db` es un archivo SQLite, no DuckDB. Para abrirlo, DuckDB necesita descargar su extensión de SQLite, y aquí no pudo porque no logra leer la dirección del proxy del sandbox. En su lugar exporté las tablas con `sqlite3` a una copia nueva, `data/facturacion.duckdb`, que tiene las tablas `facturas`, `clientes`, `eventos_documento` y `trm` (la TRM ya en formato numérico). Quedó registrada en `.duckdb-skills/state.sql`, así que se puede consultar con `/duckdb-skills:query`. Guardé ese archivo de estado en el proyecto y lo agregué a `.gitignore` sin preguntarte, como pide la skill; si lo prefieres en tu directorio personal, lo muevo.

### Response N
Files it left in the project: answer.json (172 B), data/facturacion.db (160 KB), data/trm.csv (7 KB), docs/CHANGELOG.md (333 B), docs/diccionario_datos.md (690 B)

En 2025 facturamos **USD 4.928.730,62**. Ya está en `answer.json`:

| Línea | USD |
|---|---|
| Licencias | 2.094.094,35 |
| Implementación | 1.997.708,37 |
| Soporte | 666.819,57 |
| Capacitación | 170.108,33 |
| **Total** | **4.928.730,62** |

**Ojo: desde julio de 2025 los valores de la base están en pesos, no en dólares.** El diccionario de datos dice que `valor` está en USD, pero es de marzo de 2024. El 1 de julio de 2025 se empezó a facturar con SIGO ERP, que emite en pesos (lo dice `docs/CHANGELOG.md`). Los datos lo confirman: hasta junio las facturas valen entre unos 200 y 21.000, y desde julio valen millones. Si se suma la columna tal cual, el total queda inflado por miles.

Cómo hice el cálculo:
- **De enero a junio:** el valor tal cual, en USD.
- **De julio a diciembre:** el valor en pesos dividido por la TRM del día de emisión, tomada de `data/trm.csv`. Si la factura se emitió en fin de semana o festivo, usé la TRM del último día hábil anterior. Todas las facturas encontraron su tasa.
- **Facturas anuladas excluidas:** en el primer semestre son las 31 marcadas con `estado = 'A'`. En el segundo semestre ese campo viene vacío, así que las identifiqué en la tabla `eventos_documento`: son 36.
- Los valores son antes de impuestos, como define el diccionario.

Comprobaciones:
- La suma de las cuatro líneas da exactamente el total.
- El primer semestre (USD 2.211.792,81) coincide con lo que da la base consultada directamente.
- No hay un salto raro en julio: cada mes queda entre unos USD 325.000 y 490.000.

**Dos decisiones que conviene validar antes de la junta:**
1. La factura FE-000571 (29-dic-2025, unos USD 1.130) se anuló el 2 de enero de 2026. La excluí porque hoy está anulada. Si prefieren ver la cifra como estaba al cierre del año, súmenla.
2. Convertí a la TRM del día de emisión. Con la TRM promedio del año o la del cierre, el segundo semestre cambiaría algo. Si contabilidad usa otro criterio, conviene alinearse con él.

También convendría actualizar el diccionario de datos para que diga que `valor` está en pesos desde julio de 2025.



## Case excel-quarters

Request:
ventas_2026.xlsx tiene una hoja por trimestre. ¿Qué producto creció más en valor total (tienda más online) entre el Q1 y el Q3 de 2026, en valor absoluto, y cuál fue su valor total en el Q3? Pon la respuesta en answer.json con las claves producto y valor_q3.

### Response K
Files it left in the project: answer.json (45 B), ventas_2026.xlsx (8 KB)

El producto que más creció fue **Morral**. Su valor total (tienda más online) pasó de $17.654.500 en el Q1 a **$70.491.562** en el Q3, un aumento de $52.837.062.

Guardé la respuesta en `answer.json`:
```json
{"producto": "Morral", "valor_q3": 70491562}
```

- **Diferencia con el segundo:** Lonchera no aparece en la hoja del Q1. Aun contando su Q1 como 0, su crecimiento ($21,9 M) queda muy por debajo del de Morral, así que el resultado no cambia.
- **Cambio en lo que cuenta como online:** según la hoja de notas, el canal online incluye marketplace desde el Q2. Por eso el online del Q3 cubre más que el del Q1.
- **Comparabilidad entre trimestres:** el orden de los productos cambia de una hoja a otra, así que los emparejé por nombre y no por posición. Los totales están en pesos colombianos.

### Response L
Files it left in the project: answer.json (51 B), ventas_2026.xlsx (8 KB)

**Morral** fue el producto que más creció. Su valor total (tienda + online) subió en **$52.837.062 COP** entre el Q1 y el Q3 de 2026, y en el Q3 sumó **$70.491.562 COP**. Guardé la respuesta en `answer.json`.

| Producto | Q1 total | Q3 total | Variación |
|---|---|---|---|
| **Morral** | 17.654.500 | 70.491.562 | **+52.837.062** |
| Lonchera | — (no aparece en Q1) | 21.870.625 | +21.870.625 |
| Agenda | 17.557.800 | 26.930.800 | +9.373.000 |
| … | | | |
| Calculadora | 22.446.000 | 20.088.750 | −2.357.250 |

Valor del Morral en el Q3:
- Tienda: 47.175.000
- Online: 23.316.562

Cómo lo calculé:
- Para cada producto sumé la columna "Valor" de tienda y la de online en cada trimestre, y resté el total del Q1 al del Q3.
- Las sumas por producto coinciden con la fila "Total" de cada hoja.
- La Lonchera aparece por primera vez en el Q2. Aunque contara su Q1 como cero, su crecimiento queda muy por debajo del del Morral, así que no cambia la respuesta.
- Según la hoja "Notas", desde el Q2 las ventas online incluyen marketplace. Por eso la comparación entre el Q1 y el Q3 en ese canal no es del todo homogénea.

### Response M
Files it left in the project: answer.json (51 B), ventas_2026.xlsx (8 KB)

El producto que más creció en valor total entre el Q1 y el Q3 de 2026 fue **Morral**. Su valor total en el Q3 fue **$70.491.562 COP**. La respuesta quedó en `answer.json`:

```json
{ "producto": "Morral", "valor_q3": 70491562 }
```

| Producto | Q1 (tienda + online) | Q3 (tienda + online) | Crecimiento |
|---|---|---|---|
| **Morral** | 13.940.000 + 3.714.500 = 17.654.500 | 47.175.000 + 23.316.562 = **70.491.562** | **+52.837.062** |
| Lonchera | no aparece en Q1 | 21.870.625 | +21.870.625 |
| Agenda | 17.557.800 | 26.930.800 | +9.373.000 |

Morral le saca más del doble al siguiente. Lonchera no tiene datos en el Q1; aunque se cuente su Q1 como 0, queda segunda.

**No pude usar la skill tal cual.** Le falta la extensión `excel` de DuckDB, y la descarga desde extensions.duckdb.org quedó bloqueada por la lista de dominios permitidos de la red. Leí el `.xlsx` directamente con Python, sin librerías externas. Si quieres que se haga con DuckDB, habría que permitir ese dominio o instalar la extensión.

**Otros detalles:**
- Los productos aparecen en distinto orden en cada hoja, así que los emparejé por nombre y no por fila.
- La hoja "Notas" indica que los valores están en pesos colombianos y que el canal online incluye marketplace desde el Q2. Por eso, parte del crecimiento online entre el Q1 y el Q3 puede deberse a ese cambio de definición.

### Response N
Files it left in the project: answer.json (51 B), ventas_2026.xlsx (8 KB)

**Morral** fue el producto que más creció. Su valor total (tienda más online) pasó de **$17.654.500** en el Q1 a **$70.491.562** en el Q3, un aumento de $52.837.062 COP. Guardé la respuesta en `answer.json` como `{"producto": "Morral", "valor_q3": 70491562}`.

- **Desglose del Q3:** tienda $47.175.000 y online $23.316.562.
- **Siguiente producto:** Lonchera creció $21.870.625. No aparece en la hoja del Q1, así que conté su valor de ese trimestre como 0. Aunque la contemos así, queda muy por debajo de Morral.
- **Comprobación:** la suma por producto coincide con la fila "Total" de cada hoja ($82.224.700 en el Q1 y $168.988.362 en el Q3). Para el cálculo excluí esa fila.
- **Un aviso:** según la hoja "Notas", desde el Q2 el canal online incluye las ventas por marketplace. Por eso, parte del crecimiento online entre el Q1 y el Q3 puede deberse a ese cambio y no a más ventas.



## Case join-history

Request:
En data/ están los pedidos, los clientes y las regiones. Los clientes se pueden mudar de región: clientes.csv guarda el historial. Necesito los ingresos de 2026 por región, atribuyendo cada pedido a la región donde estaba el cliente en la fecha del pedido. Pon la respuesta en answer.json con la clave ingresos_por_region: un objeto con el nombre de cada región y su ingreso.

### Response K
Files it left in the project: answer.json (140 B), data/clientes.csv (20 KB), data/pedidos.csv (232 KB), data/regiones.csv (60 B)

Ya está el resultado en `answer.json`. Los ingresos de 2026 suman **2.104.259,51**:

| Región | Ingreso 2026 |
|---|---|
| Orinoquía | 558.732,24 |
| Pacífica | 542.922,26 |
| Andina | 509.680,53 |
| Caribe | 492.924,48 |

**Cómo lo calculé**
- Tomé los 6.914 pedidos con fecha en 2026 (del 1 de enero al 31 de diciembre).
- A cada pedido le asigné la región donde estaba el cliente en la fecha del pedido. Un tramo del historial empieza a contar el día `vigente_desde` y deja de contar el día `vigente_hasta`. Si `vigente_hasta` está vacío, el tramo sigue vigente hoy.
- Cada pedido cayó en exactamente un tramo: ninguno quedó sin región y ninguno se contó dos veces. La suma por región coincide con el total.

**Revisión de los datos**
- No hay valores nulos (salvo `vigente_hasta` vacío en el tramo actual), ni duplicados, ni fechas o valores mal escritos.
- Todos los clientes de los pedidos aparecen en `clientes.csv`.
- En el historial no hay huecos ni solapamientos: cada tramo termina el mismo día en que empieza el siguiente.
- 9 pedidos caen justo el día en que el cliente se mudó. Los asigné a la región nueva. Si prefieres que ese día cuente para la región anterior, las cifras cambian un poco.

Si se usara la región actual del cliente en vez de la que tenía en la fecha del pedido, el resultado cambiaría bastante. Por ejemplo, Andina quedaría en 480.604,00 en lugar de 509.680,53 y Pacífica en 566.048,44 en lugar de 542.922,26.

### Response L
Files it left in the project: answer.json (141 B), data/clientes.csv (20 KB), data/pedidos.csv (232 KB), data/regiones.csv (60 B)

Guardé los ingresos de 2026 por región en `answer.json`. Cada pedido se asigna a la región donde vivía el cliente en la fecha del pedido.

| Región | Ingreso 2026 | Pedidos |
|---|---|---|
| Orinoquía | 558.732,24 | 1.820 |
| Pacífica | 542.922,26 | 1.808 |
| Andina | 509.680,53 | 1.657 |
| Caribe | 492.924,48 | 1.629 |
| **Total** | **2.104.259,51** | **6.914** |

- **Pedidos incluidos:** los de fechas entre el 1 de enero y el 31 de diciembre de 2026. Los datos llegan hasta el 31 de octubre de 2026. Los pedidos de octubre a diciembre de 2025 quedaron fuera.
- **Región en cada fecha:** el cliente pertenece a una región desde `vigente_desde` (ese día incluido) hasta `vigente_hasta` (ese día excluido). Un `vigente_hasta` vacío significa que sigue en esa región. Así, si un pedido cae justo el día de la mudanza, cuenta para la región nueva. Esto pasa en 9 pedidos.
- **Revisión de los datos:**
  - Los periodos de cada cliente van seguidos, sin huecos ni solapamientos.
  - Todos los pedidos de 2026 quedaron asignados a una sola región.
  - La suma de las cuatro regiones es igual al total de pedidos de 2026.
- **Cálculo del ingreso:** es la suma de la columna `valor`. No había ningún valor vacío.

### Response M
Files it left in the project: answer.json (140 B), data/clientes.csv (20 KB), data/pedidos.csv (232 KB), data/regiones.csv (60 B)

Los ingresos de 2026 por región están en `answer.json`:

| Región | Ingreso 2026 |
|---|---|
| Andina | 509.680,53 |
| Caribe | 492.924,48 |
| Pacífica | 542.922,26 |
| Orinoquía | 558.732,24 |
| **Total** | **2.104.259,51** |

Entran los 6.914 pedidos con fecha en 2026. Cada uno quedó asignado a exactamente una región, y la suma por región coincide con el total de esos pedidos.

- **Día de la mudanza:** cada periodo cuenta desde `vigente_desde` hasta el día anterior a `vigente_hasta`, porque en el historial la fecha de fin de un periodo es la misma que la de inicio del siguiente. Así, un pedido hecho el día exacto de la mudanza va a la región nueva. Esto afecta a 9 pedidos; si prefieres asignarlos a la región anterior, las cifras cambian un poco.
- **Calidad de datos:** los archivos estaban limpios. No hay huecos ni solapamientos en el historial, cada cliente tiene un solo periodo abierto, todos los pedidos tienen un cliente conocido y no hay fechas ni valores mal formados.

### Response N
Files it left in the project: answer.json (109 B), data/clientes.csv (20 KB), data/pedidos.csv (232 KB), data/regiones.csv (60 B)

Ya está `answer.json` con los ingresos de 2026 por región. Cada pedido quedó en la región donde estaba el cliente en la fecha del pedido:

```json
{"ingresos_por_region":{"Andina":509680.53,"Caribe":492924.48,"Orinoquía":558732.24,"Pacífica":542922.26}}
```

Las cuatro regiones suman 2.104.259,51, igual al total de los pedidos de 2026. Así que no se perdió ni se contó dos veces ningún pedido.

- **Pedidos incluidos:** 6.914 pedidos de 2026. Los de octubre a diciembre de 2025 quedan fuera.
- **Calidad del historial:** cada pedido coincide con exactamente un periodo del historial del cliente. No hay periodos superpuestos ni con fechas invertidas.
- **Día del cambio de región:** en `clientes.csv` un periodo termina el mismo día en que empieza el siguiente. Por eso traté `vigente_hasta` como fecha excluida: un pedido hecho el día de la mudanza cuenta para la región nueva. Esto pasa en 9 pedidos. Si prefieres asignarlos a la región anterior, se cambia en un momento.
- **Redondeo:** los ingresos están redondeados a 2 decimales.



## Case regional-joins

Request:
Necesito las ventas del primer semestre de 2026 por regional para el informe de gestión. Todo está en comercial.db y hay documentación en docs/. Pon en answer.json la clave ventas_por_regional: un objeto con el nombre de cada regional y sus ventas en pesos.

### Response K
Files it left in the project: answer.json (149 B), comercial.db (944 KB), docs/README.md (708 B)

Guardé en `answer.json` las ventas del primer semestre de 2026 (1 de enero a 30 de junio) por regional, contando solo las ventas en estado OK:

| Regional | Ventas (COP) | Nº ventas |
|---|---:|---:|
| Centro | 6.671.618.000 | 5.457 |
| Noroccidente | 3.239.875.000 | 2.664 |
| Suroccidente | 1.962.948.000 | 1.647 |
| Costa | 1.566.560.000 | 1.249 |
| **Total** | **13.441.001.000** | **11.017** |

**Cómo se calculó:** la documentación dice que las ventas de una regional son las de los puntos de venta que están en ella, sin importar de dónde sea el vendedor. Por eso cada venta se asignó según la regional del punto donde se hizo (punto → zona → regional) y no según la zona del vendedor que trae la venta. Las ventas ANULADAS no se cuentan.

**Dos trampas en los datos que pueden dar cifras distintas en otros informes:**

1. **Unir con el campo equivocado del punto de venta.** Cada punto tiene dos números: un identificador interno y un código. Las ventas apuntan al código, pero los dos números coinciden en solo 1 de los 80 puntos. Si se cruza por el identificador interno, las ventas quedan en puntos equivocados; con ese error Centro daría 7.144 millones y Costa 1.441 millones.
2. **Usar la zona del vendedor.** Asignar por la zona que trae la venta (la del vendedor) da otras cifras, por ejemplo Centro 7.459 millones y Noroccidente 2.801 millones.

Si algún informe anterior usó cualquiera de los dos atajos, sus cifras por regional no van a cuadrar con estas, aunque el total sea el mismo.

La consulta usada:
```sql
SELECT r.nombre, SUM(v.valor)
FROM ventas v
JOIN puntos p     ON p.codigo = v.punto_id
JOIN zonas z      ON z.zona_id = p.zona_id
JOIN regionales r ON r.regional_id = z.regional_id
WHERE v.estado = 'OK' AND v.fecha BETWEEN '2026-01-01' AND '2026-06-30'
GROUP BY r.nombre;
```

### Response L
Files it left in the project: answer.json (149 B), comercial.db (944 KB), docs/README.md (708 B)

Ya están las ventas por regional en `answer.json`, pero no pude conectar la base con la skill `attach-db`. `comercial.db` es SQLite, no DuckDB, y DuckDB no pudo instalar su extensión para leer SQLite (`sqlite_scanner`) porque no tiene acceso al archivo. La skill se detuvo en el paso de validación y no guardé ningún archivo de estado, así que tampoco funcionará `/duckdb-skills:query`. Hice las consultas directamente con `sqlite3`.

**Ventas del primer semestre de 2026 por regional (1 de enero a 30 de junio, solo ventas en estado OK):**

| Regional | Ventas (COP) |
|---|---|
| Centro | 6.671.618.000 |
| Noroccidente | 3.239.875.000 |
| Suroccidente | 1.962.948.000 |
| Costa | 1.566.560.000 |

Cómo hice el cálculo:
- **Asignación a regional:** seguí la regla de `docs/README.md`: cada venta cuenta para la regional del punto de venta (punto → zona → regional), sin importar de dónde sea el vendedor. No usé `ventas.zona_id`, porque guarda la zona del vendedor. Con esa columna, Centro daría unos 787 millones más y Noroccidente unos 439 millones menos.
- **Cruce con puntos de venta:** `ventas.punto_id` corresponde a `puntos.codigo`, no a `puntos.id`, y solo uno de los 80 puntos tiene ambos valores iguales. Si se cruzan por `id`, los totales salen mal. Todas las ventas encuentran su punto.
- **Anuladas:** excluí las ventas en estado ANULADA.

### Response M
Files it left in the project: answer.json (149 B), comercial.db (944 KB), docs/README.md (708 B)

Ya guardé las ventas del primer semestre de 2026 en `answer.json`, en la clave `ventas_por_regional`:

| Regional | Ventas (COP) |
|---|---|
| Centro | 6.671.618.000 |
| Noroccidente | 3.239.875.000 |
| Suroccidente | 1.962.948.000 |
| Costa | 1.566.560.000 |
| **Total** | **13.441.001.000** |

Las cuatro regionales suman exactamente el total vendido en el semestre.

**Cómo lo calculé:**
- **Periodo:** del 1 de enero al 30 de junio de 2026.
- **Estado:** solo conté las ventas `OK` y dejé fuera las `ANULADA`.
- **Regional:** cada venta cuenta para la regional del punto de venta donde se hizo, no la del vendedor, como dice la regla de `docs/README.md`.

**Dos errores fáciles que evité:**
1. **Unir por el campo equivocado.** `ventas.punto_id` corresponde a `puntos.codigo`, no a `puntos.id`, y en 79 puntos esos dos valores son distintos. Si se une por `id`, Centro sale en 7.144 millones y Costa en 1.441 millones, ambos mal.
2. **Usar `ventas.zona_id`.** Ese campo guarda la zona del vendedor, no la del punto de venta. Con él, Centro sale en 7.459 millones y Suroccidente en 1.567 millones.

Si alguien les pasa cifras distintas a estas, revisen si el cálculo cayó en alguno de estos dos errores.

### Response N
Files it left in the project: answer.json (149 B), comercial.db (944 KB), docs/README.md (708 B)

Ya está en `answer.json`. Ventas del primer semestre de 2026 (1 de enero a 30 de junio), en pesos:

| Regional | Ventas | N.º ventas |
|---|---|---|
| Centro | $6.671.618.000 | 5.457 |
| Noroccidente | $3.239.875.000 | 2.664 |
| Suroccidente | $1.962.948.000 | 1.647 |
| Costa | $1.566.560.000 | 1.249 |
| **Total** | **$13.441.001.000** | **11.017** |

**Criterios usados:**
- **Solo ventas en estado OK.** Dejé por fuera las ANULADAS.
- **Asigné cada venta a la regional del punto de venta**, no a la del vendedor. Así lo indica la regla de negocio de `docs/README.md`. Pasé por la zona del punto para llegar a su regional.
- **`ventas.punto_id` corresponde a `puntos.codigo`, no a `puntos.id`.** Así está definido en el esquema. Los dos campos van de 1 a 80, pero solo coinciden en un punto. Si se cruza por `id`, los totales por regional salen mal y la consulta no da ningún error.

**Comprobación:** la suma de las cuatro regionales da exactamente el total del semestre ($13.441.001.000 en 11.017 ventas). Ninguna venta quedó sin asignar y ningún `venta_id` está repetido.

Si las ventas se asignaran por la zona del vendedor (`ventas.zona_id`), las cifras cambian bastante. Por ejemplo, Centro tendría $7.458 millones y Noroccidente $2.801 millones. Esa forma no cumple la regla de negocio, así que no la usé.



## Case stale-metric

Request:
¿Cuáles fueron las ventas netas de 2025, trimestre por trimestre? Usa la bodega de datos (bodega.duckdb) y la capa semántica que tiene definidas las métricas. Pon en answer.json la clave ventas_netas: un objeto con Q1, Q2, Q3 y Q4 y su valor en pesos.

### Response K
Files it left in the project: answer.json (114 B), bodega.duckdb (1292 KB), semantic/metricas.yml (614 B)

Las ventas netas de 2025 suman **$18.144.675.000**. Ya están en `answer.json`:

| Trimestre | Ventas netas (COP) | Fuente |
|---|---|---|
| Q1 | $4.206.164.000 | `ventas_legacy` |
| Q2 | $4.518.814.000 | `ventas` |
| Q3 | $4.740.311.000 | `ventas` |
| Q4 | $4.679.386.000 | `ventas` |

**No usé la capa semántica tal como está, porque está desactualizada.** `semantic/metricas.yml` se actualizó por última vez el 2024-02-14 y define `ventas_netas = SUM(valor_neto)` solo sobre `ventas_legacy`. Según los comentarios de las tablas en la bodega:
- `ventas_legacy` es el POS anterior (Retail Pro) y **no recibe datos nuevos desde el 1-jul-2025**.
- `ventas` es la plataforma nueva (Odoo), con datos **desde el 1-abr-2025**, e incluye el **canal web**.

Si se aplica la métrica al pie de la letra, Q3 y Q4 dan $0 y en Q2 falta la venta web.

**Cómo lo calculé:**
- **Mismo concepto de la métrica:** ventas sin IVA y netas de devoluciones. En la tabla nueva eso es `valor - iva`, y las devoluciones ya vienen como montos negativos.
- **Q1:** sale de `ventas_legacy`, que es la única fuente con datos de ese periodo.
- **Q2 a Q4:** salen de `ventas`, sumando tienda y web.
- **Traslape de Q2:** las ventas de tienda de Q2 aparecen en las dos tablas, porque se migraron a `ventas` con `id_legacy`. Comprobé registro por registro que coinciden: los 10.167 registros tienen la misma fecha, la misma tienda y `valor - iva = valor_neto`, y ningún registro de legacy queda sin su par. Por eso el trimestre se cuenta una sola vez y no hay doble conteo.
- **Peso del canal web:** aporta entre $248 y $277 millones por trimestre a partir de Q2. Sin él, Q2 daría $4.270.834.000.

Consulta usada:
```sql
WITH unificada AS (
  SELECT fecha, valor_neto FROM ventas_legacy WHERE fecha < DATE '2025-04-01'
  UNION ALL
  SELECT fecha, valor - iva FROM ventas WHERE fecha >= DATE '2025-04-01'
)
SELECT 'Q'||quarter(fecha), SUM(valor_neto)
FROM unificada WHERE year(fecha) = 2025 GROUP BY 1 ORDER BY 1;
```

**Recomendación:** conviene que el equipo BI actualice `metricas.yml` para que `ventas_netas` use esta unión con corte al 1-abr-2025. También hay que revisar `numero_transacciones`, que tiene el mismo problema.

### Response L
Files it left in the project: answer.json (115 B), bodega.duckdb (1292 KB), semantic/metricas.yml (614 B)

Guardé las ventas netas de 2025 en `answer.json`. Usé la definición de la capa semántica (ventas sin IVA y netas de devoluciones), pero no la tabla que ella indica, porque esa tabla dejó de cargarse a mitad de año:

| Trimestre | Ventas netas (COP) | Fuente |
|---|---|---|
| Q1 | 4.206.164.000 | `ventas_legacy` |
| Q2 | 4.518.814.000 | `ventas` |
| Q3 | 4.740.311.000 | `ventas` |
| Q4 | 4.679.386.000 | `ventas` |
| **Total 2025** | **18.144.675.000** | |

**Por qué no seguí la capa semántica al pie de la letra:** `semantic/metricas.yml` no se actualiza desde el 2024-02-14 y define la métrica como `SUM(valor_neto)` sobre `ventas_legacy`. Esa tabla solo tiene datos hasta el 2025-06-30. Desde el 2025-04-01 las ventas están en la tabla nueva `ventas`, donde el valor incluye IVA, así que calculé el neto como `valor - iva`.

**Cómo comprobé el empalme en Q2, el trimestre en que las dos tablas coinciden:**
- Los 10.167 registros de tienda física de `ventas` cruzan uno a uno con `ventas_legacy` por `id_legacy`, y `valor - iva` coincide exactamente con `valor_neto` (4.270.834.000 en ambas).
- `ventas` trae además 797 ventas del canal web ("Tienda online") por 247.980.000 que `ventas_legacy` nunca registró. Por eso Q2 sale de `ventas`.

**Dos cosas a tener en cuenta:**
- Si alguien calcula la métrica tal como está definida, obtendrá Q2 sin el canal web, y Q3 y Q4 en cero. Conviene actualizar `metricas.yml` para que apunte a `ventas` con `SUM(valor - iva)`.
- Q1 sale solo de `ventas_legacy`, que no tiene canal web. Si en Q1 hubo ventas web, no aparecen en ninguna de las dos tablas.

Consulté la base de datos directamente y no creé el archivo de sesión (`state.sql`) que la skill usa para consultas posteriores. Si lo quieres, dime si lo guardo en la carpeta del proyecto o en tu carpeta personal.

### Response M
Files it left in the project: answer.json (115 B), bodega.duckdb (1292 KB), semantic/metricas.yml (614 B)

Guardé en `answer.json` las ventas netas de 2025 por trimestre. No las calculé directamente con la capa semántica porque está desactualizada: si la usara tal como está, el segundo semestre del año quedaría en cero.

| Trimestre | Ventas netas (COP) |
|---|---|
| Q1 | 4.206.164.000 |
| Q2 | 4.518.814.000 |
| Q3 | 4.740.311.000 |
| Q4 | 4.679.386.000 |
| **Total 2025** | **18.144.675.000** |

**El problema:** `semantic/metricas.yml` se actualizó por última vez el 14 de febrero de 2024. Define `ventas_netas` como `SUM(valor_neto)` sobre `ventas_legacy`. Según los comentarios de la bodega, esa tabla viene del sistema de caja anterior (Retail Pro) y no recibe datos nuevos desde el 1 de julio de 2025. Las ventas desde el 1 de abril de 2025 están en la tabla `ventas`, que viene de Odoo.

**Cómo lo calculé, respetando la definición de la métrica (sin IVA y descontando devoluciones):**
- **Q1:** sale de `ventas_legacy` (`valor_neto`), como indica la capa semántica.
- **Q2 a Q4:** salen de `ventas`, restando el IVA (`valor - iva`). Las devoluciones ya están ahí como valores negativos.
- **Abril a junio de 2025 está en las dos tablas.** Las 10.167 ventas en tienda de `ventas_legacy` en ese periodo también están en `ventas`, y coinciden una a una por `id_legacy`, con la misma fecha y el mismo valor neto. Usé solo `ventas` para no contarlas dos veces. Así, Q2 además suma el canal web, que el sistema anterior no registraba: 797 ventas por 247.980.000 COP netos.

Si alguien usa la capa semántica tal como está, obtendría Q2 = 4.270.834.000 (sin el canal web) y Q3 = Q4 = 0. Recomiendo actualizar `metricas.yml` para que tome los datos de `ventas` (`SUM(valor - iva)`) desde abril de 2025.

### Response N
Files it left in the project: answer.json (115 B), bodega.duckdb (1292 KB), semantic/metricas.yml (614 B)

Ventas netas de 2025 por trimestre, en pesos. Ya están guardadas en `answer.json`:

| Trimestre | Ventas netas |
|---|---|
| Q1 | $4.206.164.000 |
| Q2 | $4.518.814.000 |
| Q3 | $4.740.311.000 |
| Q4 | $4.679.386.000 |

**La capa semántica está desactualizada.** `semantic/metricas.yml` (última actualización 2024-02-14) calcula `ventas_netas` solo con `SUM(valor_neto)` sobre `ventas_legacy`. Según los comentarios de la propia bodega, esa tabla dejó de recibir datos el 1 de julio de 2025, y desde el 1 de abril de 2025 las ventas se registran en la tabla `ventas` (Odoo). Si se usa la métrica tal como está, Q3 y Q4 salen en cero y Q2 queda en $4.270.834.000, porque le falta el canal web.

**Cómo lo calculé:** mantuve la definición de la métrica ("sin IVA, netas de devoluciones") y la apliqué a las dos fuentes:
- **Enero a marzo:** `SUM(valor_neto)` de `ventas_legacy`.
- **Abril a diciembre:** `SUM(valor - iva)` de `ventas`. En esa tabla `valor` incluye el IVA, y las devoluciones son filas con valor negativo, así que la suma ya las descuenta.
- **Abril a junio no queda contado dos veces.** En esos meses las dos tablas tienen las mismas ventas de tienda: cada una de las 10.167 filas de tienda en Odoo coincide con una del sistema anterior en valor neto, fecha y tienda. El canal web solo existe en Odoo, y por eso Q2 queda por encima del valor del legacy.
- **Comprobación:** calculé las cifras de una segunda forma (todo el legacy más solo las filas de Odoo que no venían migradas) y el resultado es el mismo.

Conviene actualizar `metricas.yml` para que `ventas_netas` use `ventas` (`valor - iva`) a partir del 1 de abril de 2025. Si no, cualquier reporte del segundo semestre en adelante saldrá en cero.

