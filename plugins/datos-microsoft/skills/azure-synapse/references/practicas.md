# Prácticas detalladas: Azure Synapse Analytics

Cada práctica: regla, porqué y fuente. Leídas el 2026-11-26. "Aplica cuando…" dice en qué situación pesa la
práctica al llevar datos de AWS a Microsoft.

## A. Estado del servicio y elección de plataforma

### A1. Decir exactamente lo que dicen las fuentes sobre el estado
- Regla: no afirmar que Synapse "se retira" ni que "no recibe funciones" sin URL oficial.
- Hechos: el Lifecycle lo lista "In Support" desde el 16/11/2022, sin fecha de retiro (Modern Lifecycle Policy). La
  página de versiones de Spark (2026-11-09) dice que Microsoft no anunció el retiro de Synapse ni de Spark 3.5, sin
  fecha ni plazo de migración; Fabric es la plataforma estratégica, pero eso no es un anuncio de retiro. Las páginas
  de dedicated pool, OPENROWSET y external tables recomiendan empezar con Fabric Data Warehouse si se es nuevo.
  Retiros parciales: Data Explorer pool (7 oct 2025; los workloads restantes se borraron con sus datos) y Synapse Link
  para Cosmos DB (no soportado para proyectos nuevos).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-version-support ·
  https://learn.microsoft.com/en-us/lifecycle/products/azure-synapse-analytics ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/overview-architecture ·
  https://learn.microsoft.com/en-us/fabric/real-time-intelligence/migrate-synapse-data-explorer ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/synapse-link/concept-synapse-link-cosmos-db-support

### A2. Para replicar bases operacionales, Mirroring de Fabric en vez de Synapse Link
- Regla: no empezar con Synapse Link (SQL ni Cosmos DB).
- Porqué: las páginas oficiales piden usar Fabric Mirroring "Instead of Azure Synapse Link". Mirroring entrega Delta
  Parquet en OneLake.
- Aplica cuando la base a replicar está en AWS (p. ej. Aurora PostgreSQL): evaluarlo en la skill `msft-fabric`, no aquí.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/synapse-link/sql-synapse-link-overview

### A3. Trusted services: verificar antes de depender de ellos
- Regla: no diseñar el acceso a Storage/Key Vault apoyado solo en la excepción de firewall "Allow trusted Microsoft
  services". Para Spark y pipelines, managed private endpoints (exigen managed VNet al crear el workspace). Para
  serverless, resource instance rule con identidad del usuario; si esa regla seguirá valiendo tras el 1 de junio de
  2027 es **POR VERIFICAR** (la FAQ solo nombra managed VNet y managed private endpoints).
- Qué se sabe (revisado el 2026-12-22): una FAQ de Dataverse en Learn recoge el cambio, que pasó del 1 de agosto de
  2026 al 1 de junio de 2027. Un ajuste del workspace permite conservar el comportamiento actual (opt-in); sin él,
  Storage y Key Vault con firewall exigen managed VNet y managed private endpoints. Las páginas propias de Synapse
  siguen sin mencionarlo: storage-access-control aún pide "Allow trusted Microsoft services" para managed identity.
  Confirmar el alcance en Azure Service Health de la suscripción.
- Porqué de la regla: el único camino documentado con managed identity hacia Storage con firewall es justo el que
  afecta el aviso. Los SQL pools (dedicated y serverless) están fuera de la managed VNet; los dos managed private
  endpoints automáticos apuntan hacia los pools, no desde ellos hacia Storage. SAS y service principal no sirven con
  firewall. No confundir con el modo Legacy de ADF (retiro en ago 2027), que es otro producto.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-storage-files-storage-access-control ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-private-endpoints ·
  https://learn.microsoft.com/en-us/azure/data-factory/modern-trusted-service ·
  https://learn.microsoft.com/en-us/power-apps/maker/data-platform/azure-synapse-link-transition-faq

## B. Migración a Fabric

### B1. Planificar en cinco fases
- Regla: Assess and Evaluate → Plan and Design → Migrate → Monitor and Govern → Optimize and Modernize.
- Porqué: la guía oficial pide inventario, alcance pequeño ("start small"), correr en paralelo y comparar antes de
  mover reportes. Elegir lift and shift (modelo estrella ya bueno, presión de tiempo) o modernizar por fases.
