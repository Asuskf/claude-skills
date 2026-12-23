# Prácticas detalladas: Power Query

Leídas el 2026-12-02 en la documentación oficial de Power Query. Base de todas las URLs:
`https://learn.microsoft.com/en-us/power-query/` (en este archivo la fuente se cita con el resto de la ruta, p. ej.
`query-folding-basics`). Lo que la doc no dice o contradice va marcado **POR VERIFICAR**. Los ejemplos de M son
propios y cortos. La referencia de funciones M está en otro sitio (`/powerquery-m/`) y no se leyó.

## 1. Qué es y dónde corre

- Motor de preparación de datos con editor gráfico que escribe código M por ti. No guarda datos: el producto
  anfitrión decide dónde se cargan. (fuente: `power-query-what-is-power-query`)
- Dos experiencias:
  - **Desktop**: Excel y Power BI Desktop.
  - **Online**: dataflows de Power BI y Power Platform, Dataflow Gen2 de Fabric, Power Apps, Power Automate, Azure
    Data Factory.
  
  Comparten editor, pero conectores, autenticación y destinos cambian según el anfitrión. SSIS solo usa el motor M,
  sin editor. (fuente: `power-query-what-is-power-query`)
- Excel Online usa Power Query Online; la tabla de la página solo trae Excel para Windows y Mac, que son Desktop.
  (fuente: `power-query-what-is-power-query`)
- Solo en Online: indicadores de plegado, query plan, diagram view, cluster values, parámetros de lista, fuzzy
  grouping, Count distinct y Percentile en Group by, gestión de conexiones (preview) y Review script changes.
  (fuentes: `step-folding-indicators`, `query-plan`, `power-query-ui`, `power-query-query-parameters`, `group-by`,
  `manage-connections`, `review-script-changes`)
- En Desktop, el Navigator muestra como mucho 10.000 objetos; para ver más, "Transform Data" sobre el nodo raíz.
  (fuente: `get-data-experience`)

## 2. Buenas prácticas oficiales

(fuente de todo el apartado: `best-practices`)

1. **Conector específico** antes que uno genérico: p. ej. el de SQL Server pliega y ODBC genérico no tanto.
2. **Filtrar lo antes posible**: menos filas en cada paso y el filtro puede plegarse al origen.
3. **Operaciones caras al final** (ordenar lee todo el origen antes de devolver nada).
4. **Keep First Rows** mientras se desarrolla, y quitarlo antes de publicar.
5. **Tipos correctos**: sin tipo no aparecen los filtros y opciones de fecha o número.
6. **Perfilar** (Column quality, distribution, profile) para ver errores y vacíos.
7. **Documentar** pasos, consultas y grupos; partir consultas largas con *Extract Previous*.
8. **Parámetros** para valores que cambian (servidor, base) y **funciones** para transformaciones repetidas.
9. **Diseño que aguanta cambios**: quitar filas del final en vez de contar desde arriba, *Choose columns*,
   *Unpivot only selected columns*, quitar filas con error.

## 3. Conectar

- Más de 150 conectores integrados. Sin conector: interfaz genérica o conector propio; los de la comunidad no
  tienen soporte de Microsoft. (fuente: `connector-alternatives`)
- Interfaces genéricas: ODBC (DSN o cadena), OLE DB, OData (URL), REST por el conector Web, R Script (solo Power BI
  Desktop). (fuente: `connect-using-generic-interfaces`)
- Métodos de autenticación: Anonymous, API Key, Basic, Database, OAuth 2.0 (cuenta organizativa o Microsoft),
  Service Principal, Windows. (fuente: `get-data-experience`)
- Una conexión es tipo de origen + ruta + autenticación + gateway + nivel de privacidad; puede haber varias al mismo
  origen con credenciales distintas. (fuente: `connection-authentication-pqo`)
- Gestión de conexiones (preview, Online): desvincular no borra la conexión; **eliminarla en Global permissions
  borra todas las conexiones asociadas**. (fuente: `manage-connections`)

### 3.1 Transición de ODBC a ADBC (Power BI y Fabric)
- Afecta a Databricks, Azure Databricks, Dremio, BigQuery, Impala, Snowflake y Spark; Hive queda obsoleto.
  `Implementation="2.0"` elige ADBC y `"1.0"` ODBC; el valor explícito manda sobre el ajuste de tenant o workspace.
  (fuente: `transition-to-adbc`)
