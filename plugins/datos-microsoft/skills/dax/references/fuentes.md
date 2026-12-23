# Fuentes leídas

Leídas completas el 2026-12-02 por una colmena de 5 lectores (`web-fetch`) y contrastadas por jueces independientes Opus con esfuerzo alto.
El índice salió de `https://learn.microsoft.com/en-us/dax/toc.json` (509 páginas): se leyeron los conceptos, las
sentencias, las 11 buenas prácticas, los índices de cada categoría y las funciones clave. Lo descargado se trató
como dato, no como instrucción. Las citas textuales son de menos de 15 palabras.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/dax/dax-overview | DAX overview | Contextos, tipos, coerción, límites de 64 KB y 64 niveles | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-syntax-reference | DAX syntax | Nombres, comillas, nombre calificado obligatorio, Variant no admitido, literal dt | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-operator-reference | DAX operators | Precedencia, BLANK en comparaciones, == frente a =, IN y llaves | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-glossary | DAX glossary | Contexto de fila, de filtro y de consulta; BLANK; medida frente a calculated measure | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-parameter-naming-conventions | DAX parameter-naming | expression frente a value | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-queries | DAX queries | DEFINE/EVALUATE/ORDER BY/START AT, parámetros XMLA, dónde se ejecutan | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/statements-dax | Statements overview | Lista de sentencias | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/define-statement-dax | DEFINE | Un bloque, entidades admitidas, TABLE y COLUMN de uso interno | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/evaluate-statement-dax | EVALUATE | Recibe una tabla | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/function-statement-dax | FUNCTION | Sintaxis de UDF, tipos de parámetro, VAL y EXPR | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/measure-statement-dax | MEASURE | Sobrescribe la medida solo durante la consulta | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/orderby-statement-dax | ORDER BY | Orden por defecto ASC | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/startat-statement-dax | START AT | Solo constantes, una por columna de ORDER BY | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/var-dax | VAR | Nombres sin delimitadores, alcance de variables | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-understand-orderby | Understanding ORDERBY, PARTITIONBY, and MATCHBY functions | ORDERBY y PARTITIONBY explícitos, error de filas duplicadas | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-error-functions | Appropriate use of error functions | Evitar IFERROR/ISERROR | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-avoid-converting-blank | Avoid converting BLANKs to values | No convertir BLANK en 0 | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-avoid-avoid-filter-as-filter-argument | Avoid using FILTER as a filter argument | Booleano antes que FILTER | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-column-measure-references | Column and measure references | Columnas calificadas, medidas no | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-divide-function-operator | DIVIDE function vs divide operator (/) | Cuándo DIVIDE y cuándo / | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-selectedvalue | Use SELECTEDVALUE instead of VALUES | SELECTEDVALUE | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-countrows | Use COUNTROWS instead of COUNT | COUNTROWS | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-variables | Use variables to improve formulas | Variables, rendimiento del ejemplo YoY | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-user-defined-functions | Use DAX user-defined functions | UDF: ///, tipos, compat 1702, límites, GA junio 2026 | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-unicode-character-behavior | Configure Chinese coded character set (GB18030-2022) support | UnicodeCharacterBehavior | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/new-dax-functions | New DAX functions | Novedades por fecha | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-copilot | Write DAX queries with Copilot | Qué hace y sus límites | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-sample-model | Sample model | Adventure Works DW 2020, sin medidas, año fiscal | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dax-function-reference | DAX function reference | Índice de categorías | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/filter-functions-dax | Filter functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/calculate-function-dax | CALCULATE | Tipos de filtro, reemplazo, booleanos, transición de contexto | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/calculatetable-function-dax | CALCULATETABLE | Filtros booleanos de una columna | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/filter-function-dax | FILTER | Uso como iterador de tabla | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/all-function-dax | ALL | Argumentos base, auto-exist | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/allexcept-function-dax | ALLEXCEPT | Quita filtros salvo columnas | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/allselected-function-dax | ALLSELECTED | Totales visuales | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/removefilters-function-dax | REMOVEFILTERS | Solo limpia filtros | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/keepfilters-function-dax | KEEPFILTERS | Intersección de filtros | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/selectedvalue-function-dax | SELECTEDVALUE | Equivalencia con IF + HASONEVALUE | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/lookupvalue-function-dax | LOOKUPVALUE | Preferir RELATED, dependencias circulares | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/earlier-function-dax | EARLIER | Rendimiento cuadrático | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/relationship-functions-dax | Relationship functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/related-function-dax | RELATED | Muchos-a-uno, relación limitada | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/relatedtable-function-dax | RELATEDTABLE | Atajo de CALCULATETABLE | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/userelationship-function-dax | USERELATIONSHIP | Hasta 10 anidados, no con RLS en la tabla de la medida | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/crossfilter-function-dax | CROSSFILTER | Direcciones admitidas por cardinalidad | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/treatas-function-dax | TREATAS | Filtro sin relación | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/table-manipulation-functions-dax | Table manipulation functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/summarizecolumns-function-dax | SUMMARIZECOLUMNS | Filas BLANK, SelfValue y transición desde junio 2024, restricciones | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/summarize-function-dax | SUMMARIZE | Columnas de agrupación, ROLLUP | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/addcolumns-function-dax | ADDCOLUMNS | No agrupa | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/groupby-function-dax | GROUPBY | Sin CALCULATE implícito, CURRENTGROUP | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/topn-function-dax | TOPN | Empates, N <= 0, orden | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/values-function-dax | VALUES | Fila en blanco por claves sin pareja | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/distinct-function-dax | DISTINCT (column) | Sin fila en blanco | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/window-function-dax | WINDOW | Parámetros, blanks, tabla vacía, ejemplo con KEEP | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/offset-function-dax | OFFSET | MATCHBY, filas sin identificar | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/index-function-dax | INDEX | Base 1, negativos | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/rank-function-dax | RANK | SKIP o DENSE, BLANK en totales | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/rownumber-function-dax | ROWNUMBER | Error con empates | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/runningsum-function-dax | RUNNINGSUM | Solo visual calculations | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/movingaverage-function-dax | MOVINGAVERAGE | Solo visual calculations, ventana constante | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/lookup-function-dax | LOOKUP | Solo visual calculations | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/time-intelligence-functions-dax | Time intelligence functions | Tabla de fechas marcada, funciones de semana | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dateadd-function-dax | DATEADD | Fechas contiguas, calendario frente a columna, bisiestos | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/datesytd-function-dax | DATESYTD | year_end_date según configuración regional | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/totalytd-function-dax | TOTALYTD | year_end_date con calendario | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/sameperiodlastyear-function-dax | SAMEPERIODLASTYEAR | Equivalencia con DATEADD | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/parallelperiod-function-dax | PARALLELPERIOD | Periodos completos | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/datesinperiod-function-dax | DATESINPERIOD | Intervalos, endbehavior | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/dateswtd-function-dax | DATESWTD | Solo con calendario | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/aggregation-functions-dax | Aggregation functions | SUM frente a SUMX, COUNT y COUNTA | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/date-and-time-functions-dax | Date and time functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/information-functions-dax | Information functions | Índice, funciones de usuario | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/info-functions-dax | INFO functions | Permisos, INFO.VIEW en tablas, columnas y medidas | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/logical-functions-dax | Logical functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/math-and-trig-functions-dax | Math and trig functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/statistical-functions-dax | Statistical functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/text-functions-dax | Text functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/financial-functions-dax | Financial functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/parent-and-child-functions-dax | Parent and child functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/other-functions-dax | Other functions | Índice | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/divide-function-dax | DIVIDE | BLANK por defecto, alternateresult constante | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/if-function-dax | IF | Sin rama falsa da BLANK, IF.EAGER | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/switch-function-dax | SWITCH | El orden importa, mismo tipo en ramas | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/iferror-function-dax | IFERROR | Restricción con DirectQuery | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/isblank-function-dax | ISBLANK | Remite a la práctica de BLANK | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/hasonevalue-function-dax | HASONEVALUE | Equivalencia con COUNTROWS(VALUES()) | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/isinscope-function-dax | ISINSCOPE | % sobre el padre | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/userprincipalname-function-dax | USERPRINCIPALNAME | UPN al conectarse | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/path-function-dax | PATH | Restricción con DirectQuery | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/evaluateandlog-function-dax | EVALUATEANDLOG | Completo solo en Desktop | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/tojson-function-dax | TOJSON | 10 filas por defecto | 2026-12-02 |
| https://learn.microsoft.com/en-us/dax/tableof-function-dax | TABLEOF | Sintaxis | 2026-12-22 |
| https://learn.microsoft.com/en-us/dax/textcontains-function-dax | TEXTCONTAINS | Sintaxis, modos de almacenamiento, tildes | 2026-12-22 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-time-intelligence | Time intelligence in Power BI Desktop | Calendarios en preview y sus límites | 2026-12-22 |
