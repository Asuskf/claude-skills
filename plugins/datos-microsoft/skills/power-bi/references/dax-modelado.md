# DAX y modelado avanzado: Power BI

Cada práctica: regla, porqué, cómo aplicaría y fuente. Leídas el 2026-11-26. "Aplica cuando…" ilustra la práctica
con un modelo de ventas multi-tenant de referencia:

- Hechos: `Ventas` (una fila por línea de pedido; columnas `PedidoId`, `Linea`, `Cantidad`, `Importe`).
- Dimensiones: `Tenant` (clave `TenantId` = claim de tenant del proveedor de identidad, p. ej.
  `custom:tenant_id` de Cognito), `Producto`, `Cliente` (solo ID y atributos no personales, sin nombre ni correo),
  `Tienda`, `Fecha` (una tabla por rol: `Fecha Pedido`, `Fecha Envio`).

Lo de modos de almacenamiento (Import, DirectQuery, Dual, Direct Lake) sigue en `practicas.md` sección A.

## M. Modelo

### M1. Esquema estrella y medidas explícitas (movida desde practicas.md A4)
- Regla: dimensiones con clave única (lado "uno") y hechos al mismo grano (lado "muchos"). Una tabla de fecha por
  rol. Puente para muchos-a-muchos. Medidas DAX explícitas.
- Porqué: Power BI genera una consulta por visual; dimensiones filtran, hechos resumen. El tipo de tabla no es una
  propiedad: lo decide la cardinalidad de la relación. Las medidas explícitas son las que ven los clientes MDX
  (Analyze in Excel, paginados con el diseñador MDX) y controlan la agregación. Snowflake alarga las cadenas de filtro
  y las jerarquías no cruzan tablas: mejor desnormalizar la dimensión.
- Aplica cuando se parte de tablas operacionales: hechos = `Ventas` al grano de línea de pedido; dimensiones =
  tenant, producto, cliente (por ID), tienda, fecha. Sin clave única en el origen, crear una sustituta (índice en Power Query) antes de relacionar.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/star-schema

### M2. Modelos compuestos con cuidado (movida desde practicas.md A5)
- Regla: avisar antes de mezclar orígenes; no abrir .pbix de origen no confiable con modelos compuestos.
- Porqué: una consulta a un origen puede llevar valores de otro (quien vea la traza del origen los ve). Un visor
  puede consultar cualquier tabla no protegida por RLS de un modelo encadenado. Los calculation groups sobre fuentes
  remotas de un modelo compuesto no están soportados.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-composite-models ·
  https://learn.microsoft.com/en-us/power-bi/transform-model/calculation-groups

### M3. Reducir el modelo (movida desde practicas.md A6)
- Regla: quitar columnas y filas sin uso, resumir, desactivar Auto date/time, columnas en Power Query o en origen y
  no en DAX, desactivar carga de consultas auxiliares.
- Porqué: VertiPaq comprime hasta unas 10 veces, pero la capacidad compartida limita a 1 GB por modelo. Las columnas
  calculadas en DAX comprimen peor y se evalúan después de cargar todas las tablas de Power Query.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/import-modeling-data-reduction ·
  https://learn.microsoft.com/en-us/training/modules/optimize-semantic-model-performance/3-optimize-dax

### M4. Agregaciones para hechos grandes en DirectQuery (movida desde practicas.md A7)
- Regla: tabla resumen en Import sobre detalle en DirectQuery; el filtro RLS debe cubrir ambas tablas.
- Porqué: se ignoran agregaciones Import si el origen usa SSO; no admite parámetros M dinámicos.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/aggregations-advanced

### M5. Relaciones: activas, una dirección, tipos iguales
- Regla: preferir relaciones uno-a-muchos activas y de una sola dirección. Columnas del mismo tipo; si una DateTime
  trae hora, quitarla en Power Query. El lado "uno" sin duplicados.
- Porqué: con duplicados en el lado "uno" el refresco completo falla. Relaciones *regular* (1:* en el mismo grupo de
  origen) agregan un miembro BLANK cuando falta el valor; *limited* (*:* o entre grupos de origen) usan INNER JOIN y
  las filas sin pareja desaparecen, y RELATED no lee el lado uno. Rendimiento de mejor a peor: 1:* intra-grupo, *:*
  con puente, *:* directo, entre grupos de origen.