- Fechas planeadas (página del 2026-12-16): julio de 2026, ajuste de tenant, apagado por defecto; enero de 2027,
  empieza a encenderse por fases; inicio del T1 de 2027, empieza el retiro de ODBC en el servicio (seguir con ODBC
  exige gateway); fin del T2 de 2027, sin ODBC en Desktop ni en el gateway. Dataflows Gen1 no obedece el ajuste:
  `Implementation="2.0"` por consulta; además se migran solos desde enero de 2027. En Desktop no hay cambio por archivo: rehacer la consulta. (fuente:
  `transition-to-adbc`, 2026-12-22)

### 3.2 Conectores propios
- Cuándo: fuente nueva, marca propia sobre una existente, OAuth v2 para un SaaS, vista filtrada o DirectQuery sobre
  un driver ODBC. (fuente: `install-sdk`)
- Con qué: Power Query SDK para VS Code; el resultado es un `.mez`. Se distribuye a Power BI Desktop o al gateway.
  (fuente: `install-sdk`, `power-query-sdk-vs-code`)
- `TestConnection` hace falta para el refresco programado en el servicio; en OAuth hay que manejar `state`. El
  desarrollo de conectores no tiene soporte de Microsoft. (fuente: `custom-connector-development-faq`)

## 4. Plegado de consultas (query folding)

- **Total, parcial o nulo**: en el parcial el origen hace lo que puede traducir y el motor local el resto; en el
  nulo el origen solo entrega datos. CSV y Excel no pliegan: no tienen motor de consulta. (fuente:
  `query-folding-basics`)
- En el ejemplo oficial (3,6 millones de filas, dataflow sobre Synapse): sin plegado 361 s, parcial 184 s, total
  31 s. Es un caso, no una regla. (fuente: `query-folding-examples`)
- En SQL Server pliegan elegir columnas, ordenar y *Keep top rows* (TOP). *Keep bottom rows* no pliega: T-SQL no
  tiene BOTTOM. Ordenar y quedarse con las de abajo deja todo sin plegar; invertir el orden y quedarse con las de
  arriba sí pliega. (fuente: `query-folding-examples`)
- Un paso que no pliega (p. ej. *Capitalize each word*, `Text.Proper`, que nunca pliega) impide plegar los pasos que
  dependen de él. El estado no es secuencial: en casos poco comunes, quitar esa columna recupera el plegado.
  (fuente: `step-folding-indicators`)
- *Perform expensive operations last* (`best-practices`) busca que la vista previa sea rápida; no significa que
  ordenar rompa el plegado. En los ejemplos sobre orígenes SQL (Azure Synapse, Azure SQL) ordenar pliega; ponerlo
  antes de *Keep top rows* es deducción propia: después devolvería otras filas. (fuente: `best-practices`,
  `query-folding-examples`, `query-plan`)
- El motor puede reordenar pasos para plegar más; el query plan muestra el resultado optimizado. (fuente:
  `query-plan`)
- No hay lista oficial de qué transformación pliega en cada conector: comprobarlo siempre.

### 4.1 Cómo comprobarlo
| Herramienta | Dónde | Qué dice |
|---|---|---|
| Indicadores de paso | Solo Online | *Folding*, *Not folding*, *Might fold* (se decide al ejecutar; típico de ODBC/OData), *Opaque*, *Unknown*. No son secuenciales: pliega todo hasta el último indicador de plegado |
| Query plan | Solo Online, clic derecho en el paso | Nodos *remote* o `Value.NativeQuery` = plegado; *Full scan* y *Streaming* = local; *View details* muestra el SQL |
| View Native Query | Desktop y Online, según conector | Si está deshabilitado en un paso de un origen que suele permitirlo, ese paso rompió el plegado |
| Query Diagnostics | Desktop | La consulta exacta enviada al origen (ver §5) |
| Traza del servidor | Origen | p. ej. SQL Server Profiler |

(fuentes: `step-folding-indicators`, `query-plan`, `query-folding-examples`, `query-diagnostics-folding`)

### 4.2 Consultas nativas
- `Value.NativeQuery(Origen, "SELECT ...", null, [EnableFolding = true])` deja que los pasos siguientes plieguen
  como subconsulta. Conectores que lo admiten: Amazon Redshift, Dataverse (con enhanced compute), Google BigQuery,
  PostgreSQL, SAP HANA, Snowflake y SQL Server. (fuente: `native-query-folding`)