- Fuente: https://learn.microsoft.com/en-us/fabric/data-warehouse/migration-synapse-dedicated-sql-pool-planning

### B2. Revisar tipos que cambian
- Regla: mapear antes de migrar: money→decimal(19,4), datetime→datetime2, nvarchar→varchar, nchar→char,
  tinyint→smallint, datetimeoffset→datetime2 (el offset va a otra columna).
- Fuente: migration-synapse-dedicated-sql-pool-planning (misma URL).

### B3. Migration Assistant para lo automatizable
- Regla: subir DACPAC (o zip de .sql) o conectar al origen; arreglar primero los objetos primarios; copiar datos con un
  copy job de Data Factory; probar y redirigir conexiones.
- Porqué: migra tablas, vistas, funciones, procedimientos, roles, permisos y dynamic data masking. No soporta usuarios
  SQL (pasar a Entra), cifrado por columna, external tables ni TVF multisentencia. Índices y TDE no hacen falta.
- Fuente: https://learn.microsoft.com/en-us/fabric/data-warehouse/migration-assistant

### B4. Métodos manuales según tamaño
- Regla: dimensiones con copy assistant; hechos con Data Factory por particiones; o CETAS a ADLS Gen2 en Parquet y
  COPY INTO. Piloto de 1-10 TB.
- Porqué: el copy assistant pide al menos DWU1000 para su paralelismo; las particiones pueden generar más de 128
  consultas (límite de concurrencia); CETAS usa un solo slot.
- Fuente: https://learn.microsoft.com/en-us/fabric/data-warehouse/migration-synapse-dedicated-sql-pool-methods

### B5. Spark y pipelines: notebooks primero
- Regla: migrar notebooks y Spark job definitions antes que los pipelines que los llaman. Con shortcuts de OneLake a
  ADLS Gen2 se evita copiar datos (shortcuts en general: skill `msft-fabric`).
- Cambios de código, Spark Migration Assistant y librerías ausentes en Fabric: skill `azure-synapse-spark`
  (`references/monitoreo-limites.md`, M8). No se repiten aquí.
- Fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/migrate-synapse-data-pipelines

## C. Dedicated SQL pool

### C1. Distribución
- Regla: hash para tablas > 2 GB o con DML frecuente; replicate para dimensiones < 2 GB comprimido; round-robin por
  defecto y para staging. Hash multicolumna (hasta 8) con `DW_COMPATIBILITY_LEVEL = 50`.
- Porqué: cada tabla vive en 60 distribuciones; mover datos (DMS) es lo caro. Un join sin movimiento exige que ambas
  tablas estén distribuidas por una columna del join, mismo tipo, igualdad y sin CROSS JOIN.
- Columna hash: muchos valores únicos, sin NULL, no fecha, usada en JOIN/GROUP BY/DISTINCT/OVER/HAVING y no en WHERE.
  Variación de filas por distribución de hasta 10 % es aceptable. No se cambia: CTAS + estadísticas + RENAME.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-tables-distribute

### C2. Tablas replicadas
- Regla: preferir replicate a round-robin en dimensiones pequeñas; cargar en lote y forzar el rebuild con
  `SELECT TOP 1` al final, después de `UPDATE STATISTICS`.
- Porqué: el rebuild se dispara en la primera consulta tras cargar, escalar o cambiar la definición (no tras pausar);
  hasta entonces se lee la copia maestra. DML frecuente o escalar seguido degradan.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/design-guidance-for-replicated-tables

### C3. Índices y columnstore
- Regla: clustered columnstore es el defecto; heap para staging y tablas de menos de 60 M filas; clustered o
  nonclustered para búsquedas de pocas filas.
- Porqué: un row group llega a 1 048 576 filas; menos de 100 K por row group es calidad baja. Causas: presión de
  memoria, mucho DML, cargas por goteo (menos de 102 400 filas por distribución van al delta store) y demasiadas
  particiones (100 particiones necesitan 6 000 M de filas). El umbral de 102 400 es por distribución alineada a
  partición. Rebuild con usuario de resource class mayor; es offline.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-tables-index

### C4. Carga y transacciones
- Regla: COPY/PolyBase en lote, CTAS (log mínimo), TRUNCATE o switch de partición en vez de DELETE masivo; tipos
  mínimos (varchar antes que nvarchar).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/best-practices-dedicated-sql-pool

