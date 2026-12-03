# Delta Lake, lake database y metastore compartido

Leído el 2026-11-26.

## A. Versión de Delta por runtime

| Runtime | Delta Lake | Python | Estado | Fuente |
|---|---|---|---|---|
| 3.5 (Spark 3.5.5) | 3.2 (release notes: 3.2.1) | 3.11 (3.11.11) | GA (13 oct 2025), sin fin anunciado | apache-spark-35-runtime y release notes |
| 3.4 | 2.4.0 | 3.10 | Fin de soporte 31 mar 2026; desactivación por fases | apache-spark-34-runtime |

**Contradicciones resueltas (2026-11-26):**
- Python 3.10 vs 3.11 en 3.5: la tabla de componentes de la página del runtime dice **3.11**. El 3.10 está solo en la
  meta-descripción, que repite la del runtime 3.4. Se toma 3.11.
- Delta 3.0 vs 3.2 en 3.5: la página del runtime dice **3.2** (tabla y descripción coinciden). El 3.0 viene de otra
  página (Dataverse) y no manda sobre la del runtime.
- **Java 17 vs 11 (sin resolver):** la tabla de Learn dice Java 17; las release notes oficiales de 3.5 dicen
  **Java 11.0.33** (`Official-Spark3.5-Rel-2026-09-15`, `Candidate-Spark3.5-Rel-2026-10-13` y earlyaccess
  2026-11-09). Un jar compilado para 17 falla en una JVM 11: compilar Scala/Java con target Java 11 hasta aclararlo.
- Release notes y cambios mensuales: GitHub `microsoft/synapse-spark-runtime` (carpeta `Synapse/spark3.5`); de ahí
  salen Spark 3.5.5, Delta 3.2.1, Python 3.11.11, `hadoop-aws` 3.3.4 y `aws-java-sdk-bundle` 1.12.262. Las release
  notes listan componentes y librerías, no defaults de configuración (AQE, shuffle partitions).
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-35-runtime ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-34-runtime

## B. Operaciones básicas

- Escribir `format("delta").save(ruta)`; leer `load`; `DeltaTable.forPath` para `update`, `delete`, `merge`
  (`whenMatchedUpdate`, `whenNotMatchedInsert`); `history()`; time travel con `option("versionAsOf", n)`; streaming
  con `checkpointLocation`; `convertToDelta` / `CONVERT TO DELTA parquet.\`ruta\``.
- Tablas de catálogo: `saveAsTable` (managed) o `CREATE TABLE ... USING DELTA LOCATION` (external).
- Regla: rutas `abfss://` explícitas en producción (los ejemplos usan `/delta/...` sin decir dónde).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-delta-lake-overview (página
  de 2022; no trae versión por runtime ni OPTIMIZE).

## C. Mantenimiento: optimize write, OPTIMIZE, Z-order, VACUUM

### C1. Optimize write (documentado en Synapse)
- Qué: shuffle extra al escribir para generar archivos de 128 MB por defecto. Disponible en pools > 3.1. **Apagado
  por defecto** (en 3.3 venía activo para tablas particionadas).
- Activar: `spark.conf.set("spark.microsoft.delta.optimizeWrite.enabled", "true")` o propiedad de tabla
  `delta.autoOptimize.optimizeWrite = true`. Tamaño: `spark.microsoft.delta.optimizeWrite.binSize` (bytes).
- Cuándo: tablas particionadas con archivos < 128 MB, MERGE/UPDATE/DELETE en lotes pequeños, streaming append.
- Cuándo no: tablas sin particionar, latencia de escritura crítica, tablas grandes con OPTIMIZE programado.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/optimize-write-for-apache-spark

### C2. OPTIMIZE y Z-order
- No hay página de referencia de Synapse para `OPTIMIZE`. Evidencia oficial de que aplica: el Spark Advisor de
  Synapse recomienda `OPTIMIZE` con muchos archivos pequeños y `OPTIMIZE ... ZORDER BY` con filtros muy selectivos;
  la página de optimize write compara contra el comando OPTIMIZE.
- Referencia que da Synapse: el enlace "More details" del Advisor (`aka.ms/small-file-advise-delta`) lleva a la doc de
  Delta OSS (optimizaciones), coherente con Delta 3.2.1 del runtime. No se abrió (docs.delta.io no está en las
  fuentes del encargo).
- Sintaxis (de Delta; también en Fabric): `OPTIMIZE <tabla> [WHERE <predicado de partición>] ZORDER BY (c1, c2)`.
  La página de Fabric mezcla V-Order y opciones propias de Fabric: tomar solo la sintaxis.
- Regla: Z-order solo en columnas de filtro selectivo que no sean la de partición; programarlo en una SJD o notebook
  de mantenimiento, no en cada carga.
- V-Order, auto compaction, el mantenimiento por UI y la actividad de mantenimiento de pipelines son de Fabric: no
  extrapolar a Synapse (Synapse no tiene V-Order). Para el lado Fabric, ver `msft-fabric` (prácticas "V-Order" y
  "Mantenimiento de tablas Delta").
- Defaults al migrar: optimize write viene **apagado** en Synapse. La página comparativa (2026-02-13) dice que en
  Fabric viene activo, pero también dice V-Order activo, y la página de V-Order (2026-03-01) lo da apagado en
  workspaces nuevos. No fiarse de esa tabla para Fabric: comprobar con `spark.conf.get` en el destino.
  (fuentes: https://learn.microsoft.com/en-us/fabric/data-engineering/comparison-between-fabric-and-azure-synapse-spark ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/delta-optimization-and-v-order)
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/monitoring/apache-spark-advisor (principal) ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/table-compaction (solo sintaxis; Fabric)

### C3. VACUUM
- Synapse muestra `VACUUM delta.\`ruta\`` pero **no documenta la retención por defecto** (página de 2022, revisada
  de nuevo el 2026-11-27): **POR VERIFICAR** en Synapse. La página remite a la doc de Delta OSS, que no está en las
  fuentes del encargo.
- En Fabric (otro runtime): 7 días por defecto; portal y API rechazan menos de 7, salvo con
  `spark.databricks.delta.retentionDurationCheck.enabled=false`. Advierte que una retención menor rompe time travel y
  puede afectar a lectores o escritores concurrentes. Detalle en `msft-fabric` (práctica "Mantenimiento de tablas
  Delta").
- Regla en Synapse, sin depender del default:
  - Fijar la retención explícita en cada llamada (`VACUUM <tabla> RETAIN <n> HOURS`) según el time travel necesario.
  - Probar antes con `VACUUM <tabla> RETAIN <n> HOURS DRY RUN` (lista lo que borraría) y revisar `DESCRIBE HISTORY`.
    Es sintaxis de Delta Lake; Microsoft la documenta en Fabric, no en Synapse.
  - Leer la clave de chequeo con `spark.conf.get("spark.databricks.delta.retentionDurationCheck.enabled")` antes de
    asumir que se comporta como en Fabric. No desactivarla en el pool.
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-delta-lake-overview ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-table-maintenance (Fabric; 7 días y la clave) ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/delta-lake-table-maintenance (Fabric; DESCRIBE HISTORY) ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/delta-lake-vacuum (Fabric; RETAIN, DRY RUN, 168 h)

## D. Lake database y metastore compartido

### D1. Crear la lake database
- Desde Spark: `spark.sql("CREATE DATABASE <nombre>")` (la página usa .NET en el ejemplo; en PySpark es igual por
  `spark.sql`). Aparece en serverless como lake database tras "algún tiempo". La base `default` de Spark aparece como
  `default`.
- También con el database designer (plantillas; requiere Synapse Administrator o Contributor y publicar).
- **No** se crea desde serverless SQL; tampoco sus tablas. No puede haber lake database y SQL database con el mismo
  nombre.
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/metadata/database ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/database-designer/quick-start-create-lake-database

### D2. Tablas compartidas
- Se sincronizan tablas Spark en Parquet, CSV y Delta; otros formatos no. Managed y external aparecen en serverless
  como external tables del mismo nombre, en **minúsculas**, con credencial pass-through.
- Soporte: Parquet y CSV completos; **Delta en serverless en vista previa pública**. No disponibles en dedicated SQL
  pool.
- No se modifican desde serverless. Desde serverless solo: vistas, procedimientos e iTVF, usuarios Entra y
  `db_datareader`. Objetos SQL propios en un **esquema propio** (`dbo` reservado).
- Tipos: `string` → `varchar(max)` (o `varchar(n)`); `timestamp` → `datetime2`; `double` → `float`; array/map/struct
  → `varchar(max)` JSON. En tablas particionadas, varchar máx. 2048. Collation de base
  `Latin1_General_100_CI_AS_SC_UTF8`.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/metadata/table

### D3. Permisos
- No hay permisos sobre los objetos del metastore: se controla en el almacenamiento (RBAC, ABAC o ACL) y en SQL
  (SELECT). Leer: R en archivos y X en carpetas hasta la raíz. Crear o borrar: además W en la carpeta warehouse.
- El creador de una managed table es owner; el owner de la base, co-owner.
- Fuentes: páginas D1 y D2.
