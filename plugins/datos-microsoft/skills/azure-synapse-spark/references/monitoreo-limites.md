# Monitoreo, límites y migración a Fabric

Leído el 2026-11-26; M4, M7 y M8 ampliados el 2026-11-27. Diagnostic settings del workspace: ver `azure-synapse`.

## M1. Monitor y Spark UI
- Monitor > Apache Spark applications: estado, duración, logs (Livy, Prelaunch, Driver) con descarga y filtro;
  apps en curso con Cancel y Spark UI; comparar dos apps. La página no da retención ni roles: **POR VERIFICAR**.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/monitoring/apache-spark-applications

## M2. History server extendido
- Pestañas Data, Graph y Diagnosis (skew de datos y de tiempo, uso de executors). Grafo hasta 500 etapas
  (`spark.ui.enhancement.maxGraphStages` para más, con riesgo de lentitud). 404 en apps largas:
  `spark.synapse.history.rpc.memoryNeeded` en el pool. RDD no aparece en Data.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-history-server

## M3. Log Analytics
- La ruta HTTP Data Collector API es **legacy** (se mantiene como referencia). Lo recomendado es **Log Ingestion API**:
  - Emitter `type: AzureLogIngestion`; `dceUri`, `logDcr`/`logStream`, `eventDcr`/`eventStream`,
    `metricDcr`/`metricStream`, `tenantId`, `clientId`. Solo DCR creados por el usuario para Log Ingestion.
  - DCE, DCR y Log Analytics en la **misma región**. Tabla custom "Direct Ingest" con el esquema JSON de ejemplo.
  - El service principal necesita **Monitoring Metrics Publisher** sobre cada DCR. Stream: `Custom-<tabla>`.
  - Autenticación excluyente: Opción 1 `secret` en **texto plano** (no usar); Opción 2 certificado en Key Vault
    (`certificate.keyVault` + `certificate.keyVault.certificateName`); Opción 3 = la 2 con
    `certificate.keyVault.linkedService` (la identidad del workspace lee el certificado; darle permiso de lectura de
    certificados). **Sacar el client secret de Key Vault no está soportado.** Regla: Opción 3.
  - La configuración va en una Apache Spark configuration asignada a notebooks/SJD o como default del workspace.
  - Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/data-collector-api-to-log-ingestion-api
- Legacy (solo si ya existe): `spark.synapse.logAnalytics.enabled`, `.workspaceId` y la clave **en Key Vault**
  (`spark.synapse.logAnalytics.keyVault.name` o `.keyVault.linkedServiceName`; en pipelines, la opción de linked
  service). Nunca la Opción 1 (`spark.synapse.logAnalytics.secret` literal).
- Tablas: `SparkListenerEvent_CL`, `SparkLoggingEvent_CL`, `SparkMetrics_CL`. Categorías `DriverLog`,
  `ExecutorLog`, `EventLog`, `Metrics`.
- Logs propios: Log4j (`LogManager.getLogger`) o `logging` de Python; incluir `pipelinejobid`/`activityrunid` como
  identificador de correlación y nunca datos personales.
- Con DEP (ambas rutas): managed private endpoint hacia AMPLS, aprobado en el portal; revisar los límites de AMPLS.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-azure-log-analytics

## M4. Diagnostic emitters a Storage (o Event Hubs)
- `spark.synapse.diagnostic.emitters`, `.type AzureStorage`, `.uri` en formato blob `https://` (no `abfss://`),
  `.auth` AccessKey o SAS. Secreto **solo** en Key Vault: `.secret.keyVault` + `.secretName` + `.linkedService`. El
  Step 2 del ejemplo oficial pone `.secret <storage-access-key>` literal: no copiarlo (ver
  `seguridad-datos-externos.md` S3b, ejemplo 5).
- Salida JSON Lines por `<workspace>.<pool>.<livyId>`. Filtros por evento, logger y métrica.
- Event Hubs: `.type AzureEventHub`; cadena de conexión con `EntityPath`, desde Key Vault (`.secret.keyVault` +
  `.secret.keyVault.secretName`; en pipelines, también `.linkedService`).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/azure-synapse-diagnostic-emitters-azure-storage ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/azure-synapse-diagnostic-emitters-azure-eventhub (2026-12-22)

## M5. Límites de concurrencia y API
- 50 jobs simultáneos y 200 en cola por pool; 250 activos por pool y 1 000 por workspace. Payload Livy 100 kB.
  Crear sesión y batch: 2/s por workspace; lecturas 200/s. 429: respetar `Retry-After`.
- Fuente: https://learn.microsoft.com/en-us/rest/api/synapse/concurrency-limits-spark-pools

