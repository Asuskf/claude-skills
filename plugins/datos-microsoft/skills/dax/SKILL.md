---
name: dax
description: Especialista en el lenguaje DAX (Power BI, Analysis Services, Fabric, Power Pivot). Cárgala antes de escribir o corregir cualquier fórmula DAX, aunque sea una medida corta; trae trampas que la memoria no cubre. Úsala para escribir, revisar, depurar u optimizar medidas, columnas y tablas calculadas, consultas DAX (DEFINE, EVALUATE) y funciones definidas por el usuario. Cubre contextos de fila y filtro, CALCULATE y sus modificadores, iteradores, funciones de ventana, inteligencia de tiempo clásica o por calendario, BLANK y errores. Se dispara con "DAX", "escribe esta medida", "CALCULATE", "ALL o REMOVEFILTERS", "KEEPFILTERS", "SUMMARIZECOLUMNS", "el total no cuadra", "año contra año", "TOTALYTD", "SAMEPERIODLASTYEAR", "OFFSET", "WINDOW", "RANK", "EVALUATE", "UDF de DAX", "SELECTEDVALUE", "DIVIDE", "may have duplicate rows, which isn't allowed". El modelo (estrella, relaciones, RLS), los modos de almacenamiento y la herramienta DAX query view están en `power-bi`.
---

# DAX

Lo esencial está aquí. Detalle, ejemplos y la fuente de cada dato en `references/practicas.md`; páginas leídas en
`references/fuentes.md` (2026-12-02). Las fuentes se citan con la ruta tras `https://learn.microsoft.com/en-us/dax/`.
Lo que la doc no dice o contradice está marcado **POR VERIFICAR** en practicas §13.

Cuándo leer `practicas.md`: contextos, tipos, BLANK, operadores y sintaxis (§1); CALCULATE y quitar filtros (§2);
relaciones (§3); funciones de tabla (§4); ventana y visual calculations (§5); inteligencia de tiempo (§6);
consultas y sentencias (§7); UDF (§8); buenas prácticas con antes → después (§9); INFO, seguridad, depuración y
Copilot (§10); restricciones con DirectQuery y RLS (§11); novedades (§12).

Skills vecinas: el modelo (estrella, relaciones, RLS, role-playing, tabla de fechas), los modos de almacenamiento,
calculation groups, field parameters y DAX query view como herramienta viven en **`power-bi`**
(`references/dax-modelado.md`). Fabric y Direct Lake, en **`msft-fabric`**.

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/dax.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

## Cómo trabajar una medida

1. **Aclarar el contexto**: en qué visual o consulta se evalúa, qué filtros llegan y qué debe dar el total.
2. **Escribirla** con variables, columnas calificadas y medidas sin calificar (§9).
3. **Probarla sin guardarla**: `DEFINE MEASURE` + `EVALUATE SUMMARIZECOLUMNS(...)` en DAX query view, DAX Studio o
   SSMS. MEASURE en DEFINE reemplaza la del modelo solo durante la consulta (plantilla en §7).
4. **Comparar** el resultado con un número conocido y revisar la fila de total, los BLANK y un filtro vacío.
5. Si se usa en una regla RLS o en una columna calculada con DirectQuery, **leer las Remarks** de cada función (§11).

Nunca dar por buena una medida sin haberla ejecutado o sin decir que no se ejecutó.

## Reglas que más fallan

1. **Contextos**: una medida se evalúa una vez por celda con su contexto de filtro; un iterador o una columna
   calculada tiene contexto de fila. CALCULATE convierte el contexto de fila en filtro (transición de contexto), y
   una medida llamada dentro de un iterador la hace sola. (fuente: `dax-overview`, `dax-glossary`,
   `calculate-function-dax`)
2. **Un filtro de CALCULATE reemplaza** el filtro de esa columna; `KEEPFILTERS` hace la intersección.
   (fuente: `calculate-function-dax`, `keepfilters-function-dax`)
