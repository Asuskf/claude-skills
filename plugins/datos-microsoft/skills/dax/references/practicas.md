# Prácticas detalladas: DAX

Leídas el 2026-12-02 en la referencia oficial de DAX. Base de todas las URLs: `https://learn.microsoft.com/en-us/dax/`
(en este archivo la fuente se cita con el resto de la ruta, p. ej. `calculate-function-dax`). Lo que la doc no
dice o se contradice va marcado **POR VERIFICAR**. Los ejemplos de DAX son propios, cortos y sobre el modelo de
ejemplo de la doc (Adventure Works DW 2020: Customer, Date, Product, Reseller, Sales, Sales Order, Sales Territory;
año fiscal desde el 1 de julio; fuente: `dax-sample-model`).

## 1. Lenguaje base

### 1.1 Contextos
- **Contexto de fila**: "la fila actual". Lo usan las columnas calculadas y los iteradores (SUMX, FILTER...).
  (fuente: `dax-glossary`)
- **Contexto de filtro**: los valores permitidos por columna. Evalúa las medidas y se propaga por las relaciones.
  (fuente: `dax-glossary`)
- **Contexto de consulta**: lo que el cliente (visual, tabla dinámica) aplica a cada celda; una medida se evalúa
  una vez por celda, cada una con su contexto. (fuente: `dax-overview`)
- **Transición de contexto**: CALCULATE convierte el contexto de fila en contexto de filtro. Una medida usada en
  contexto de fila la hace sola, porque lleva un CALCULATE implícito. (fuente: `calculate-function-dax`)

### 1.2 Tipos, BLANK y coerción
- Tipos: Whole Number (entero de 64 bits), Decimal (real de 64 bits), Boolean, Text, Date, Currency (4 decimales),
  Variant, Blank. (fuente: `dax-overview`) Variant es el tipo del resultado de una expresión (p. ej. un IF con
  ramas de distinto tipo), no de columnas importadas, que no lo admiten. (fuente: `if-function-dax`,
  `dax-syntax-reference`)
- BLANK es la ausencia de valor, parecido a NULL de SQL pero no igual: `BLANK() + 20 = 20`. Se crea con `BLANK()`
  y se prueba con `ISBLANK`. (fuente: `dax-glossary`, `dax-overview`)
- Las comparaciones, salvo `==`, tratan BLANK como 0, `""`, `DATE(1899,12,30)` o FALSE. `[Col] = 0` es verdadero
  con BLANK; `[Col] == 0` no. (fuente: `dax-operator-reference`)
- Coerción: `1 & 2` da `"12"` y `"1" + "2"` da `3`. Comparar grupos distintos (número, booleano, texto) da error,
  p. ej. `"1" > 0`. (fuente: `dax-overview`, `dax-operator-reference`)
- DAX no tiene funciones para convertir el tipo de datos ya importados. (fuente: `dax-syntax-reference`)
- Una tabla de una sola fila y una sola columna se trata como escalar. (fuente: `dax-syntax-reference`)

### 1.3 Operadores
- Precedencia, de mayor a menor: `^`, signo, `* /`, `+ -`, `&`, comparadores (incluido `IN`), `NOT`.
  `-2^2 = -4` y `(-2)^2 = 4`. (fuente: `dax-operator-reference`)
- `&&` y `||` no aparecen en esa tabla de precedencia: **POR VERIFICAR**; usar paréntesis.
- No existen el operador de porcentaje ni los rangos de Excel. (fuente: `dax-operator-reference`)
- Constructor de tabla con llaves y pertenencia con `IN`: `'Product'[Color] IN { "Red", "Blue" }`.
  (fuente: `dax-operator-reference`)

### 1.4 Sintaxis y nombres
- Tabla con espacios, caracteres especiales o no ASCII entre comillas simples: `'Sales Order'[Channel]`. Columna
  entre corchetes; el nombre calificado es `Tabla[Columna]`. (fuente: `dax-syntax-reference`)
- El nombre calificado es obligatorio en VALUES, ALL, ALLEXCEPT, los filtros de CALCULATE/CALCULATETABLE,
  RELATEDTABLE y la inteligencia de tiempo. (fuente: `dax-syntax-reference`)