- Escrita en el diálogo del conector no pide aprobación; escrita en la fórmula o el editor avanzado pide aprobación
  por cada texto distinto. Power Query no garantiza que no tenga efectos y no admite DDL. (fuente:
  `native-database-query`)
- Mantener la aprobación de consultas nativas: pueden modificar o borrar registros. No armar M concatenando texto
  de parámetros. (fuente: `security-best-practices-power-query`)

## 5. Rendimiento y diagnóstico

- **Varias ejecuciones de la misma consulta**: cada consulta que referencia otra se evalúa con sus dependencias. En
  Desktop comparten caché; en la nube cada una tiene la suya. Otras causas: metadatos, paginación, el firewall de
  privacidad, la vista previa en segundo plano (1.000 filas por paso) y el perfilado. (fuente: `multiple-queries`)
- `Table.Buffer` fuerza leer todos los datos, puede agotar la memoria (el ejemplo de error de memoria lo usa) e impide
  plegar los pasos siguientes; si solo se busca eso, usar `Table.StopFolding`. Para diagnosticar se pueden apagar el
  firewall y el análisis en segundo plano. (fuente: https://learn.microsoft.com/en-us/powerquery-m/table-buffer,
  2026-12-22; `multiple-queries`, `data-privacy-firewall`, `common-issues`)
- **Expandir una columna relacionada que llega como registro** (el caso de la doc: listas relacionadas de
  SharePoint en Power BI) hace una llamada por fila. Mejor cargar la tabla relacionada aparte, *Merge Queries as New*
  con left outer y expandir: en el ejemplo pasa a dos llamadas, sin contar la de metadatos. (fuente:
  `optimize-expanding-table-columns`)
- **Query Diagnostics** (pestaña Tools): *Start/Stop Diagnostics* o *Diagnose Step*. Sin *Stop* se pierden las
  trazas. Para el refresco completo usar *Apply*, no *Close and Apply*. Leer *Exclusive duration*, filtrar por Id
  (los % suman 100 solo dentro de un Id) y seguir *Path*. (fuentes: `query-diagnostics`, `record-query-diagnostics`,
  `read-query-diagnostics`)
- Lo que no mide bien: no todos los conectores dan *Data source query* ni *Row count*; muchos ODBC no registran la
  consulta exacta; hay evaluaciones que el usuario no disparó; los contadores muestrean cada medio segundo.
  (fuente: `query-diagnostics`)
- Dejarlo apagado fuera del diagnóstico: guarda nombres de consultas, rutas y valores de parámetros. (fuente:
  `security-best-practices-power-query`)

## 6. Tipos, errores, funciones y parámetros

### 6.1 Tipos
- En Excel, CSV y texto se detecta el tipo mirando **las primeras 200 filas**; se añaden *Promote headers* y
  *Changed type*. Fijar el tipo a mano en orígenes sin esquema y no dejar columnas *Any* en la salida. (fuente:
  `data-types`, `common-issues`)
- Convertir texto a fecha depende de la configuración regional: usar *Change type > Using locale*. El locale del
  archivo está en Options > Regional settings (Desktop) o Project options (Online). (fuente: `data-types`)
- Decimal number ≈ 15 dígitos; Fixed decimal tiene 4 decimales; Date/Time admite años de 1900 a 9999. (fuente:
  `data-types`)
- En Desktop, *Custom column* no deja elegir tipo: fijarlo en un paso después. (fuente: `add-custom-column`)

### 6.2 Errores
- **De paso**: impiden cargar la consulta (p. ej. renombrar una columna que ya no existe da `Expression.Error`).
  **De celda**: muestran *Error* y la carga sigue. Se tratan con *Replace errors*, *Remove errors* o *Keep errors*.
  (fuente: `dealing-with-errors`)
- "We cannot return a value of type..." aparece con una columna *Any* que tiene tablas, registros o listas
  (quitarla, tiparla o expandirla antes) y también por el búfer del firewall. (fuente: `dealing-with-errors`)
- `try` devuelve un registro con `HasError`, `Value` y `Error` (`Reason`, `Message`, `Detail`). (fuente:
  `error-handling`)
  ```m
  // Alternativa ante error
  try [Standard Rate] otherwise [Special Rate]
  // Igual, con catch (desde mayo de 2022)
  try [Standard Rate] catch () => [Special Rate]
  ```

### 6.3 Funciones y parámetros
- Función: consulta en blanco con `let ... in` en el editor avanzado, o clic derecho en una consulta > *Create
  Function*. Se invoca con *Invoke Custom Function*. Si luego se le añade un parámetro, el paso de invocación falla
  hasta darle el argumento. (fuente: `custom-function`)