3. **Booleano antes que FILTER** en CALCULATE. FILTER solo para filtrar por medida, comparar columnas o un OR
   entre columnas de tablas distintas (un OR dentro de una tabla cabe en un booleano). Ojo, no son equivalentes: la
   doc dice que `FILTER(Tabla, ...)` reemplaza los filtros de **toda** la tabla, pero FILTER solo recorre las filas
   que el contexto deja ver; el booleano reemplaza solo el filtro de su columna; `KEEPFILTERS` lo cruza con el que
   había. Con un slicer Color = Blue, el booleano da Red y KEEPFILTERS da BLANK: probar FILTER en el modelo. (fuente:
   `best-practices/dax-avoid-avoid-filter-as-filter-argument`, `keepfilters-function-dax`)
4. **BLANK no es 0**: `BLANK() = 0` es verdadero, `BLANK() == 0` no; `BLANK() + 20 = 20`. No convertir BLANK en 0:
   los visuales ocultan los grupos BLANK. (fuente: `dax-operator-reference`, `dax-glossary`,
   `best-practices/dax-avoid-converting-blank`)
5. **DIVIDE** si el denominador puede ser 0 o BLANK; `/` con una constante. (fuente:
   `best-practices/dax-divide-function-operator`)
6. **Sin IFERROR/ISERROR**: suben las consultas al storage engine; prevenir el error. (fuente:
   `best-practices/dax-error-functions`)
7. **VAR** para lo que se repite y en lugar de EARLIER; se evalúa una vez, fuera de los filtros del RETURN.
   (fuente: `best-practices/dax-variables`)
8. **Columnas calificadas, medidas no**: `Sales[Amount]`, `[Sales]`. (fuente:
   `best-practices/dax-column-measure-references`)
9. **SELECTEDVALUE** en lugar de IF + HASONEVALUE + VALUES; **COUNTROWS** en lugar de COUNT para contar filas.
   (fuente: `best-practices/dax-selectedvalue`, `best-practices/dax-countrows`)
10. **Ventana con ORDERBY y PARTITIONBY explícitos**; MATCHBY si no identifican cada fila. (fuente:
    `best-practices/dax-understand-orderby`)
11. **SWITCH(TRUE(), ...)** en lugar de IF anidados; el orden de las condiciones importa. Todas las ramas de SWITCH
    deben ser del mismo tipo, mientras IF puede devolver tipos mezclados: un IF así da error al pasarlo a SWITCH.
    (fuente: `switch-function-dax`, `if-function-dax`)
12. **Tiempo**: tabla de fechas marcada y fechas contiguas; las funciones de semana solo funcionan con calendario,
    que sigue en preview y tiene límites (§6). (fuente: `time-intelligence-functions-dax`, `dateadd-function-dax`, `dateswtd-function-dax`)

## Elegir la función

| Necesitas | Usa | Ojo |
|---|---|---|
| % del total | `DIVIDE([M], CALCULATE([M], REMOVEFILTERS(T[col])))` | ALL devuelve tabla; REMOVEFILTERS solo limpia |
| Total de lo que ve el usuario | `ALLSELECTED` | Conserva los filtros explícitos |
| Activar una relación inactiva | `USERELATIONSHIP` dentro de CALCULATE | No se puede con RLS: la regla habla de la tabla de la medida y el ejemplo de la doc falla con RLS en otra tabla |
| Filtrar sin relación | `TREATAS` | Mismas columnas y en el mismo orden; con SUMMARIZECOLUMNS, ver la fila siguiente |
| Agrupar en una consulta o tabla | `SUMMARIZECOLUMNS` | Quita filas con todas las expresiones en BLANK. Desde junio de 2024, un filtro externo (p. ej. un CALCULATETABLE que la envuelve) ya no filtra sus columnas de agrupación; SUMMARIZE conserva lo anterior |
| Agregar sobre una tabla variable | `GROUPBY` + `CURRENTGROUP()` | Sin CALCULATE implícito |
| Valor de la fila anterior | `OFFSET(-1, ..., ORDERBY(...), PARTITIONBY(...))` | Tabla vacía fuera de partición |
| Ranking | `RANK` (empates SKIP o DENSE) o `ROWNUMBER` | ROWNUMBER da error si un empate no se resuelve con más columnas o MATCHBY |
| Acumulado del año | `TOTALYTD` o `CALCULATE([M], DATESYTD(...))` | `year_end_date` depende de la configuración regional |
| Mismo periodo del año anterior | `SAMEPERIODLASTYEAR` = `DATEADD(..., -1, YEAR)` | Calendario y columna difieren en bisiestos |
| Suma corrida o media móvil en un visual | `RUNNINGSUM`, `MOVINGAVERAGE` | Solo en visual calculations |
| Leer el modelo (tablas, medidas) | `INFO.VIEW.*` | El resto de INFO.* solo en consultas |
| Depurar un valor intermedio | `EVALUATEANDLOG` | Completo solo en Power BI Desktop |