- Medida: nombre entre corchetes y único en el modelo. Los nombres no distinguen mayúsculas.
  (fuente: `dax-syntax-reference`)
- Las funciones sin argumentos llevan paréntesis: `PI()`, `BLANK()`. (fuente: `dax-syntax-reference`)
- Comillas copiadas de la web o de Word pueden no ser ASCII y rompen la referencia. (fuente: `dax-syntax-reference`)
- Literal de fecha `dt"2020-01-31"`, desde agosto de 2021 en Power BI Desktop. (fuente: `dax-syntax-reference`)
- En la firma de una función, `expression` se evalúa por fila y `value` una sola vez.
  (fuente: `dax-parameter-naming-conventions`)
- Comentarios: `//` de línea y `/* */` de bloque; las UDF se documentan con `///` (ver §8).
  (fuente: `best-practices/dax-user-defined-functions`)

### 1.5 Límites y conducta del motor
- Los cálculos sobre texto pueden limitarse a 64 KB. (fuente: `dax-overview`) Anidamiento: `dax-overview` dice
  hasta 64 niveles en columnas calculadas y `dax-syntax-reference` dice "any level"; **POR VERIFICAR**, y no
  acercarse a ese límite.
- DAX no modifica ni inserta filas: solo crea columnas, medidas y tablas calculadas. (fuente: `dax-syntax-reference`)
- Las columnas calculadas no se recalculan hasta que se procesa el modelo. (fuente: `dax-overview`)
- Sin integridad referencial, las claves sin pareja cambian resultados (VALUES añade una fila en blanco, ver §4).
  (fuente: `dax-overview`, `values-function-dax`)
- No existe la "calculated measure": se dice medida. Medidas y columnas calculadas devuelven escalar; una tabla
  calculada, tabla. (fuente: `dax-glossary`)

## 2. CALCULATE y filtros

- `CALCULATE(<expresión>[, <filtro>...])`; CALCULATETABLE igual, pero devuelve tabla. Los filtros pueden ser
  booleanos, expresiones de tabla o modificadores (REMOVEFILTERS, ALL, ALLEXCEPT, ALLNOBLANKROW, KEEPFILTERS,
  USERELATIONSHIP, CROSSFILTER). (fuente: `calculate-function-dax`, `calculatetable-function-dax`)
- Un filtro sobre una columna ya filtrada **reemplaza** el filtro existente; las columnas no mencionadas conservan
  los suyos. KEEPFILTERS hace la **intersección** en vez de reemplazar. (fuente: `calculate-function-dax`,
  `keepfilters-function-dax`)
- En CALCULATE, un filtro booleano solo puede referenciar columnas de una tabla; no medidas, no CALCULATE anidado,
  no funciones que escaneen o devuelvan tabla (salvo como argumento de una agregación). (fuente:
  `calculate-function-dax`) La página de CALCULATETABLE dice que cada booleano referencia **una sola** columna,
  aunque también que hace exactamente lo mismo que CALCULATE: las dos páginas no coinciden. (fuente:
  `calculatetable-function-dax`)
- **Booleano antes que FILTER**: las tablas Import son columnares y optimizadas para filtrar columnas. FILTER se
  reserva para filtrar por una medida, comparar columnas o un OR entre columnas de tablas distintas; un OR dentro de
  una tabla cabe en un booleano (`'Product'[Color] = "Red" || 'Product'[Color] = "Blue"`). (fuente:
  `calculate-function-dax`, `keepfilters-function-dax`)
  (fuente: `best-practices/dax-avoid-avoid-filter-as-filter-argument`)
- **No son equivalentes**: la doc dice que `FILTER('Product', ...)` reemplaza cualquier filtro de la tabla
  Product, pero FILTER solo recorre las filas que el contexto deja ver, así que su resultado con un slicer sobre la
  misma columna hay que probarlo (**POR VERIFICAR** en el modelo). El booleano reemplaza solo el filtro de Color;
  `KEEPFILTERS` lo cruza con el que ya había. Con un slicer Color = Blue, el booleano da Red y KEEPFILTERS da BLANK. Elegir según lo que deba ver el usuario y probarlo
  con un slicer activo. (fuente: `best-practices/dax-avoid-avoid-filter-as-filter-argument`, `keepfilters-function-dax`)
  ```dax
  -- Filtra toda Product con las filas visibles que son rojas
  CALCULATE ( [Sales], FILTER ( 'Product', 'Product'[Color] = "Red" ) )
  -- Reemplaza solo el filtro de Color (más rápido)
  CALCULATE ( [Sales], 'Product'[Color] = "Red" )
  -- Cruza con el filtro de Color que ya había
  CALCULATE ( [Sales], KEEPFILTERS ( 'Product'[Color] = "Red" ) )
  ```