- En *Combine files*, la consulta *Transform Sample file* y la función generada quedan vinculadas: se edita la
  consulta de ejemplo, no la función. (fuente: `custom-function`, `combine-files-overview`)
- Parámetros: *Manage Parameters* con nombre, descripción, obligatorio, **tipo** (fijarlo) y valores sugeridos (any,
  lista o consulta). Sirven como argumento de un paso (activar *Always allow*) o de una función. Los parámetros de
  lista (In / Not in) son solo Online. (fuente: `power-query-query-parameters`)

## 7. Combinar y transformar

- **Merge**: la tabla izquierda es la primera elegida. Joins: left outer, right outer, full outer, inner, left anti,
  right anti. Las columnas de unión deben ser del mismo tipo; con varias, en el mismo orden. (fuente:
  `merge-queries-overview`)
- **Fuzzy merge**: solo texto, algoritmo de Jaccard; umbral 0,80 por defecto; opciones para ignorar mayúsculas,
  combinar partes, ver la similitud, número de coincidencias y tabla de transformación (`From`, `To`), con la que
  la similitud máxima es 0,95. (fuentes: `merge-queries-fuzzy-match`, `fuzzy-matching`)
- **Append**: alinea por **nombre** de columna, no por posición; las que faltan quedan null. (fuente:
  `append-queries`)
- **Combine files**: genera la consulta de ejemplo, una función y un grupo de ayuda; un *Change type* añadido al
  final puede dar error de paso si los archivos cambian. Opción *Skip files with errors*. (fuente:
  `combine-files-overview`)
- **Unpivot**: *Unpivot columns* y *Unpivot other columns* incluyen columnas nuevas tras refrescar; *Unpivot only
  selected columns* no (útil cuando solo un subconjunto fijo debe despivotarse). Genera *Attribute* y *Value*.
  (fuente: `unpivot-column`, `best-practices`)
- **Pivot**: agregación por defecto Sum; con *Don't aggregate* y combinaciones repetidas da "too many elements in
  the enumeration". (fuente: `pivot-columns`)
- **Quitar duplicados**: distingue mayúsculas (normalizar antes); no garantiza conservar la primera fila. (fuente:
  `working-with-duplicates`)
- **Orden no garantizado** después de `Table.Group`, `Table.NestedJoin` o `Table.Distinct`: ordenar después.
  (fuente: `common-issues`)
- **Índice** desde 0 con incremento 1 (configurable). **Columna desde ejemplos** solo mira las primeras 100 filas
  de la vista previa. **Perfilado** usa las primeras 1.000 filas salvo que se elija "entire data set". (fuentes:
  `add-index-column`, `column-from-example`, `data-profiling-tools`)

## 8. Privacidad, firewall y seguridad

- **Niveles**:
  - *None*: sin restricción; solo para desarrollo controlado.
  - *Private*: no se pliega con ninguna otra fuente.
  - *Organizational*: se pliega con Private y Organizational, no con Public.
  - *Public*: se pliega con cualquiera.
  
  Al combinar niveles incompatibles, Power Query bloquea o almacena en memoria. (fuente: `privacy-levels`)
- En Online las conexiones nuevas empiezan con privacidad *None*. En los dataflows de Power Platform no hay
  niveles de privacidad. (fuentes: `connection-authentication-pqo`, `data-privacy-firewall`)
- **Firewall**: parte las consultas en particiones. Una partición accede a fuentes compatibles **o** referencia otras
  particiones, no ambas. Por eso aparecen los errores `Formula.Firewall` "references other queries or steps" y
  "privacy levels which cannot be used together". La regla es por partición (otra consulta o paso). Algunos
  productos ya relajan esta restricción. Arreglo sin
  apagar el firewall: juntar en una sola consulta los pasos que acceden al origen y los que combinan. (fuente:
  `data-privacy-firewall`)
- **Ignorar niveles** (*Fast Combine*) puede exponer datos confidenciales y no aplica a los modelos publicados en el
  servicio. (fuente: `privacy-levels`)
- **Credenciales**: se cifran y se guardan aparte del modelo; nunca viajan al copiar una consulta ni en una
  plantilla `.pqt`. En Desktop se gestionan en *Data source settings*; la credencial vale para la ruta y sus
  subrutas. (fuentes: `security-best-practices-power-query`, `share-query`, `power-query-template`,
  `connector-authentication`)