## Límites que importan

| Qué | Valor | Fuente |
|---|---|---|
| Cálculos sobre texto | Pueden limitarse a 64 KB | `dax-overview` |
| Anidamiento en columnas calculadas | 64 niveles según `dax-overview`; "any level" según `dax-syntax-reference` (POR VERIFICAR) | `dax-overview` |
| USERELATIONSHIP anidados | 10 | `userelationship-function-dax` |
| UDF | Nivel de compatibilidad 1702 o más; GA en Power BI desde junio de 2026 | `best-practices/dax-user-defined-functions` |
| TOPN con empate | Puede devolver más de N filas | `topn-function-dax` |
| TOJSON | 10 filas por defecto | `tojson-function-dax` |
| Copilot en DAX query view | Requiere capacidad Fabric; ve metadatos (y min/max de muestra en Import); en Desktop es función preview | `dax-copilot` |

## Antipatrones

| No hagas | Haz en su lugar |
|---|---|
| `CALCULATE([M], FILTER(Producto, Producto[Color] = "Red"))` sin pensar qué filtros quita | `CALCULATE([M], Producto[Color] = "Red")` si basta reemplazar el filtro de Color, o `KEEPFILTERS(...)` si el del usuario debe seguir mandando. Ninguna equivale del todo a FILTER sobre la tabla: comprobar con un slicer activo |
| `IFERROR([A] / [B], 0)` | `DIVIDE([A], [B])` (da BLANK); `DIVIDE([A], [B], 0)` solo si de verdad se quiere 0 |
| `IF(ISBLANK([M]), 0, [M])` para "llenar" el visual | Dejar BLANK |
| Repetir la misma subexpresión o usar EARLIER | `VAR` |
| `COUNT(T[Fecha])` para contar filas | `COUNTROWS(T)`, que cuenta todas las filas; solo da lo mismo si la columna no tiene BLANK |
| `IF(HASONEVALUE(c), VALUES(c))` | `SELECTEDVALUE(c)` |
| `OFFSET` o `WINDOW` sin ORDERBY ni PARTITIONBY | Escribirlos siempre |
| IF anidados | `SWITCH(TRUE(), ...)`, con ramas del mismo tipo |
| `'Mi variable'` o `[Mi variable]` | `MiVariable` sin delimitadores |
| `DEFINE TABLE` o `COLUMN` en consultas | Variables o la tabla del modelo; son de uso interno |
| Usar TEXTCONTAINS, TEXTSIMILARITY o TABLEOF de memoria | Leer su página primero (practicas §12) |

## Checklist de revisión

- [ ] Cada medida dice en qué contexto se evalúa y qué debe dar el total; se probó con DEFINE MEASURE + EVALUATE.
- [ ] Columnas calificadas y medidas sin calificar; nombres con espacios entre comillas simples.
- [ ] Filtros booleanos en CALCULATE; FILTER solo si hace falta; KEEPFILTERS donde se quiere intersección.
- [ ] Sin IFERROR/ISERROR; DIVIDE donde el denominador puede ser 0 o BLANK; BLANK no convertido en 0.
- [ ] VAR para lo repetido; sin EARLIER.
- [ ] Funciones de ventana con ORDERBY y PARTITIONBY; sin empates que rompan ROWNUMBER.
- [ ] Inteligencia de tiempo sobre tabla de fechas marcada; las de semana, con calendario.
- [ ] Nada de RUNNINGSUM, MOVINGAVERAGE o LOOKUP fuera de visual calculations.
- [ ] Si va en RLS o en columna calculada con DirectQuery: cada función admitida ahí (practicas §11).
- [ ] UDF con `///`, tipos en los parámetros y nivel de compatibilidad 1702 o más.