- CALCULATE documenta `&&` y `||` para combinar filtros. En CALCULATETABLE, los filtros separados por comas se
  evalúan con AND. (fuente: `calculate-function-dax`, `calculatetable-function-dax`)
- El orden de evaluación entre filtros y modificadores no está descrito en estas páginas: **POR VERIFICAR**.

### 2.1 Quitar o conservar filtros
| Función | Qué hace | Úsala para |
|---|---|---|
| `ALL(tabla o columnas)` | Devuelve la tabla o columnas sin filtros; solo admite tabla o columnas base | Denominadores de "% del total" |
| `ALLEXCEPT(tabla, col...)` | Quita todos los filtros de la tabla salvo los de las columnas indicadas | "Todo menos estas columnas" |
| `ALLSELECTED(...)` | Quita los filtros de filas y columnas de la consulta y conserva los filtros explícitos | Totales visuales |
| `REMOVEFILTERS(...)` | Solo limpia filtros; no devuelve tabla | Limpiar dentro de CALCULATE; la doc lo prefiere a ALL cuando la herramienta lo admite |
| `KEEPFILTERS(expr)` | Intersección con el filtro existente | Acumular filtros sobre la misma columna |

(fuentes: `all-function-dax`, `allexcept-function-dax`, `allselected-function-dax`, `removefilters-function-dax`,
`keepfilters-function-dax`, `calculate-function-dax`)

- **Auto-exist**: con varios slicers sobre la misma tabla que una medida con ALL, el motor puede fusionar los
  filtros y calcular solo sobre las combinaciones que existen. (fuente: `all-function-dax`)

### 2.2 Valor único
- `SELECTEDVALUE(col[, alternativa])` equivale a `IF(HASONEVALUE(col), VALUES(col), alternativa)` y es más
  eficiente. (fuente: `selectedvalue-function-dax`, `best-practices/dax-selectedvalue`)
- `HASONEVALUE(col)` = `COUNTROWS(VALUES(col)) = 1`; el argumento no puede ser una expresión.
  (fuente: `hasonevalue-function-dax`)
- `ISINSCOPE(col)` dice si la columna es el nivel actual de una jerarquía; es la forma de calcular "% sobre el
  padre" con `SWITCH(TRUE(), ...)`. (fuente: `isinscope-function-dax`)

## 3. Relaciones

- `RELATED(col)`: valor de la tabla del lado uno; necesita contexto de fila y una relación muchos-a-uno. No
  funciona a través de una relación limitada. (fuente: `related-function-dax`)
- `RELATEDTABLE(tabla)`: atajo de CALCULATETABLE sin filtro. (fuente: `relatedtable-function-dax`)
- `USERELATIONSHIP(col1, col2)`: solo dentro de funciones que reciben filtros (CALCULATE, CALCULATETABLE,
  TOTALYTD...). Activa una relación inactiva y sobrescribe la activa; uno por relación; gana el más interno; hasta
  10 anidados. **No** se puede usar con RLS: la regla habla de la tabla que contiene la medida, pero el ejemplo de
  la doc falla con RLS en otra tabla (DimCustomer). (fuente: `userelationship-function-dax`)
- `CROSSFILTER(col1, col2, dirección)`: None, Both, OneWay, OneWay_LeftFiltersRight, OneWay_RightFiltersLeft.
  OneWay no vale en 1:1; los OneWay_* no valen en 1:1 ni en muchos-a-uno. Solo dentro de funciones con filtro.
  (fuente: `crossfilter-function-dax`)
- `TREATAS(tabla, col...)`: aplica los valores de una tabla como filtro sobre columnas de otra sin relación. Número
  y orden de columnas deben coincidir; los valores que no existen se ignoran. Es para cuando no hay relación; si
  hay varias relaciones entre las tablas, la doc recomienda USERELATIONSHIP. Con SUMMARIZECOLUMNS ver §4 (SelfValue).
  (fuente: `treatas-function-dax`)