### C5. Escalar y pausar
- Regla: empezar con DWU bajo y medir con ≥ 1 TB; pausar fuera de uso; vigilar `sys.dm_operation_status`.
- Porqué: escalar cierra sesiones y revierte transacciones; vacía la caché local. Pausado no cobra cómputo, sí
  almacenamiento. Las cuotas de DTU cuentan pools pausados.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/resource-consumption-models ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/pause-and-resume-compute-portal ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-service-capacity-limits

### C6. Workload management
- Regla: `CREATE WORKLOAD CLASSIFIER` + workload groups con importancia y aislamiento (reservas, límites, timeout).
- Porqué: con resource classes un usuario smallrc podía usar toda la memoria. Hasta 100 clasificadores.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-workload-management

## D. Serverless SQL pool

### D1. OPENROWSET
- Regla: preferir `DATA_SOURCE` con credencial de base (managed identity o identidad del llamador) a la URL suelta.
- Porqué: sin DATA_SOURCE las opciones de autenticación son limitadas. Requiere `ADMINISTER BULK OPERATIONS` y
  `REFERENCES` sobre la credencial. Formatos: CSV, PARQUET, DELTA. **No existe en dedicated pool.** Subcarpetas solo
  con `/**`; archivos que empiezan con `_` o `.` se ignoran. PARSER_VERSION 2.0 es más rápido (sin GZIP, filas de
  hasta 8 MB, texto hasta 8000).
- Con Power BI: la identidad del usuario (pass-through, default del workspace) depende del token de Entra, que Power BI
  cachea una hora; una consulta larga puede fallar al vencer. La página sugiere managed identity, service principal o
  SAS. Modos de Power BI (Import, DirectQuery): skill `power-bi`.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-openrowset ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-storage-files-storage-access-control

### D2. Tablas externas
- Regla: native external tables; Hadoop solo para ORC/RC o en dedicated.
- Porqué: native en serverless lee CSV, Parquet y Delta, con pushdown de filtros (texto con collation
  `Latin1_General_100_BIN2_UTF8`). En dedicated, native solo Parquet. CETAS sobre tablas native solo en
  serverless; en dedicated, CETAS usa tablas Hadoop (`TYPE = HADOOP`), como en B4. No crear external
  tables sobre Delta particionado: usar vistas particionadas. Los archivos no deben cambiar durante la consulta.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-external-tables ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-cetas (2026-12-22)

### D3. Costo
- Regla: Parquet particionado, columnas explícitas, CETAS para joins repetidos, límite con
  `sp_set_data_processed_limit`.
- Porqué: se cobra lo leído + lo movido entre nodos sin comprimir + lo escrito por CETAS; mínimo 10 MB por consulta.
  Ejemplo oficial: 5 TB CSV = 5 TB procesados; el mismo dato en Parquet 1 TB con una columna = 0,2 TB.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/data-processed ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/best-practices-serverless-sql-pool

## E. Spark, pipelines y data flows

### E1. Spark pools
- Regla: auto-pause activo y autoscale con mínimo y máximo.
- Porqué (lo que pesa para decidir): el pool no cobra en reposo; la instancia mínima son 3 nodos. Cambiar el ajuste
  reinicia sesiones. Autoscale, dynamic allocation, cuota de vCores y límites de jobs: skill `azure-synapse-spark`.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-pool-configurations

### E1b. Runtime de Spark 3.5
- Regla: crear pools en 3.5 y subir los que estén en 3.3/3.4 (probar primero en un pool nuevo).
- Porqué: 3.5 es la única GA (13 oct 2025, sin fin anunciado). 3.4 y 3.3 están "deprecated and soon to be disabled"
  (fin efectivo 31 mar 2026 y 31 mar 2025). Un runtime con fin de soporte no recibe arreglos de bugs ni funciones. Con
  librerías personalizadas no usar el cmdlet de PowerShell: recrear el pool, o bajar de versión, quitar los paquetes y
  subir de nuevo. Sin librerías, `Update-AzSynapseSparkPool -SparkVersion 3.5 -ForceApplySetting` sube sin recrear y da
  de baja los clusters con la versión vieja.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-version-support

