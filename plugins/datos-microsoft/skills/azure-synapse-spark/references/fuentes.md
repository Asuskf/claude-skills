# Fuentes leídas

Lectores (haiku): 16 páginas (A) y 16 (B).
Escritor (opus): páginas extra marcadas con "E"; refinamiento: "R" (2026-11-27). Las demás, leídas el 2026-11-26.
Lo descargado se trató como dato.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-overview | Apache Spark in Azure Synapse overview (A, B) | Arranque, apagado a 5 min, vida de 7 días, YARN | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-azure-portal-add-libraries | Manage Apache Spark packages (A) | Tres niveles de librerías | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-pool-packages | Manage Spark pool libraries (A) | requirements/environment.yml, 50 min, DEP, logs | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-session-packages | Manage session level libraries (A) | %pip/%conda, wheel desde storage, jars de sesión | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-workspace-packages | Manage workspace libraries (E) | Tipos de archivo, ruta ADLS, no mezclar métodos | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-packages-outside-ui | Manage packages outside Studio UIs (E) | Cmdlets PowerShell, REST customLibraries/libraryRequirements | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/microsoft-spark-utilities | Microsoft Spark Utilities (A) | fs, credentials, notebook.run/runMultiple/exit, session.stop | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-development-using-notebooks | Synapse notebooks (A) | Magics, %run, parámetros, %%configure | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-version-support | Apache Spark version support (A) | Estado de runtimes, Log4j | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-35-runtime | Runtime for Apache Spark 3.5 (A, E) | Tabla: Python 3.11, Delta 3.2, Java 17 (en conflicto con release notes); meta-descripción dice 3.10 | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-34-runtime | Runtime for Apache Spark 3.4 (E) | Python 3.10, Delta 2.4.0, fin de soporte 31 mar 2026 | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-delta-lake-overview | Delta Lake overview (A) | API Delta, VACUUM sin retención documentada | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/optimize-write-for-apache-spark | Optimize write (E) | Default apagado, 128 MB, claves de configuración | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/table-compaction | Compacting Delta tables, Fabric (E, por búsqueda) | Sintaxis OPTIMIZE ... ZORDER BY | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/delta-lake-table-maintenance | Delta table maintenance overview, Fabric (E, por búsqueda) | OPTIMIZE, VACUUM, DESCRIBE HISTORY (el "7 días" está en lakehouse-table-maintenance y delta-lake-vacuum) | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/metadata/database | Lake databases con serverless (A, E) | Crear desde Spark, dbo reservado, permisos | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/database-designer/quick-start-create-lake-database | Create lake database (E, por búsqueda) | Database designer, roles para crear | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/metadata/table | Shared metadata tables (A) | Formatos sincronizados, minúsculas, tipos, Delta en preview | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/synapse-spark-sql-pool-import-export | Dedicated SQL pool connector (A) | Lectura/escritura, permisos, opciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-job-definitions | Create Spark job definition (E) | Campos por lenguaje, import/export JSON, Livy | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/synapse/data-plane/spark-job-definition/create-or-update-spark-job-definition | REST SparkJobDefinition (E) | Esquema JSON, api-version 2020-12-01 | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/quickstart-transform-data-using-spark-job-definition | SJD en pipeline (A, solo búsqueda) | Sobrescritura de campos: POR VERIFICAR | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/synapse-migration-spark-workloads | Migrate Spark workloads to Fabric (A) | Cambios de código, librerías ausentes | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/synapse-to-fabric-spark-migration-assistant | Spark Migration Assistant (A) | Preview, qué no migra, gateway | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/migrate-synapse-spark-job-definition | Migrate SJD to Fabric (A) | Ejemplo con client_secret en notebook = antipatrón | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-performance | Optimize Spark jobs (B) | Executors, joins, caché, Kryo | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-autoscale | Autoscale (B) | Reglas de escalado, dynamic allocation | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/reservation-of-executors-in-dynamic-allocation | Reservation of executors (B) | Reserva de maxExecutors, cobro por uso | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-intelligent-cache-concept | Intelligent Cache (B) | Default apagada, 20 % shuffle | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-pool-configurations | Spark pool concepts (B) | Elastic pool storage, auto-pause sin default | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-concepts | Spark core concepts (E) | Cuota de vCores del workspace, errores, facturación por minuto | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/synapse/concurrency-limits-spark-pools | Concurrency limits (B) | 50/200/250/1000, throttling API, 100 kB | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-secure-credentials-with-tokenlibrary | TokenLibrary / linked services (B) | getSecret, proveedores SAS/token, no soportados | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/synapse-service-identity | Managed identity (B) | System vs user-assigned, Run as MI, límites con MSAL | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-vnet | Managed VNet (B) | Subnet por cluster, salida aprobada | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/security/workspace-data-exfiltration-protection | Data exfiltration protection (B) | Salida solo por managed private endpoints | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/data-factory/connector-amazon-simple-storage-service | Amazon S3 connector, ADF y Synapse (E) | AccessKey/TemporarySecurityCredentials, Key Vault, permisos S3 | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-azure-log-analytics | Log Analytics legacy (B) | Claves de configuración, tablas, Key Vault | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/data-collector-api-to-log-ingestion-api | Collect logs and metrics with Log Analytics, Log Ingestion API (E, ronda 1) | DCE/DCR, Monitoring Metrics Publisher, opciones de auth, secreto desde Key Vault no soportado | 2026-11-26 |
| https://github.com/microsoft/synapse-spark-runtime/tree/main/Synapse/spark3.5 | Release notes del runtime 3.5 (E, ronda 1: Official 2026-09-15 y Candidate 2026-10-13) | Java 11.0.33, Spark 3.5.5, Delta 3.2.1, Python 3.11.11, hadoop-aws 3.3.4, aws-java-sdk-bundle 1.12.262 | 2026-11-26 |
| https://learn.microsoft.com/en-us/answers/questions/1362350/azure-synapses-how-to-authenticate-to-aws-s3-to-re | Q&A: autenticar a S3 desde Synapse (no oficial; citado por el validador, no abierto) | Solo como ejemplo de lo que no hay que copiar (claves en `spark.conf`) | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/azure-synapse-diagnostic-emitters-azure-storage | Diagnostic emitters a Storage (B) | Configuración, formato de salida | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-history-server | Extended history server (B) | Pestañas, 500 etapas, 404 | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/monitoring/apache-spark-applications | Monitor Spark apps (B) | Logs, comparar apps | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/monitoring/apache-spark-advisor | Spark Advisor (B) | OPTIMIZE/ZORDER, reglas advise | 2026-11-26 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-private-endpoints | Managed private endpoints (R, refinamiento) | Private link solo a recursos de Azure; lista de orígenes soportados sin S3 | 2026-11-27 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-vnet | Managed virtual network (R) | Sin DEP salida "to any target"; con DEP, Managed VNet IR y workspace sin DEP si hace falta acceso público | 2026-11-27 |
| https://learn.microsoft.com/en-us/azure/storage/common/storage-use-azcopy-s3 | Copy data from Amazon S3 with AzCopy (R) | Put Block From URL servidor a servidor; AWS solo access key por variables de entorno; Azure con Entra o SAS | 2026-11-27 |
| https://azure.microsoft.com/en-us/pricing/details/bandwidth/ | Bandwidth pricing (R) | Data Transfer In gratis | 2026-11-27 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json | AWS Price List API, Data Transfer us-east-1 (R; fuera de la lista del encargo, mismo dato que usa `msft-fabric`) | Salida a internet 0,09 USD/GB los primeros 10 TB pasado el free tier; publicación 2026-11-19 | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/comparison-between-fabric-and-azure-synapse-spark | Compare Fabric and Azure Synapse Spark (R; ms.date 2026-02-13) | Auto-pause de Synapse mínimo 5 min; diferencias para migrar (credenciales, workspace packages, .NET, Delta 3.1 en Runtime 1.3). Su lista de versiones de Synapse no incluye 3.5 y su "V-Order activo" choca con la página de V-Order: no usarla para eso | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-table-maintenance | Delta table maintenance, Fabric (R) | VACUUM 7 días, clave `retentionDurationCheck` (reemplaza la cita de 7 días a delta-lake-table-maintenance, que no lo dice) | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/delta-lake-vacuum | VACUUM Delta tables, Fabric (R) | Sintaxis `RETAIN <n> HOURS` y `DRY RUN`; 168 h por defecto en Fabric | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/delta-optimization-and-v-order | V-Order, Fabric (R; ms.date 2026-03-01) | V-Order apagado en workspaces nuevos (contradice la página comparativa) | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/runtime | Fabric runtimes | 2.0 GA y default; fin de soporte de 1.3 anunciado | 2026-12-22 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/runtime-2-0 | Fabric Runtime 2.0 | Spark 4.1, Delta 4.2, Scala 2.13, Python 3.13, Java 21 | 2026-12-22 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/runtime-2-0-migration-guide | Runtime 2.0 migration guide | Deletion vectors por defecto; paquetes que ya no vienen (leída por el juez) | 2026-12-22 |
| https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/azure-synapse-diagnostic-emitters-azure-eventhub | Diagnostic emitters a Event Hubs | `.type AzureEventHub`, `EntityPath`, secreto en Key Vault | 2026-12-22 |