- **Seguridad**: mantener el bloqueo de conectores no certificados y la aprobación de consultas nativas, cifrar
  conexiones y no concatenar texto de parámetros en M. R y Python corren con los permisos del usuario. (fuente:
  `security-best-practices-power-query`)
- **Exfiltración en dataflows**: el motor en la nube tiene salida libre a internet y no pasa por el DLP de la
  empresa. Vías de exfiltración: `Web.Contents` con datos sensibles, cruces entre fuentes y destinos. Mitigación:
  aislamiento de red con gateway; las políticas de Entra por ubicación no bastan. Un tenant puede prohibir la
  evaluación en la nube. (fuente: `dataflows/data-exfiltration-best-practices`)
- Entra ID por Web u OData solo funciona si el servicio responde 401 con `WWW-Authenticate` y el recurso coincide
  con el dominio. Desktop usa WebView2 para OAuth desde octubre de 2021. (fuentes: `connector-authentication`,
  `oauth-edge-chromium`)

## 9. Dataflows

### 9.1 Tipos
- El destino define el tipo:
  - **estándar**: carga en Dataverse; solo se crea en Power Apps;
  - **analítico**: carga en un Data Lake; los de Power BI siempre son analíticos.
  
  Solo los analíticos tienen computed tables y funciones de IA. (fuente:
  `dataflows/understanding-differences-between-analytical-standard-dataflows`)
- Estándar V1 se retiró el 31 de mayo de 2025; V2 admite incremental y reintenta cada registro hasta 3 veces ante
  límites de Dataverse. (fuente: igual)
- Gen1 está en estado legado: con Premium y acceso a Fabric se recomienda Dataflow Gen2; Pro y PPU siguen en Gen1.
  (fuente: `dataflows/overview-dataflows-across-power-platform-dynamics-365`) Los costos de Gen2 están en la skill
  `msft-fabric`.
- *Bring your own lake* para analíticos de Power Platform: desde el 31 de octubre de 2026 no se pueden crear nuevos;
  los existentes **dejan de publicarse y refrescarse el 10 de abril de 2027**: migrarlos antes a almacenamiento
  administrado, Dataverse o Dataflow Gen2. El almacenamiento no se puede cambiar en un dataflow existente: exportar la
  plantilla y recrearlo. Borrar el dataflow original borra también su carpeta CDM.
  (fuente: `dataflows/connect-azure-data-lake-storage-for-dataflow`, 2026-12-22; `dataflows/create-use`, `dataflows/understanding-differences-between-analytical-standard-dataflows`) Las
  linked tables referenciadas: creación deshabilitada desde el 1 de septiembre de 2026 y dejan de funcionar el 31 de
  octubre de 2026. (fuente: `dataflows/linked-tables`)

### 9.2 Licencias
| Función | Power BI | Power Apps |
|---|---|---|
| Crear | Pro (sin linked, computed, IA ni DirectQuery; 10 GB) | Power Apps Premium o planes heredados |
| Computed tables | Solo Premium | Con dataflows analíticos |
| Linked tables | Solo Premium | Referenciadas retiradas desde el 31 de octubre de 2026 |
| Refresco incremental | Solo Premium | Analíticos con destino ADLS (lago administrado o BYOL existente) y también estándar V2; el plan difiere entre páginas: per-app o per-user, "Per user Plan" o "Plan2" (= Per App P2 heredado) (**POR VERIFICAR**) |
| Enhanced compute engine y DirectQuery | Capacidad P1/A3 o mayor | — |

(fuente: `dataflows/what-licenses-do-you-need-in-order-to-use-dataflows`, `dataflows/incremental-refresh`,
`dataflows/create-use`)
- Power Apps: hasta 48 refrescos cada 24 h, 4 h por consulta o partición, 4 en paralelo. (fuente: licencias)
- Duración: `create-use` da hasta 2 h por tabla (Power Apps y Power BI); la página de licencias, para Power Apps,
  24 h por refresco y 4 h por consulta o partición. Respetar el menor que aplique.

### 9.3 Refresco incremental
- Requiere una columna DateTime para filtrar, **inmutable**: si cambia, aparecen duplicados. Se configura por tabla:
  histórico a guardar, periodo a refrescar, *Detect data changes* (mejor con poca cardinalidad) y *Only refresh
  complete periods*. (fuente: `dataflows/incremental-refresh`)