- Aplica cuando la clave viene de un claim: `TenantId` texto en los dos lados (los claims de Cognito son string).
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand

### M6. RLS solo viaja por relaciones activas
- Regla: la tabla donde se define el rol (p. ej. `Tenant`) debe llegar a cada hecho por relaciones **activas**.
- Porqué: los filtros de RLS no se propagan por relaciones inactivas, ni siquiera con `USERELATIONSHIP`.
- Aplica cuando hay RLS por tenant: si `Ventas` llega a `Tenant` solo por una relación inactiva, la RLS no filtra
  ese hecho y un tenant vería las ventas de otro. Probar con "View as role" cada hecho.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/relationships-active-inactive

### M7. Role-playing: una tabla por rol
- Regla: una tabla de fecha por rol (`Fecha Pedido`, `Fecha Envio`) con su relación activa; columnas
  renombradas por rol y descripción de tabla. Inactiva + `USERELATIONSHIP` solo si pocas medidas usan el rol alterno.
- Porqué: con inactivas hay que duplicar medidas por rol y no se puede filtrar por ambos roles a la vez. Clonar en
  DAX (`Fecha Envio = 'Fecha'`) copia columnas, no formatos, descripciones ni jerarquías.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/relationships-active-inactive ·
  https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables

### M8. Muchos-a-muchos con tabla puente y bidireccional mínima
- Regla: para *:* entre dimensiones, tabla puente oculta con dos relaciones 1:*; una sola relación bidireccional
  (la del puente). Para análisis dimensión-a-dimensión puntual, `CROSSFILTER(..., BOTH)` dentro de la medida.
- Porqué: las bidireccionales cuestan rendimiento y confunden; sin la del puente, los totales salen repetidos.
  Para slicers "con datos", mejor un filtro de visual con una medida "is not blank" que una bidireccional. No
  relacionar hechos con hechos: usar dimensiones comunes.
- Aplica cuando un producto pertenece a varias promociones o categorías a la vez: puente `ProductoPromocion`.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/relationships-many-to-many ·
  https://learn.microsoft.com/en-us/power-bi/guidance/relationships-bidirectional-filtering

### M9. Evitar 1:1
- Regla: fusionar en Power Query (left outer) las tablas 1:1 del mismo origen; reemplazar nulos por un token.
- Porqué: 1:1 siempre filtra en ambos sentidos, ensucia el panel de datos y rompe jerarquías (niveles de una misma
  tabla). Entre orígenes distintos se evalúa como *limited*: filas sin pareja desaparecen.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/relationships-one-to-one

### M10. Diagnóstico de relaciones
- Regla: ante resultados raros, recorrer el checklist: hay filas, existe la relación, cardinalidad, activa,
  dirección, columnas correctas, tipos compatibles, valores coincidentes.
- Porqué: "mismo valor en todos los grupos" = la relación no propaga; "BLANK inesperado" = valores del lado muchos
  sin pareja; "faltan datos" = relación *limited*.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/relationships-troubleshoot

### M11. Tabla de fechas propia
- Regla: una tabla de fechas única, sin BLANK, contigua y de años completos; marcarla como tabla de fechas si se usa
  time intelligence clásica o si la relación es por entero `yyyymmdd`. Desactivar Auto date/time.
- Porqué: Auto date/time crea tablas ocultas por columna e infla el modelo; no da una fecha única que filtre varios
  hechos. `CALENDARAUTO` crece solo al refrescar; `CALENDAR` para rango explícito. Al marcarla, lo que usaba la tabla
  automática deja de funcionar.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-date-tables ·
  https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables

### M12. Perspectivas no son seguridad
- Regla: usar perspectivas solo para acotar los campos de "Personalize visuals" a un subconjunto del modelo; nunca
  para ocultar datos (para eso, RLS u OLS).
- Porqué: la página dice que no son un mecanismo de seguridad y que heredan la del modelo. Exigen activar
  "Personalize visuals" en el informe y se crean en Desktop con TMDL view (`createOrReplace` + `perspective`, con
  `perspectiveTable`, `perspectiveColumn`, `perspectiveMeasure`, `perspectiveHierarchy` o `includeAll`); luego se
  eligen por página en Format > Personalize visual. Revisar que no estén en uso antes de borrarlas. Personalize
  visuals no va con Publish to web, no se exporta a PDF/PowerPoint y las exploraciones no persisten salvo en
  marcadores personales.