- `LOOKUPVALUE`: si hay relación, la doc prefiere RELATED. Quita los filtros de la tabla del resultado, hace
  transición de contexto y puede crear dependencias circulares en columnas calculadas. (fuente:
  `lookupvalue-function-dax`)
- `EARLIER`: valor de la pasada externa; rendimiento cuadrático. Sustituir por variables.
  (fuente: `earlier-function-dax`, `best-practices/dax-variables`)

## 4. Funciones de tabla

- **SUMMARIZECOLUMNS**: agrupa por columnas y añade expresiones; excluye filas donde **todas** las expresiones son
  BLANK. No garantiza orden y una columna no puede repetirse. Mezclar KEEPFILTERS y filtros normales sobre la misma
  tabla da error (la doc lo llama restricción temporal). No se usa en visual calculations.
  (fuente: `summarizecolumns-function-dax`)
- Desde junio de 2024, SUMMARIZECOLUMNS admite transición de contexto dentro de medidas, y los filtros de otra
  tabla, como un CALCULATETABLE que envuelve a SUMMARIZECOLUMNS, ya no filtran las columnas de agrupación (semántica SelfValue), lo que cambia
  resultados de medidas antiguas. SUMMARIZE conserva el comportamiento anterior. (fuente:
  `summarizecolumns-function-dax`)
- **SUMMARIZE**: las columnas de agrupación no pueden ser expresiones y deben estar en la tabla o en una
  relacionada; admite ROLLUP e ISSUBTOTAL. (fuente: `summarize-function-dax`)
- **ADDCOLUMNS**: añade columnas calculadas fila a fila; no agrupa. (fuente: `addcolumns-function-dax`)
- **GROUPBY**: no hace CALCULATE implícito; sus columnas nuevas usan `CURRENTGROUP()` dentro de una función X. Para
  tablas físicas la doc recomienda SUMMARIZECOLUMNS o SUMMARIZE. (fuente: `groupby-function-dax`)
- **TOPN**: con empate en la fila N devuelve todas las empatadas (más de N filas); `N <= 0` da tabla vacía; orden
  descendente por defecto; no ordena el resultado. (fuente: `topn-function-dax`)
- **VALUES** con columna añade una fila en blanco si hay claves sin pareja; DISTINCT(col) no la añade y acepta
  expresiones de columna. (fuente: `values-function-dax`, `distinct-function-dax`)

## 5. Funciones de ventana y visual calculations

- WINDOW, OFFSET, INDEX, RANK y ROWNUMBER sirven en medidas, columnas y tablas calculadas y visual calculations.
  Parámetros comunes: `relation`, `ORDERBY`, `blanks` (DEFAULT/FIRST/LAST), `PARTITIONBY`, `MATCHBY`; `reset` solo
  en visual calculations. (fuente: `window-function-dax`)
- **Escribir siempre ORDERBY y PARTITIONBY**: si no, la función añade columnas por su cuenta sin orden garantizado.
  Si ORDERBY + PARTITIONBY no identifican cada fila, da el error de filas duplicadas del parámetro Relation; MATCHBY
  lo resuelve. (fuente: `best-practices/dax-understand-orderby`, `offset-function-dax`)
  ```dax
  -- Antes
  OFFSET ( -1, vRelation, PARTITIONBY ( [Color] ) )
  -- Después
  OFFSET ( -1, vRelation, ORDERBY ( [CalendarYear] ), PARTITIONBY ( [Color] ) )
  ```
- Sin `relation`, ORDERBY es obligatorio y sus columnas deben ser de una sola tabla y calificadas. En una columna
  calculada de la misma tabla sin ORDERBY, WINDOW, OFFSET e INDEX dan error. (fuente: `window-function-dax`)
- `blanks = DEFAULT`: los BLANK numéricos se ordenan entre cero y los negativos; los de texto, antes de todo texto.
  (fuente: `window-function-dax`)
- Fuera de la partición, WINDOW, OFFSET e INDEX devuelven tabla vacía: envolverlas en una agregación o en
  SELECTCOLUMNS. INDEX es base 1; negativos cuentan desde el final. (fuente: `window-function-dax`,
  `index-function-dax`)