- Hasta 50 particiones por consulta y 150 por dataflow; si se pasa, no deja publicar. (fuente: `dataflows/create-use`)
- Un cambio de esquema provoca refresco completo y puede perder el histórico que el origen ya no tiene; pasar a
  refresco completo sobrescribe lo acumulado. (fuente: `dataflows/incremental-refresh`)

### 9.4 Buenas prácticas
- Separar **staging** (extraer tal cual) de **transformación**: menos lecturas al origen y menos carga en el
  gateway. Separar orígenes on-premises de los de nube y agrupar por cadencia de refresco. (fuentes:
  `dataflows/best-practices-developing-complex-dataflows`, `dataflows/best-practices-for-dimensional-model-using-dataflows`)
- Computed tables para transformaciones comunes; con enhanced compute engine, hacer primero joins y filtros.
  Desactivar *Enable load* en consultas intermedias. (fuente: `dataflows/best-practices-developing-complex-dataflows`)
- Reutilizar con workspaces separados, permiso de lectura para consumir y endorsement (promoted, certified).
  (fuente: `dataflows/best-practices-reusing-dataflows`)
- Modelo dimensional: claves únicas (*Mark as key*), estrella, incremental en hechos grandes. (fuente:
  `dataflows/best-practices-for-dimensional-model-using-dataflows`)
- La capacidad en la misma región que el tenant. (fuente: `dataflows/best-practices-developing-complex-dataflows`)

### 9.5 Gateway y errores frecuentes
- Solo gateways empresariales, no personales; un gateway por dataflow; solo las 6 últimas versiones tienen
  soporte. Crear orígenes en el gateway: la página pide "Connection creator" en Power BI y más abajo dice que solo
  los Admins (**POR VERIFICAR**); en Power Apps el admin heredado por un grupo no basta. Quien solo puede usarlo
  usa las conexiones existentes. (fuente: `dataflows/using-dataflows-with-on-premises-data`)
- No se pueden crear en *My workspace*; hace falta rol Admin, Member o Contributor y la opción de tenant activada.
  Un nombre borrado tarda hasta 48 h en liberarse. (fuente: `dataflows/troubleshooting-dataflows-issues-creating-dataflow`)
- "The module named 'xyz' has been disabled" (`Web.Page`, `Web.BrowserContents`): requieren gateway. (fuente:
  `dataflows/troubleshooting-dataflow-issues-connection-to-the-data-source`)

## 10. Límites de Power Query Online

| Qué | Valor |
|---|---|
| Edición | 1.000 evaluaciones por hora; 10 min por consulta |
| Refresco Dataflow Gen2 | 5.000 evaluaciones por hora; 100 h al día |
| Refresco Power BI Premium Gen1 | 1.000 por hora; 100 h al día; 20 en paralelo |
| Power Automate | 500 por hora; 2 h al día; 5 en paralelo |
| Tablas por dataflow | 50 |
| Dataflows por workspace | Se sugiere no pasar de 100 |
| Memoria del contenedor | 1 GB working set, 6 GB commit (no ampliable) |
| Script mashup | 512 KB |

(fuente: `power-query-online-limits`)

## 11. Problemas comunes

| Síntoma | Causa y arreglo | Fuente |
|---|---|---|
| Tipos mal detectados | Solo mira 200 filas: fijar el tipo | `common-issues` |
| Orden perdido tras agrupar o unir | No se garantiza: ordenar después | `common-issues` |
| "An existing connection was forcibly closed" | Red o timeout: paginar en el origen | `common-issues` |
| "The key didn't match any rows in the table" | Tabla renombrada, permisos o credenciales mezcladas | `common-issues` |
| `Formula.Firewall` | Partición que mezcla acceso y referencias: reestructurar (§8) | `data-privacy-firewall` |
| Consulta lenta que se ejecuta varias veces | Referencias, vista previa, firewall (§5) | `multiple-queries` |
| "too many elements in the enumeration" | Pivot sin agregación con duplicados | `pivot-columns` |
| No se puede cancelar un refresco de dataflow | Esperar a que termine | `common-issues` |
| Private endpoint en Storage | Online no llega sin gateway | `common-issues` |

## 12. Huecos (POR VERIFICAR)

- Plan de Power Apps para refresco incremental: tres páginas dicen tres cosas (§9.2).
- Permiso para crear orígenes en el gateway: creador de conexiones o admin (§9.5).
- No se leyeron: la referencia de funciones M (`/powerquery-m/`, salvo `Table.Buffer`), la referencia de cada conector, el SDK en detalle
  y la página de particiones del firewall de Power BI.