- Aplica cuando los lectores (p. ej. el `tenant_admin` de un informe embebido) pueden personalizar visuales: una
  perspectiva "Lector" sin columnas técnicas; el TMDL queda en el PBIP. Lo que no deba verse se protege con OLS. Razonamiento propio.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/power-bi-personalize-visuals

### M13. Jerarquías dentro de una dimensión
- Regla: jerarquías en cada dimensión (p. ej. `Producto`: categoría > subcategoría > producto; `Fecha`: año >
  trimestre > mes > día). En Model view: clic derecho sobre el nivel menos granular > Create hierarchy, niveles en Properties y Apply
  Level Changes. Ocultar las columnas clave (`...Id`) del panel de campos.
- Porqué: facilitan el drill y los slicers por niveles. Solo usan columnas de una tabla y no admiten medidas: por
  eso conviene desnormalizar la dimensión (M1; `RELATED` en columna calculada solo como último recurso). Tampoco son
  seguridad. Un padre-hijo (tabla que se referencia a sí misma) se aplana con
  `PATH`, `PATHITEM` y `PATHLENGTH` en columnas calculadas de niveles fijos.
- Aplica cuando las tiendas se organizan en regiones anidadas (región > zona > tienda): aplanar en la vista del
  origen o con `PATH`; con RLS por tenant, la jerarquía no cambia la seguridad.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-dimensional-model-report ·
  https://learn.microsoft.com/en-us/dax/understanding-functions-for-parent-child-hierarchies-in-dax ·
  https://learn.microsoft.com/en-us/analysis-services/tabular-models/hierarchies-ssas-tabular

## D. DAX

### D1. Contextos y transición de contexto
- Regla: medidas para agregaciones que responden a filtros; columnas calculadas solo si hace falta un valor por fila
  guardado. Entender que `CALCULATE` sin filtros convierte el contexto de fila en contexto de filtro, y que una medida
  usada en contexto de fila hace esa transición sola.
- Porqué: una medida se evalúa por celda del visual; una columna calculada se calcula al refrescar y ocupa memoria.
  En DirectQuery, `CALCULATE` no se admite en columnas calculadas ni en reglas RLS.
- Fuente: https://learn.microsoft.com/en-us/dax/dax-overview · https://learn.microsoft.com/en-us/dax/calculate-function-dax

### D2. Filtros de CALCULATE: booleanos antes que FILTER
- Regla: `CALCULATE([Total Ventas], 'Producto'[Categoria] = "Bebidas")`; `KEEPFILTERS` para no pisar el filtro del
  slicer. `FILTER` solo si hay que evaluar una medida, comparar columnas o usar OR complejo.
- Porqué: el filtro booleano usa el almacén en columnas; `FILTER` sobre una tabla grande itera fila a fila. Sin
  `KEEPFILTERS`, un filtro sobre una columna ya filtrada la sobrescribe. Un booleano no puede referir a columnas de
  varias tablas, ni a medidas, ni anidar `CALCULATE`.
- Fuente: https://learn.microsoft.com/en-us/dax/best-practices/dax-avoid-avoid-filter-as-filter-argument ·
  https://learn.microsoft.com/en-us/dax/calculate-function-dax

### D3. Variables
- Regla: `VAR ... RETURN` para toda subexpresión repetida; para depurar, devolver la variable.
- Porqué: se evalúa una vez (el ejemplo oficial baja el tiempo a casi la mitad) y fuera de los filtros del RETURN, lo
  que reemplaza a `EARLIER`. Nombre sin espacios ni delimitadores, no igual a una tabla.
- Fuente: https://learn.microsoft.com/en-us/dax/best-practices/dax-variables · https://learn.microsoft.com/en-us/dax/var-dax

### D4. Funciones preferidas
- Regla: `COUNTROWS(T)` en vez de `COUNT(col)`; `SELECTEDVALUE(col, alterno)` en vez de `IF(HASONEVALUE(...),
  VALUES(...))`; `DIVIDE(a, b)` cuando el denominador puede ser 0 o BLANK (operador `/` solo con constante).