## M6. Cuotas de vCores
- Workspace: cuota por defecto que depende del tipo de suscripción, repartida simétricamente entre usuario y data
  flows. Error `MAXIMUM_WORKSPACE_CAPACITY_EXCEEDED`. Aumento: solicitud de cuota en el portal, servicio "Azure
  Synapse Analytics", tipo "Apache Spark (vCore) per workspace". Cifra por defecto **POR VERIFICAR** (solo hay
  cifras en Q&A).
- Pool: es una cuota por usuario; al agotarla, "the pool is consuming yy vCores". Notebook sin capacidad = rechazo;
  batch = cola.
- Facturación por minuto desde que arranca la VM hasta que pasa a terminating; incluye el idle timeout.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-concepts

## M7. Tiempos
- Jobs batch y streaming: vida máxima 7 días. Apagado por defecto 5 min tras el último job.
- Auto-pause configurable, **mínimo 5 min** (resuelto 2026-11-27 con la página comparativa de Fabric; en Fabric es
  fijo de 2 min tras expirar la sesión).
- Timeout de sesión de notebook: se fija en Configure session; su default sigue **POR VERIFICAR** (la página de
  notebooks no lo da, revisada 2026-11-27). El "20 min" que circula es el default de **Fabric**, no de Synapse.
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-overview ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-pool-configurations ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/comparison-between-fabric-and-azure-synapse-spark

## M8. Migración de notebooks y SJD a Fabric
- Spark Migration Assistant (vista previa): migra pools (como environments), notebooks, SJD y lake databases; no
  mueve datos; **no** migra configuraciones, librerías propias ni ajustes de executors; no migra workspaces en VNet
  ni tablas no Delta. Sin conexión de data gateway no migra las bases.
- Cambios de código: `mssparkutils` → `notebookutils`; linked services → Connections; `getSecretWithLS` →
  `notebookutils.credentials.getSecret(url_vault, nombre)`; `synapsesql` → lectura Delta de OneLake;
  `LinkedServiceBasedTokenProvider` → `ClientCredsTokenProvider` (secreto desde Key Vault).
- Buscar antes: `spark.synapse.linkedService`, `TokenLibrary`, `spark.storage.synapse`, `/user/trusted-service-user/`,
  `listFunctions`, `registerFunction`.
- Librerías: 223 Python, 183 Java/Scala y 135 R comparadas; algunas faltan en Fabric (p. ej. httpx, fsspec) y otras
  cambian de versión mayor. Workspace libraries están deprecadas en Fabric: pasarlas a environments.
- Con Git: nueva rama o carpeta; Synapse guarda JSON y Fabric `.py`/`.ipynb`.
- Orden: notebooks y SJD antes que los pipelines que los llaman (ver `azure-synapse`, practicas.md B5).
- Diferencias que rompen código al migrar (página comparativa de Fabric, 2026-02-13):
  - `notebookutils.credentials` en Fabric solo trae `getToken` y `getSecret`; la managed identity para Key Vault no
    está soportada en notebooks; los linked services se reemplazan por librerías de Spark.
  - Sin workspace packages: van a environments (ver `msft-fabric`, práctica "Entornos"). Sin .NET para Spark (C#):
    reescribir en Python o Scala. Sin Hive Metastore externo.
  - Fabric Runtime 2.0 es GA y la default (Spark 4.1, Delta 4.2, Scala 2.13, Python 3.13, Java 21). La 1.3 (Spark 3.5,
    Delta 3.2) tiene el fin de soporte anunciado; la página comparativa aún dice Delta 3.1. Synapse 3.5 trae Delta
    3.2.1. Migrar a 2.0, recompilar los jars y probar la lectura de las tablas antes de cortar: 2.0 activa deletion
    vectors por defecto en tablas nuevas (comprobar los lectores que no son Spark) y quita paquetes preinstalados.
    (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/runtime ·
    https://learn.microsoft.com/en-us/fabric/data-engineering/runtime-2-0-migration-guide ·
    https://learn.microsoft.com/en-us/fabric/data-engineering/runtime-2-0, 2026-12-22)
  - Fabric tiene high concurrency, V-Order y scheduling propio; Synapse no. Defaults de V-Order y optimize write:
    ver `delta-metastore.md` C2 (las páginas de Fabric se contradicen).
- Fuentes: https://learn.microsoft.com/en-us/fabric/data-engineering/comparison-between-fabric-and-azure-synapse-spark ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/synapse-migration-spark-workloads ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/synapse-to-fabric-spark-migration-assistant ·
  https://learn.microsoft.com/en-us/fabric/data-engineering/migrate-synapse-spark-job-definition