- RANK: empates SKIP por defecto o DENSE; BLANK en filas de total. ROWNUMBER da error si un empate no se resuelve
  con más columnas de orden o con MATCHBY. (fuente: `rank-function-dax`, `rownumber-function-dax`)
- **Solo en visual calculations**: RUNNINGSUM, MOVINGAVERAGE (ventana constante), LOOKUP, LOOKUPWITHTOTALS, FIRST,
  LAST, NEXT y PREVIOUS. (fuente: `runningsum-function-dax`, `movingaverage-function-dax`, `lookup-function-dax`,
  `new-dax-functions`)
- La doc desaconseja GROUPBY y las funciones de inteligencia de tiempo dentro de visual calculations.
  (fuente: `groupby-function-dax`, `dateadd-function-dax`)
- El ejemplo 1 de WINDOW usa un argumento `KEEP` que no está en su sintaxis ni en sus parámetros: no usarlo.
  (fuente: `window-function-dax`)

## 6. Inteligencia de tiempo

- Requiere marcar una tabla con columna de fechas como tabla de fechas. (fuente: `time-intelligence-functions-dax`)
- Hay dos formas: **clásica** (recibe una columna de fechas) y **basada en calendario** (recibe una referencia de
  calendario). Dan resultados distintos en bisiestos: 29 feb 2008 menos un año da 1 mar 2007 con calendario y
  28 feb 2007 en la clásica. (fuente: `dateadd-function-dax`, `sameperiodlastyear-function-dax`)
- Los calendarios siguen en preview: activar *Enhanced DAX Time Intelligence* en Desktop. No van con conexión en vivo ni
  modelos compuestos, no se crean en el servicio y sus funciones no se anidan. (fuente:
  https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-time-intelligence, 2026-12-22)
- Las funciones de semana (DATESWTD, TOTALWTD, STARTOFWEEK, ENDOFWEEK, NEXTWEEK, PREVIOUSWEEK, OPENINGBALANCEWEEK,
  CLOSINGBALANCEWEEK) solo funcionan con calendario; llegaron en septiembre de 2025. (fuente: `dateswtd-function-dax`,
  `new-dax-functions`)
- `DATEADD`: con columna devuelve solo fechas que existen; si las fechas del contexto no son contiguas da error;
  el intervalo va sin comillas; `extension` y `truncation` solo con calendario. (fuente: `dateadd-function-dax`)
- `SAMEPERIODLASTYEAR(fechas)` = `DATEADD(fechas, -1, YEAR)`. (fuente: `sameperiodlastyear-function-dax`)
- `PARALLELPERIOD` devuelve periodos completos; DATEADD, parciales. (fuente: `parallelperiod-function-dax`)
- `DATESYTD`: `year_end_date` es texto que depende de la configuración regional y solo vale con columna;
  `TOTALYTD` con calendario no lleva `year_end_date`. La doc recomienda el formato mes/día. Para un año fiscal al
  30 de junio con columna: `TOTALYTD([Sales], 'Date'[Date], "6/30")`. (fuente: `datesytd-function-dax`, `totalytd-function-dax`)
- `DATESINPERIOD`: DAY, WEEK (solo calendario), MONTH, QUARTER, YEAR; `endbehavior` PRECISE (defecto) o ENDALIGNED.
  (fuente: `datesinperiod-function-dax`)

## 7. Consultas DAX y sentencias

- Forma: `[DEFINE ...] EVALUATE <tabla> [ORDER BY ...] [START AT ...]`. Solo EVALUATE es obligatorio y puede haber
  varios. (fuente: `dax-queries`)
- `DEFINE`: un solo bloque, antes del primer EVALUATE, válido para todos. Admite VAR, MEASURE, TABLE, COLUMN y
  FUNCTION; las definiciones pueden referirse unas a otras sin importar el orden. TABLE y COLUMN son de uso
  interno y no se recomiendan. (fuente: `define-statement-dax`, `dax-queries`)
- `MEASURE` en DEFINE sobrescribe la medida del modelo solo durante la consulta: así se prueba un cambio sin
  guardarlo. (fuente: `measure-statement-dax`)