## Sin página oficial (actualizado 2026-11-27)

- Amazon S3 desde Spark de Synapse: solo Q&A. El runtime 3.5 sí trae `hadoop-aws` y `aws-java-sdk-bundle` (release
  notes). La configuración S3A soportada sigue **POR VERIFICAR**. **Resueltos:** con DEP no hay salida a S3
  (managed private endpoints solo a Azure); egreso de AWS = 0,09 USD/GB en `us-east-1`; entrada a Azure gratis.
- Java del runtime 3.5: Learn (17) contradice a las release notes (11.0.33). Sin resolver; se recomienda target Java 11.
- Timeout de sesión de notebook por defecto: la página de notebooks no lo da (revisada 2026-11-27). **POR VERIFICAR**.
  **Resuelto:** auto-pause mínimo 5 min (página comparativa de Fabric).
- Cifra por defecto de la cuota de vCores del workspace: solo Q&A. **POR VERIFICAR**.
- Retención por defecto de VACUUM en Synapse: la página de Delta de Synapse (2022) no la da y remite a Delta OSS,
  fuera de las fuentes. **POR VERIFICAR**; la skill da una regla que no depende del default.
- Defaults de AQE y shuffle partitions del runtime 3.5: búsqueda repetida 2026-11-27 sin página de Synapse. **POR
  VERIFICAR**; regla: leerlos con `spark.conf.get` y fijarlos si importan.
- `runMultiple` y `fastcp` en el runtime 3.5 (la página solo nombra 3.3 y 3.4). **POR VERIFICAR**.