- Porqué: más eficientes y claras; `COUNT` ignora BLANK solo de esa columna.
- Fuente: https://learn.microsoft.com/en-us/dax/best-practices/dax-countrows ·
  https://learn.microsoft.com/en-us/dax/best-practices/dax-selectedvalue ·
  https://learn.microsoft.com/en-us/dax/best-practices/dax-divide-function-operator

### D5. No convertir BLANK en 0 ni atrapar errores
- Regla: las medidas devuelven BLANK si no hay valor (`DIVIDE([a], [b])` sin alterno); nada de `IF(ISBLANK(...), 0)`
  ni `IFERROR`/`ISERROR`.
- Porqué: el 0 vuelve densa una consulta dispersa (pide todas las combinaciones: más memoria, render lento). Las
  funciones de error aumentan los escaneos del storage engine. Mejor limpiar en Power Query o desactivar "Is
  Nullable" para que el refresco falle si llega un BLANK indebido.
- Aplica cuando hay combinaciones sin datos: tiendas sin ventas en el periodo deben quedar en BLANK, no en 0 (un 0
  diría que vendieron nada, no que no hay dato).
- Fuente: https://learn.microsoft.com/en-us/dax/best-practices/dax-avoid-converting-blank ·
  https://learn.microsoft.com/en-us/dax/best-practices/dax-error-functions

### D6. Referencias
- Regla: columnas siempre calificadas (`Ventas[Importe]`), medidas nunca (`[Ticket Promedio]`).
- Porqué: se distinguen a simple vista y la medida sobrevive a un cambio de tabla de inicio.
- Fuente: https://learn.microsoft.com/en-us/dax/best-practices/dax-column-measure-references

### D7. Iteradores con medida del costo
- Regla: `SUMX`/`AVERAGEX` solo cuando la lógica es por fila y no hay agregación simple equivalente; materializar la
  columna en Power Query si el cálculo por fila es estático. `CALCULATE(COUNTROWS(T), filtro)` en vez de
  `COUNTROWS(FILTER(T, ...))`.
- Porqué: el costo escala con las filas: mil filas no importan, cien millones sí. Cada `CALCULATE` anidado es otra
  transición de contexto: partir medidas complejas en medidas pequeñas.
- Fuente: https://learn.microsoft.com/en-us/training/modules/optimize-semantic-model-performance/3-optimize-dax

### D8. Time intelligence
- Regla: tabla de fechas marcada para la clásica (`SAMEPERIODLASTYEAR`, `TOTALYTD`). La basada en calendarios
  (preview: activar "Enhanced DAX Time Intelligence") admite calendarios 445/454, semanas y fechas dispersas.
- Porqué: la clásica asume gregoriano, falla con huecos y no tiene semanas. Los calendarios no se crean en el
  servicio, no van con Auto date/time, conexión en vivo ni modelo compuesto, y con RLS sobre la tabla del calendario
  pueden dar resultados inesperados. No anidar funciones de calendario: usar `CALCULATETABLE`.
- Aplica cuando la RLS va en `Tenant` (no en `Fecha`): la clásica basta; evaluar la de calendarios solo si hace
  falta un calendario de retail 445/454 o semanas fiscales.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-time-intelligence

### D9. Calculation groups
- Regla: usarlos para variantes de tiempo (YTD, YoY%) sobre medidas existentes con `SELECTEDMEASURE()`; exigen
  "discourage implicit measures"; `precedence` si hay varios grupos; formato dinámico por ítem.
- Porqué: evitan multiplicar medidas. Al existir un grupo, todas las medidas pasan a tipo variant (rompe formatos
  dinámicos que reutilizan medidas); ítems matemáticos sobre medidas de texto fallan: proteger con
  `ISNUMERIC(SELECTEDMEASURE())`. No aplican a medidas implícitas ni a fuentes remotas en modelos compuestos.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/calculation-groups

### D10. Field parameters
- Regla: para que el lector cambie la medida o la dimensión de un visual desde un slicer (`Modeling > New
  parameter > Fields`). Medidas explícitas; editar el DAX con `NAMEOF`, máximo tres columnas por campo.
- Porqué: el lector no puede elegir "ninguno" (vacío = todos); sin Q&A ni visuales de IA; no sirven como campo de
  drillthrough o tooltip; no se crean en conexión en vivo sin modelo local.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/power-bi-field-parameters