- EVALUATE recibe una tabla; un escalar va en `{ }` o `ROW()`. (fuente: `dax-queries`)
- `ORDER BY`: ASC por defecto; no usa el "ordenar por columna" del modelo. TOPN no usa el ORDER BY para elegir
  filas. (fuente: `dax-queries`)
- `START AT`: solo constantes, una por cada columna del ORDER BY. (fuente: `startat-statement-dax`)
- `VAR`: nombre sin delimitadores (`'v'` o `[v]` dan error); letras ASCII y dígitos, con `__` admitido como
  prefijo. En una
  tabla variable no se escribe `Tabla[Columna]`. Una medida no puede usar variables definidas fuera de su
  expresión. (fuente: `var-dax`)
- Parámetros XMLA con `@`, todos de tipo texto; uno definido y no usado, o usado y no definido, da error.
  (fuente: `dax-queries`)
- Dónde se ejecutan: DAX query view de Power BI Desktop, SSMS, DAX Studio, notebooks de Fabric con semantic link,
  la API REST Execute Queries y Power Automate. (fuente: `dax-queries`)

Plantilla para probar una medida antes de guardarla:
```dax
DEFINE
    MEASURE Sales[Margen] =
        VAR Venta = SUM ( Sales[Sales Amount] )
        VAR Costo = SUM ( Sales[Total Product Cost] )
        RETURN DIVIDE ( Venta - Costo, Venta )
EVALUATE
    SUMMARIZECOLUMNS ( 'Date'[Fiscal Year], "Margen %", [Margen] )
ORDER BY 'Date'[Fiscal Year]
```
(El modelo de ejemplo no trae medidas, por eso la plantilla suma columnas. Comprobar los nombres de columna en el
modelo real; las tres salen en ejemplos de la doc. `dax-syntax-reference` pone `%` entre los caracteres no válidos
en nombres, pero ejemplos oficiales usan medidas como "YoY%": la doc se contradice, así que la plantilla lo evita en
el nombre y lo usa solo en el alias. DIVIDE devuelve una proporción: darle formato de porcentaje a la medida.
(fuente: `dax-syntax-reference`, `var-dax`, `calculate-function-dax`, `evaluateandlog-function-dax`))

## 8. Funciones definidas por el usuario (UDF)

- Sintaxis: `FUNCTION Nombre = ( param : tipo, ... ) => cuerpo`, dentro de `DEFINE` en DAX query view. Tipos de
  parámetro ANYVAL, SCALAR, TABLE, ANYREF, CALENDARREF, COLUMNREF, MEASUREREF, TABLEREF, con subtipos como NUMERIC; modo VAL (se evalúa una vez) o EXPR (se
  evalúa donde se usa); valor por defecto opcional. (fuente: `function-statement-dax`,
  `best-practices/dax-user-defined-functions`)
- Empaquetan reglas de negocio reutilizables. Documentarlas con `///`, que sale en IntelliSense (`//` no), y poner
  tipos a los parámetros. (fuente: `best-practices/dax-user-defined-functions`)
- Requieren nivel de compatibilidad 1702 o más. Sin recursión, sin sobrecarga, sin tipo de retorno explícito; no
  se pueden ocultar ni poner en carpetas; la seguridad a nivel de objeto no se transfiere.
  (fuente: `best-practices/dax-user-defined-functions`)
- Estado: GA en Power BI Desktop y Service desde la versión de junio de 2026. (fuente:
  `best-practices/dax-user-defined-functions`)
  (fuente: `best-practices/dax-user-defined-functions`, `dax-glossary`)
  ```dax
  DEFINE
      /// Suma el impuesto a un monto.
      FUNCTION ConImpuesto = ( monto : NUMERIC ) => monto * 1.1
  EVALUATE { ConImpuesto ( 10 ) }
  ```

## 9. Buenas prácticas oficiales (con antes → después)

1. **Variables** para subexpresiones repetidas y en lugar de EARLIER. En el ejemplo de la doc, la medida YoY tarda
   "about half the query time". Las variables se evalúan fuera de los filtros del RETURN.
   (fuente: `best-practices/dax-variables`)
   ```dax
   VAR AnioAnterior = CALCULATE ( [Sales], PARALLELPERIOD ( 'Date'[Date], -12, MONTH ) )
   RETURN DIVIDE ( [Sales] - AnioAnterior, AnioAnterior )
   ```