### E2. Pipelines = motor de Data Factory, con diferencias
- Regla: no asumir paridad con ADF.
- Porqué: Synapse no tiene IR cross-region para data flows, ni IR compartido, ni Power Query, ni parámetros globales,
  y sus pipelines no se despliegan con ARM templates (van por la tarea de Synapse).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/data-integration/concepts-data-factory-differences

## F. Seguridad

### F1. Red
- Regla: managed VNet + DEP + managed private endpoints aprobados por el dueño del recurso.
- Porqué: solo se eligen al crear. DEP bloquea CETAS y ERRORFILE de COPY hacia cuentas externas, no la entrada. Se
  crean dos endpoints automáticos (sql y sqlOnDemand).
- IR con DEP: pipelines, linked services y actividades deben usar VNET IR. Un problema conocido deja referenciar el
  Azure IR público en un workspace con DEP; Synapse Studio muestra un aviso. Revisar y cambiar a VNET IR. Si hace
  falta red pública, la página pide un workspace sin DEP en vez de mezclar.
- DEP desde Spark (PyPI bloqueado, logs, workspace packages): skill `azure-synapse-spark`.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-vnet ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/workspace-data-exfiltration-protection ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-private-endpoints

### F2. Acceso
- Regla: grupos de Entra; autenticación solo Entra; mínimo rol Synapse por ámbito.
- Porqué: Synapse Administrator puede asignar roles; Credential User es obligatorio para correr pipelines con la
  identidad del sistema; Linked Data Manager gestiona private endpoints y credenciales. Dedicated no da acceso
  automático a nadie salvo el admin de Entra y el MSI del workspace.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-synapse-rbac-roles ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-access-control-overview

### F3. Cifrado
- Regla: decidir el doble cifrado con CMK al crear el workspace y, en ambos casos, activar el cifrado en cada dedicated
  pool; verificar con `SELECT name, is_encrypted FROM sys.databases` (1 = cifrado).
- Porqué: la opción "cannot be changed after the workspace is created". Exige Key Vault en la misma región con purge
  protection; claves RSA 2048/3072 o RSA-HSM. La CMK cubre SQL pools, Spark pools y pipelines. Al rotar: todos los
  pools Online, la versión vieja habilitada y sin vencer hasta que todo se recifre; si no, un pool offline no reanuda
  y el workspace puede quedar FAILED. Synapse no recifra solo con versiones nuevas de la clave.
- Default por caso (revisado el 2026-11-27):
  - Workspace con CMK: "Each dedicated pool is not enabled for encryption by default". Se activa pool por pool y usa
    la clave del workspace.
  - Workspace sin CMK: TDE con clave del servicio "can be enabled or disabled" por pool. La página no dice el
    default: **POR VERIFICAR**; en la práctica, comprobar `is_encrypted` y activar con
    `Set-AzSynapseSqlPoolTransparentDataEncryption`.
  - Dedicated pool standalone (ex SQL DW, en servidor lógico): "You must manually enable TDE". No es el caso de un
    workspace; no extrapolar el default de Azure SQL Database (que sí cifra por defecto).
- UAMI para la CMK: evita la activación en fases ("Pending"), pero no se puede usar si el Key Vault está tras firewall.
- Aplica cuando hay datos personales: pesa tanto como DEP.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/workspaces-encryption ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/transparent-data-encryption-tde-overview

### F4. Amazon S3 hacia Synapse: identidad, red y egreso
- Regla: copiar de S3 a ADLS Gen2 con el conector Amazon S3 de pipelines (Copy activity o data flow), con secretos
  en Key Vault y un usuario IAM de solo lectura acotado al prefijo de export. Leer S3 desde Spark: ver
  `azure-synapse-spark` (sin página oficial).
- Identidad: `authenticationType` admite `AccessKey` (default) y `TemporarySecurityCredentials`. No hay rol IAM,
  AssumeRole ni OIDC. Las credenciales temporales "expires between 15 minutes to 36 hours"; la página pide
  refrescarlas y guardarlas en Key Vault. Permisos mínimos: `s3:GetObject` y `s3:GetObjectVersion` (List y
  GetBucketLocation solo para navegar en la UI). Contraste: el shortcut de Fabric sí acepta rol IAM por OIDC (skill
  `msft-fabric`), sin clave de AWS de larga vida.