### D11. Funciones definidas por el usuario (UDF)
- Regla: para lógica reutilizable con parámetros (p. ej. aplicar un descuento): `DEFINE FUNCTION Nombre = (p :
  TIPO) => cuerpo`, documentadas con `///`, guardadas desde DAX query view o TMDL view (`functions.tmdl` en PBIP).
  Nivel de compatibilidad 1702 o superior.
- Porqué: parámetros 0 a 256; modo `val` (se evalúa en el llamador) vs `expr` (diferido, hereda solo el filtro: el
  mismo código puede dar otro resultado). Sin recursión, sin sobrecarga, sin tipo de retorno explícito, no se ocultan
  ni van en carpetas. **OLS no se transfiere**: una UDF que llama a una medida protegida no queda protegida; no
  revelar objetos protegidos en su nombre ni en su descripción.
- Trampa: el ejemplo de conversión de moneda de la página está mal formado (código pegado en una línea): no copiarlo;
  partir del ejemplo simple `AddTax([Total Sales])` y validar en DAX query view.
- Estado: la página dice disponibilidad general desde la versión de junio de 2026 de Desktop y el servicio.
  **POR VERIFICAR** contra las notas de versión antes de depender de ello.
- Fuente: https://learn.microsoft.com/en-us/dax/best-practices/dax-user-defined-functions

## Q. DAX query view y optimización

### Q1. DAX query view para probar medidas antes de guardarlas
- Regla: escribir `DEFINE MEASURE ... EVALUATE SUMMARIZECOLUMNS(...)`, ejecutar, y solo cuando el resultado es el
  esperado usar CodeLens "Update model: Overwrite measure" o "Update model with changes". Formatear con
  Shift+Alt+F. Descripciones con `///` sobre la medida.
- Porqué: las medidas del `DEFINE` viven solo en la consulta hasta que se guardan; permite comparar versiones sin
  armar visuales. Las pestañas se guardan en el .pbix y, en PBIP, como `.dax` en `DAXQueries/` (útil en Git).
- Límites: 15 MB y 1 000 000 de valores por consulta (con 20 columnas, 50 000 filas); en la web, 99 999 filas,
  permiso de escritura sobre el modelo y el setting de workspace de edición de modelos en la web; en la web las
  consultas se descartan al cerrar. Más de 500 líneas: el editor se pone lento.
- Aplica cuando hay RLS: guardar en `DAXQueries/` consultas de validación de RLS por tenant (`EVALUATE` de la
  medida agrupada por `TenantId`) junto al PBIP.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view

### Q2. Optimizar con método
- Regla: (1) Performance Analyzer: ver si el tiempo es "DAX query", "Visual display" u "Other"; (2) copiar la
  consulta del visual y ejecutarla en DAX query view; (3) reescribir con variables, filtros booleanos, menos
  iteradores; (4) si el cálculo es estático, llevarlo a Power Query o a la vista de Aurora.
- Porqué: el DAX ineficiente es una de las causas más comunes de lentitud; Copilot y los agentes también consultan
  el modelo con DAX y heredan su latencia.
- Aplica cuando una medida itera el detalle: una vista en el origen con el importe ya calculado por línea de pedido
  (cantidad × precio − descuento) evita `SUMX` sobre filas crudas.
- Fuente: https://learn.microsoft.com/en-us/training/modules/optimize-semantic-model-performance/3-optimize-dax ·
  https://learn.microsoft.com/en-us/power-bi/create-reports/performance-analyzer

### Q3. Herramientas externas
- Regla: DAX Studio y Tabular Editor (open source) para trazas y edición avanzada; Bravo para tablas de fechas.
- Porqué: la documentación oficial las menciona; no son de Microsoft. Revisar su origen antes de instalarlas en un
  equipo con acceso a datos.
- Fuente: https://learn.microsoft.com/en-us/dax/dax-overview

## Sin cubrir (POR VERIFICAR)

- Mapa completo de funciones de time intelligence y de iteradores por separado.
- Detalle de server timings (storage engine vs formula engine) en documentación oficial: no se halló una página de
  learn.microsoft.com que lo explique; las herramientas externas lo muestran.
