# Seguridad, credenciales y datos externos desde Spark

Leído el 2026-11-26; S5 y S6 ampliados el 2026-11-27. Managed VNet, DEP a nivel workspace y CMK: ver `azure-synapse`.

## S1. Quién accede a ADLS
- Notebooks interactivos: pass-through de Entra (identidad del usuario; necesita Storage Blob Data Contributor).
  Pipelines, batch y SJD: identidad administrada del workspace (también con ese rol).
- "Run as managed identity" en Configure session: requiere Synapse Compute Operator y Synapse Credential User.
- No se cambia el método de autenticación del contenedor ABFS por defecto.
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/microsoft-spark-utilities ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/synapse-service-identity ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-secure-credentials-with-tokenlibrary

## S2. Limitaciones de identidad
- Notebooks y SJD solo usan la identidad **system-assigned** a través de linked services y mssparkutils. MSAL y otras
  librerías no pueden; la alternativa es un service principal con secreto en Key Vault.
- No soportado desde el runtime de Spark: linked services parametrizados con argumentos, **conexiones de linked
  service con UAMI**, pedir token de Key Vault corriendo como identidad administrada (usar linked service de Key
  Vault). Cosmos DB solo con clave.
- La UAMI **sí** se admite para ejecutar actividades de notebook y de Spark job definition dentro de un pipeline;
  antes hay que crear una credential para la UAMI en el workspace. Regla: desde el código Spark, system-assigned;
  la UAMI, solo como identidad de la actividad del pipeline.
- MSAL directo con ABFS: el driver no cachea tokens; la página recomienda `ClientCredsTokenProvider`, pero su ejemplo
  pone el client secret literal en `spark.conf` (ver S3b).
- Fuente: páginas S1.

## S3. Secretos: linked service + Key Vault
- Regla: `mssparkutils.credentials.getSecret(<vault>, <secreto>, <linked service de KV>)`. La identidad del workspace
  necesita Get de secretos; para que funcione en interactivo y en pipeline, dar permiso a la cuenta Entra y a la
  identidad del workspace.
- Otros: `getToken(audience)` (Storage, Vault, AzureManagement, DW, Synapse, DataLakeStore, ADF,
  AzureDataExplorer), `getConnectionStringOrCreds(ls)`, `isValidToken`. "BadRequest" = revisar el linked service.
- Varias cuentas ADLS: `spark.storage.synapse.<cuenta>.linkedServiceName`. SAS desde Key Vault: `AkvBasedSASProvider`.
  Ningún `ConfBasedSASProvider`, en ninguno de sus niveles (ver S3b).
- Nunca un secreto literal en la celda, en `spark.conf.set`, en `%%configure`, en una Apache Spark configuration ni
  en el JSON de una SJD. No imprimir el valor (ni con `print` ni en logs).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-secure-credentials-with-tokenlibrary

## S3b. Antipatrón: ejemplos oficiales con secretos literales
Cinco ejemplos oficiales ponen un secreto (como placeholder) en `spark.conf` o en la Apache Spark configuration,
que se publica y llega a Git. No copiarlos tal cual:
1. `ClientCredsTokenProvider` con `fs.azure.account.oauth2.client.secret...` = `"<Entra app secret>"`. Correcto: leer
   el secreto con `getSecret(vault, nombre, linked service)` en tiempo de ejecución y no imprimirlo.
2. `ConfBasedSASProvider` con `"<SAS KEY>"` por contenedor, por cuenta o global. Correcto: solo
   `LinkedServiceBasedSASProvider` o `AkvBasedSASProvider`.
3. Opción 1 de Log Analytics legacy (`spark.synapse.logAnalytics.secret`). Correcto: Opción 2/3 con Key Vault.
4. Opción 1 de Log Ingestion API (`...emitter.<N>.secret` en texto plano). Correcto: certificado en Key Vault por
   linked service (ver `monitoreo-limites.md` M3).
5. Emitter a Storage (Step 2) con `.secret <storage-access-key>`. Correcto: `.secret.keyVault` + `.secretName` +
   `.linkedService` (ver `monitoreo-limites.md` M4).
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-secure-credentials-with-tokenlibrary ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-azure-log-analytics ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/data-collector-api-to-log-ingestion-api ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/azure-synapse-diagnostic-emitters-azure-storage

## S4. Antipatrón documentado: secreto en el notebook de migración
- La guía de migración de SJD a Fabric usa un notebook de `microsoft/fabric-migration` que pide el `client_secret`
  del service principal en una variable de texto. **No copiar ese patrón.** Leer el secreto de Key Vault en tiempo
  de ejecución (`notebookutils.credentials.getSecret` en Fabric) y rotarlo si alguna vez quedó en un notebook.
- Fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/migrate-synapse-spark-job-definition

## S5. DEP desde Spark
- Con DEP, los clusters Spark salen solo por managed private endpoints a destinos aprobados. Bloquea instalar de
  PyPI/Conda (subir workspace packages) y enviar logs directo (managed private endpoint a AMPLS o a Storage).
- Storage asegurado para el conector del dedicated pool: managed private endpoint aprobado en Networking.
- **Destinos posibles con DEP: solo servicios de Azure.** Los managed private endpoints crean un private link "to
  Azure resources"; la lista de orígenes soportados (Storage, Key Vault, AMPLS, Event Hubs, SQL, Cosmos DB, etc.) no
  incluye nada fuera de Azure. Sin DEP ("No" al crear) la salida va "to any target".
- Pipelines con DEP: usar la Managed VNet IR; la página dice que, si hace falta acceso público, se use un workspace
  sin DEP en vez de mezclar con la Azure IR pública (un problema conocido aún permite referenciarla: revisarlo).
- Fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/workspace-data-exfiltration-protection ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-pool-packages ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-private-endpoints ·
  https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-vnet (leídas 2026-11-27)

## S6. Amazon S3
- **No hay página oficial de Microsoft para leer S3 desde Spark de Synapse** (búsqueda en learn.microsoft.com,
  2026-11-26; solo hilos de Q&A, no oficiales).
- **Ruta documentada 1**: pipeline de Synapse con el conector Amazon S3 (Copy activity) a ADLS Gen2, y Spark lee
  `abfss://`. Autenticación `AccessKey` (default) o `TemporarySecurityCredentials` (expiran entre 15 min y 36 h);
  `secretAccessKey` y `sessionToken` referenciados desde Key Vault. Permisos: `s3:GetObject` y
  `s3:GetObjectVersion` (más List/GetBucketLocation solo para navegar en la UI). Firma SigV4.
  El conector **no** admite rol IAM, AssumeRole ni OIDC. Las credenciales temporales caducan y la página pide
  refrescarlas periódicamente y guardarlas en Key Vault: hace falta un proceso de rotación.
  Fuente: https://learn.microsoft.com/en-us/azure/data-factory/connector-amazon-simple-storage-service
- **Ruta documentada 2: AzCopy** (`azcopy copy 'https://s3.amazonaws.com/<bucket>/<prefijo>' '<url de blob>'
  --recursive=true`). Usa Put Block From URL: los datos van directo de S3 a Azure Storage, sin pasar por la máquina
  que lo ejecuta. AWS: solo access key y secret en las variables `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY`
  (cargarlas desde un gestor de secretos, nunca escritas en un script). Azure: `azcopy login` con Entra (preferible) o
  SAS. Corre fuera del workspace, así que DEP no la frena (DEP controla la salida, no la entrada).
  Fuente: https://learn.microsoft.com/en-us/azure/storage/common/storage-use-azcopy-s3 (leída 2026-11-27)
- **Con DEP, ni Spark ni los pipelines alcanzan S3** (resuelto 2026-11-27, inferido de dos páginas oficiales; ninguna
  nombra S3): con DEP la salida solo va por managed private endpoints, que apuntan a servicios de Azure, y la página de
  managed VNet pide un workspace sin DEP si hace falta acceso público (ver S5). Opciones: AzCopy hacia ADLS, o
  workspace sin DEP solo para la ingesta. Es una decisión de diseño, no un ajuste. Coincide con `azure-synapse`
  (práctica 6 de SKILL y F4 de practicas.md), que es donde se decide la red del workspace.
- **El runtime 3.5 trae S3A**: las release notes oficiales listan `hadoop-aws` 3.3.4 (actualizado en la Candidate
  2026-10-13) y `aws-java-sdk-bundle` 1.12.262. Fuente: https://github.com/microsoft/synapse-spark-runtime/tree/main/Synapse/spark3.5
- **Lectura directa con S3A: sin página oficial (búsqueda repetida 2026-11-27)**. Solo es posible en un workspace sin
  DEP. Si se prueba: credenciales leídas en ejecución con `mssparkutils.credentials.getSecret(vault, nombre, linked
  service de KV)` y puestas en la configuración de Hadoop de la sesión; **nunca** en el notebook ni en `%%configure`.
  Los nombres de propiedad (`fs.s3a.*`) son de Hadoop, no de Microsoft: **POR VERIFICAR** en Synapse.
- Lo que **no** hay que copiar: el único hilo de Q&A (questions/1362350) pone `fs.s3a.access.key` y `secret.key` con
  `spark.conf.set` literal.
- **Costo de transferencia** (resuelto 2026-11-27): la entrada a Azure es gratis ("Data Transfer In" = Free). La
  salida la cobra AWS: de `us-east-1` a internet, 100 GB/mes gratis (free tier global) y luego 0,09 USD/GB hasta
  10 TB/mes. Vale igual para pipeline, AzCopy o S3A. Detalle y tramos: `msft-fabric`, practicas.md 10c (no se
  repite aquí).
  Fuentes: https://azure.microsoft.com/en-us/pricing/details/bandwidth/ · AWS Price List API, oferta
  `AWSDataTransfer/current/us-east-1` (publicación 2026-11-19, consultada 2026-11-27)
- Si el rol IAM por OIDC (sin access key) es requisito, Synapse no lo ofrece; el shortcut de Fabric sí (ver
  `msft-fabric`, prácticas del shortcut a S3 con rol IAM por OIDC).
- Usuario IAM de solo lectura al bucket de export, con prefijo acotado; seudonimizar antes de exportar.

## S7. Conector Spark ↔ dedicated SQL pool
- Librería por defecto; Scala y Python (otros lenguajes con `%%spark`). `spark.read.synapsesql("db.esquema.tabla")`
  con Entra no necesita credenciales. Lectura por consulta: solo SELECT, sin tabla a la vez.
- Escritura: interna con COPY o externa (Parquet/CSV, requiere `DATA_SOURCE`); modo por defecto ErrorIfExists.
- Permisos: lectura `db_exporter`; escritura CREATE TABLE, ALTER ON SCHEMA, ADMINISTER DATABASE BULK OPERATIONS,
  INSERT. Storage: Storage Blob Data Contributor (o ACL).
- Auth básica (USER/PASSWORD): las credenciales SQL no sirven para el storage; preferir Entra. Si se usa básica, la
  contraseña sale de Key Vault.
- No usar conectores de terceros que no estén en la documentación oficial.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/synapse-spark-sql-pool-import-export