- Red: el conector va por Azure IR (HTTPS público) o self-hosted IR. Con DEP, los pipelines deben usar VNET IR y la
  salida queda limitada a managed private endpoints, cuya lista de destinos no incluye S3. La página de managed VNet
  dice que, si hace falta red pública, se use un workspace sin DEP. Opciones: workspace de ingesta sin DEP y
  workspace de análisis con DEP, o aterrizar en ADLS por fuera de Synapse. Ruta privada (Direct Connect + ExpressRoute
  con self-hosted IR en una VM de Azure): documentada solo para ADF, **POR VERIFICAR** en Synapse.
- Egreso: los datos que salen de S3 los cobra AWS, no Azure. AWS Price List API (`AWSDataTransfer`, `us-east-1`,
  publicación 2026-11-19): `DataTransfer-Out-Bytes` a internet 0,09 USD/GB los primeros 10 TB/mes "beyond the global
  free tier"; luego 0,085 (40 TB), 0,07 (100 TB) y 0,05 USD/GB. El tamaño del free tier no viene en esa API (ver
  `msft-fabric`). Para no pagar dos veces: export con prefijo por fecha y copia
  incremental por esa ruta (o por LastModifiedDate); reintentar solo la partición fallida. A diferencia del shortcut de
  Fabric (caché de 1 a 28 días), cada copia de Synapse vuelve a salir de AWS.
- Fuente: https://learn.microsoft.com/en-us/azure/data-factory/connector-amazon-simple-storage-service ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-vnet ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-private-endpoints ·
  https://learn.microsoft.com/en-us/azure/data-factory/data-migration-guidance-s3-azure-storage ·
  https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json

## G. Operación

### G1. Monitoreo
- Regla: diagnostic settings hacia Log Analytics; alertas de DWU > 95 % una hora y tempdb ≥ 75 %; DMVs con `LABEL`.
- Porqué: los resource logs no se guardan sin diagnostic setting. Monitor hub de Synapse Studio cubre pipelines,
  triggers, IR, Spark y SQL. Las DMVs guardan 10 000 filas y sus contadores se reinician al pausar y al escalar.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/monitor-synapse-analytics

### G2. CI/CD
- Regla: Git solo en dev; rama `workspace_publish`; tarea "Synapse workspace deployment" (validate / deploy) para
  artefactos; ARM o IaC para workspace y pools; detener triggers antes y reactivarlos después.
- Porqué: los artefactos de Synapse no son recursos ARM. Spark pools e IR self-hosted no los crea la tarea. Pools
  pausados pueden romper el despliegue. Managed private endpoints exigen v2.x y rol Synapse Administrator. La extensión
  no soporta Workload Identity Federation (usar AzureCLI@2 si se quiere sin secreto). Límite: 50 triggers en el
  template de parámetros; template > 20 MB falla en Azure DevOps.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/cicd/continuous-integration-delivery

## H. Precios (lista, East US, USD, 2026-11-26)

- Serverless SQL: 5 USD/TB procesado. DW100c: 1,51 USD/h (DW1000c: 15,10; DW30000c: 453). Almacenamiento dedicated:
  23 USD/TB-mes. Spark memory optimized: 0,138 USD/vCore-h. Pipelines Azure IR: 1 USD por 1 000 ejecuciones de
  orquestación, 0,25 USD/DIU-h de movimiento, 0,005 USD/h por actividad; managed VNet IR: 1 USD/h por actividad.
  Operaciones: el primer millón al mes sin cargo, luego 0,25 USD cada 50 000. Data flows por vCore-hora: Basic
  0,272985, Standard 0,343005, Compute Optimized 0,193 USD. DW100c 24/7: 1,51 × 730 h ≈ 1 102 USD/mes más
  almacenamiento.
- No incluido: el egreso de S3 (lo cobra AWS: 0,09 USD/GB los primeros 10 TB/mes; ver F4) y el almacenamiento de
  ADLS Gen2 donde aterrizan los datos (**POR VERIFICAR**).
- Porqué de la fuente: la página de pricing no da cifras sin JavaScript; se usó la Azure Retail Prices API (sin auth,
  precios de lista sin descuentos). Otras regiones, reservas (hasta 65 % según la página) y monedas: **POR VERIFICAR**.
- Fuente: https://prices.azure.com/api/retail/prices (filtro `serviceName eq 'Azure Synapse Analytics' and
  armRegionName eq 'eastus' and priceType eq 'Consumption'`) ·
  https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices
