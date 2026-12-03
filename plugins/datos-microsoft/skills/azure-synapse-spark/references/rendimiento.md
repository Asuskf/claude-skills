# Rendimiento de Spark en Synapse

Leído el 2026-11-26. Tamaños de nodo y precio: ver `azure-synapse`.

## R1. DataFrames sobre RDD
- Regla: DataFrames (Catalyst, codegen de etapa completa, poco GC). RDD solo si hace falta uno propio; Datasets
  pierden la optimización de etapa completa.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-performance

## R2. Formato y serialización
- Parquet con Snappy. Kryo viene activo desde el runtime 3.1; buffer con `spark.kryoserializer.buffer.max`.
- Fuente: misma.

## R3. Joins y sesgo
- SortMerge por defecto; broadcast para el lado pequeño (`broadcast(df)` o `spark.sql.autoBroadcastJoinThreshold`;
  el 1 GB del ejemplo no es un default). Join lento ≈ sesgo: salting. Empezar por los joins más selectivos.
  Bucketing para joins de tablas pre-particionadas.
- OOM: menos shuffle, `reduceByKey` sobre `groupByKey`.
- Agregaciones sobre string pueden caer a SortAggregate: castear (p. ej. a DOUBLE).
- Fuente: misma.

## R4. Tamaño de executor
- Empezar en ~30 GB por executor; heap < 32 GB para mantener el GC bajo 10 %. Con > 30 nodos, al menos el doble de
  tareas que cores; `spark.speculation` para stragglers.
- En `%%configure`, iguales driver y executor (ver `notebooks-librerias.md` A2).
- Fuente: misma.

## R5. Caché
- `cache()`/`persist()` solo si el dato se usa dos veces; la caché nativa no conserva el particionado.
- **Intelligent Cache**: caché en disco local de lecturas de ADLS Gen2 (Parquet, CSV, Delta). Apagada por defecto;
  slider en % del disco (empezar en 50 %); 20 % reservado a shuffle. Por sesión:
  `spark.synapse.vegas.useCache`. Cambiarla con sesión activa reinicia la sesión. No sirve si el archivo no cabe,
  con mucho shuffle o en pool 3.3. La página es de 2022; en Fabric viene activa: no extrapolar.
- Fuentes: misma · https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-intelligent-cache-concept

## R6. Autoscale (nodos)
- Escala nodos, no executors. 3 a 200 nodos. Mira métricas cada 30 s; sube si lo pendiente supera lo libre > 1 min,
  baja si es menor > 2 min; tarda 1-5 min. Sin cargo extra.
- Al bajar, los nodos pasan a decommissioning; `spark.yarn.executor.decommission.enabled` (true por defecto) en false
  para bajar menos agresivo.
- "Force new setting" / `-ForceApplySetting` corta todas las sesiones.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-autoscale

## R7. Dynamic allocation (executors) y reserva
- `%%configure -f` con `spark.dynamicAllocation.enabled`, `minExecutors`, `maxExecutors` (el código anula la UI).
- **Se reserva `maxExecutors`** por aplicación aunque use menos. Un job nuevo entra solo si queda capacidad sobre lo
  reservado; si no, se encola. Se factura lo usado, no lo reservado.
- Varios pools comparten los cores del workspace: con 0 disponibles sale `workspace capacity exceeded`.
- Regla: `maxExecutors` acotado por job; pools separados para desarrollo y producción.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/reservation-of-executors-in-dynamic-allocation

## R8. Elastic pool storage
- Vista previa: añade discos cuando el temporal de los workers se llena (evita "No space left on device" en shuffle).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-pool-configurations

## R9. Spark Advisor
- Consejos en la salida de cada celda: `randomSplit` inconsistente, hints desconocidos o en conflicto, OPTIMIZE y
  Z-order para Delta, reglas `spark.advise.divisionExprConvertRule.enable` y `spark.advise.nonEqJoinConvertRule.enable`.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/monitoring/apache-spark-advisor

## R10. AQE y shuffle partitions
- Las páginas de Synapse leídas no documentan defaults de AQE ni de `spark.sql.shuffle.partitions`: **POR VERIFICAR**.
  Las release notes del runtime 3.5 tampoco los resuelven (listan componentes y librerías, no defaults de
  configuración). Búsqueda repetida el 2026-11-27: solo aparecen Databricks (otra clave) y un Q&A no oficial.
- Regla: comprobar en la sesión con `spark.conf.get("spark.sql.adaptive.enabled")` y
  `spark.conf.get("spark.sql.shuffle.partitions")`, y fijarlos en `%%configure` (`conf`) si el job depende de ellos.
  No asumir valores de Databricks, Fabric ni de Spark OSS.