2. **DIVIDE** si el denominador puede ser 0 o BLANK; `/` si es una constante distinta de cero. Devuelve BLANK por
   defecto; `alternateresult` debe ser constante. (fuente: `best-practices/dax-divide-function-operator`,
   `divide-function-dax`)
3. **No convertir BLANK en 0**: un cero vuelve denso un cálculo disperso y el visual muestra grupos vacíos; los
   visuales ocultan los grupos BLANK por defecto. `DIVIDE([Profit], [Sales], 0)` → `DIVIDE([Profit], [Sales])`.
   (fuente: `best-practices/dax-avoid-converting-blank`)
4. **Evitar IFERROR/ISERROR**: aumentan las consultas al storage engine. Prevenir el error con IF o funciones
   tolerantes. `IFERROR([Profit] / [Sales], BLANK())` → `DIVIDE([Profit], [Sales])`. Solo equivale cuando el error
   posible es la división por cero; IFERROR atrapa cualquier error. Para devolver 0 en lugar de BLANK:
   `DIVIDE([Profit], [Sales], 0)` (el tercer argumento debe ser constante; fuente: `divide-function-dax`).
   (fuente: `best-practices/dax-error-functions`)
5. **Referencias**: columnas siempre calificadas (`Sales[Amount]`), medidas nunca (`[Sales]`). Así una medida no
   se rompe si cambia de tabla. (fuente: `best-practices/dax-column-measure-references`)
6. **SELECTEDVALUE** en lugar de IF + HASONEVALUE + VALUES. (fuente: `best-practices/dax-selectedvalue`)
7. **COUNTROWS(tabla)** para contar filas, no `COUNT(columna)`: más eficiente y cuenta todas las filas, incluidas
   las que tienen BLANK. Solo da lo mismo que COUNT si esa columna no tiene BLANK. (fuente:
   `best-practices/dax-countrows`)
8. **Booleano antes que FILTER** en CALCULATE (§2). (fuente: `best-practices/dax-avoid-avoid-filter-as-filter-argument`)
9. **ORDERBY y PARTITIONBY explícitos** en funciones de ventana (§5). (fuente: `best-practices/dax-understand-orderby`)
10. **SWITCH(TRUE(), ...)** en lugar de IF anidados: el orden de las condiciones importa y todas las ramas deben ser
    del mismo tipo. IF sin rama falsa devuelve BLANK; IF.EAGER evalúa las dos ramas. (fuente: `switch-function-dax`,
    `if-function-dax`)
11. **Unicode**: con `UnicodeCharacterBehavior = CodePoints` (por defecto CodeUnits), LEN y otras cuentan distinto;
    se cambia por XMLA y exige un refresco completo. (fuente: `best-practices/dax-unicode-character-behavior`)

## 10. Información, INFO, seguridad, depuración y Copilot

- Agregadores frente a iteradores: SUM suma una columna; SUMX evalúa una expresión por fila. COUNT no admite
  booleanos y COUNTA sí. (fuente: `aggregation-functions-dax`)
- **INFO.***: basadas en las DMV de Analysis Services; devuelven tablas que se combinan con FILTER, SELECTCOLUMNS o
  ADDCOLUMNS. Piden permiso de administrador del modelo (algunas, también del workspace). Solo INFO.VIEW.TABLES,
  .COLUMNS, .MEASURES y .RELATIONSHIPS sirven en tablas, columnas y medidas; el resto, solo en consultas. Pueden
  fallar según el nivel de compatibilidad o el modo de almacenamiento. (fuente: `info-functions-dax`)
- `USERPRINCIPALNAME()` devuelve el UPN al conectarse. (fuente: `userprincipalname-function-dax`) USERNAME,
  USEROBJECTID y USERCULTURE existen; no se leyeron. (fuente: `information-functions-dax`)
- `EVALUATEANDLOG(valor[, etiqueta][, maxFilas])`: devuelve el valor y lo registra en un evento DAX Evaluation Log.
  Solo funciona del todo en Power BI Desktop; en otros sitios no hace nada, y una optimización puede saltarlo.
  (fuente: `evaluateandlog-function-dax`)
- `TOJSON(tabla[, maxFilas])` convierte 10 filas por defecto. (fuente: `tojson-function-dax`)
- **Copilot en DAX query view**: escribe, modifica y explica consultas desde lenguaje natural. Requiere un workspace
  con capacidad Fabric; usa metadatos (y min/max de muestra en Import); puede no conocer funciones recientes y sus
  explicaciones pueden fallar. Envía todo el texto de la ventana. En Desktop se activa en *Preview features*.
  (fuente: `dax-copilot`)

## 11. Restricciones con DirectQuery y RLS

La frase "not supported for use in DirectQuery mode when used in calculated columns or row-level security (RLS)
rules" aparece en: CALCULATE, CALCULATETABLE, FILTER, ALL, ALLEXCEPT, ALLSELECTED, REMOVEFILTERS, KEEPFILTERS,
SELECTEDVALUE, LOOKUPVALUE, EARLIER, RELATEDTABLE, CROSSFILTER, TREATAS, SUMMARIZECOLUMNS, SUMMARIZE, ADDCOLUMNS,
GROUPBY, TOPN, VALUES, DISTINCT, IFERROR, HASONEVALUE, ISINSCOPE, PATH y las funciones de tiempo leídas (DATEADD,
DATESYTD, TOTALYTD, PARALLELPERIOD, SAMEPERIODLASTYEAR, DATESINPERIOD, DATESWTD). (fuente: la página de cada función)

- RELATED y USERELATIONSHIP no la llevan; USERELATIONSHIP tiene su propia restricción con RLS (§3).
- Las páginas de las funciones de ventana no mencionan DirectQuery.
- Antes de usar una función en una regla RLS o en una columna calculada de un modelo DirectQuery, leer la
  "Remarks" de su página.

## 12. Novedades (según `new-dax-functions`, actualizada el 2026-09-29)

| Fecha | Funciones |
|---|---|
| sep. 2026 | TEXTCONTAINS, TEXTSIMILARITY |
| feb. 2026 | TABLEOF |
| sep. 2025 | Funciones de semana de inteligencia de tiempo (TOTALWTD, STARTOFWEEK...) |
| jun. 2025 | LOOKUP, LOOKUPWITHTOTALS (solo visual calculations) |
| ene. 2024 | FIRST, LAST, NEXT, PREVIOUS (solo visual calculations) |
| 2023 | MATCHBY, RANK, ROWNUMBER, LINEST, LINESTX |

La página no da estado preview o GA de ninguna. `TABLEOF(<columna, medida o calendario>)` devuelve una referencia de
tabla. `TEXTCONTAINS(<columna>, <texto>[, TEXTMATCHING|FUZZYMATCHING|PHRASEMATCHING])` va con Import, Dual o Direct Lake y
no ignora tildes. (fuente: `tableof-function-dax`, `textcontains-function-dax`, 2026-12-22) TEXTSIMILARITY no se leyó:
**POR VERIFICAR** su sintaxis antes de usarla.

## 13. Contradicciones y huecos (POR VERIFICAR)

- Precedencia de `&&` y `||` (§1.3): la tabla oficial no los incluye; usar paréntesis.
- Límite de anidamiento: 64 niveles o "any level" (§1.5).
- Qué devuelve `FILTER('Product', ...)` frente a un slicer sobre la misma columna (§2).
- `%` en nombres de medida: prohibido en `dax-syntax-reference`, usado en ejemplos oficiales (§7).
- Booleanos de CALCULATETABLE: "una sola columna" frente a "igual que CALCULATE" (§2).
- Orden de evaluación entre filtros y modificadores de CALCULATE (§2).

Resuelto por los jueces: Variant es tipo de resultado, no de columna importada (§1.2); las fechas válidas son las posteriores al 1 de marzo de 1900; el 30 de diciembre de 1899 es
solo el origen del número de serie (`dax-overview`, `dax-syntax-reference`). UDF en GA (§8). Varios filtros de
CALCULATETABLE se combinan con AND (§2). `KEEP` de WINDOW no está documentado (§5).
- No leídas: ALLCROSSFILTERED, ALLNOBLANKROW, CURRENTGROUP, DISTINCT(tabla), la definición de calendarios para
  inteligencia de tiempo y "Understanding functions for Parent-Child Hierarchies in DAX".
