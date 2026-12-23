---
name: azure-synapse
description: Especialista en Azure Synapse Analytics. Úsala para decidir si Synapse sirve o si conviene Microsoft Fabric para analizar fuera de AWS datos que viven en S3, Aurora PostgreSQL o DynamoDB, y para revisar un diseño Synapse - dedicated SQL pool (DWU, pausa, distribución, columnstore, workload management), serverless SQL pool (OPENROWSET, CETAS, costo por TB), pipelines y data flows, copia desde S3, managed VNet, DEP, trusted services, cifrado (CMK, TDE), RBAC, monitoreo, CI/CD y migración a Fabric. Spark a fondo en azure-synapse-spark. Se dispara con "¿usamos Synapse?", "Synapse o Fabric", "Synapse está deprecado", "migrar el dedicated pool a Fabric", "hash o replicate", "columnstore lento", "data skew", "pausar el pool", "cuánto cuesta Synapse", "costo por TB de serverless", "OPENROWSET", "CETAS", "copiar de S3 a ADLS", "access key de S3", "managed VNet", "exfiltración", "trusted services", "TDE", "CMK", "versión de Spark", "Synapse RBAC", "workspace_publish".
---

# Azure Synapse Analytics

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/azure-synapse.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

| Si necesitas | Lee |
|---|---|
| Regla + porqué + URL de cada práctica (A estado, B migración, C dedicated, D serverless, E Spark/pipelines, F seguridad y S3, G operación, H precios) | `references/practicas.md` |
| Qué páginas se leyeron y qué quedó sin confirmar | `references/fuentes.md` |
| Notebooks, librerías, Delta, credenciales en Spark, S3 desde Spark, límites de Spark | skill `azure-synapse-spark` |
| Shortcut de OneLake a S3 con rol IAM, capacidad F, Direct Lake | skills `msft-fabric` y `power-bi` |

## Estado del servicio y casos típicos

**Estado del servicio (2026-11-26).** Lifecycle de Microsoft: "In Support", sin fecha de retiro. Fuente oficial
(versiones de Spark, 2026-11-09): Microsoft "has not announced the retirement of Azure Synapse Analytics"; no hay
fecha de retiro ni plazo de migración. Fabric es la plataforma estratégica, pero eso "does not constitute a retirement
announcement". Señales hacia Fabric:
- Las páginas de dedicated pool abren con un tip: si eres nuevo en data warehousing, empieza con Fabric Data Warehouse.
- Data Explorer pool (Preview): retirado el **7 oct 2025**; los workloads que quedaban se borraron con sus datos. Hoy
  no se puede usar; el reemplazo es Eventhouse de Fabric.
- Spark 3.3 y 3.4: "deprecated and soon to be disabled"; la única versión GA es 3.5.
- Synapse Link para Cosmos DB: "no longer supported for new projects"; usar Mirroring de Fabric.
- Synapse Link para SQL: la página pide usar Fabric Mirroring en su lugar.

| Caso típico (datos en AWS) | Cómo encajaría Synapse | Alternativa | Lo que pesa |
|---|---|---|---|
| Analítica ad hoc sobre datos operacionales (DynamoDB, Aurora PostgreSQL, S3) | Export a S3 → pipeline (conector Amazon S3) → ADLS Gen2 en Parquet → serverless SQL con OPENROWSET/vistas | Fabric con shortcut de OneLake a S3 (skill `msft-fabric`); Athena en AWS | El conector S3 de Synapse solo acepta access key o credenciales temporales; el shortcut de Fabric acepta rol IAM por OIDC. Con DEP, el pipeline no sale a S3 público (F4) |
| Almacén para tableros (Power BI) | Serverless + CETAS para materializar; Power BI en modo Import | Fabric Warehouse (skill `msft-fabric`) / Direct Lake (skill `power-bi`) | Microsoft recomienda Fabric para proyectos nuevos de warehouse |
| Warehouse con volumen grande | Dedicated SQL pool (DW100c+) pausado fuera de horario | Fabric Warehouse | Dedicated cobra por hora encendido; con pocos datos no aprovecha columnstore (60 M filas) |
| Transformaciones Spark | Spark pool con auto-pause (detalle: skill `azure-synapse-spark`) | Fabric notebooks; Glue en AWS | El pool no cobra en reposo; mínimo 3 nodos por instancia |

Criterio general: medir primero el volumen analítico. Mientras no pase de lo que un serverless resuelve, un dedicated
pool sobra. Para datos que hoy viven en AWS, Fabric suele encajar mejor: evita claves de AWS de larga vida (rol IAM
por OIDC) y no choca con DEP. Synapse encaja sobre todo cuando la organización ya lo tiene.

## Buenas prácticas

1. **Proyecto nuevo de warehouse: evaluar Fabric primero.** Lo dice el tip oficial de las páginas de dedicated pool.
   (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/overview-architecture)
2. **Managed VNet y DEP se deciden al crear el workspace.** No se pueden activar ni quitar después.
   (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-managed-vnet)
3. **Doble cifrado con CMK también se decide al crear** (Key Vault en la misma región con purge protection). Al rotar:
   todos los dedicated pools Online y la versión vieja de la clave habilitada; si no, un pool offline no reanuda.
   (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/workspaces-encryption)
4. **Cifrado activo en cada dedicated pool, verificado con `is_encrypted`.** Con CMK, "not enabled for encryption by
   default". Pool standalone (ex SQL DW): TDE se activa a mano. En workspace sin CMK, la fuente no dice el default.
   (fuente: workspaces-encryption · https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/transparent-data-encryption-tde-overview)
5. **Con datos personales, DEP activo** y salida solo a destinos aprobados por managed private endpoints. DEP no
   controla la entrada. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/workspace-data-exfiltration-protection)
6. **Con DEP, pipelines solo por VNET IR.** Si hace falta red pública (S3), Microsoft pide un workspace sin DEP, no
   mezclar Azure IR. (fuente: synapse-workspace-managed-vnet)
7. **No depender de "Allow trusted Microsoft services"** para Storage o Key Vault: el cambio
   anunciado para agosto de 2026 pasó al 1 de junio de 2027 (ver A3). Preferir managed private endpoints. Si la resource
   instance rule seguirá valiendo tras esa fecha es **POR VERIFICAR**.
   (fuentes: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-storage-files-storage-access-control · https://learn.microsoft.com/en-us/power-apps/maker/data-platform/azure-synapse-link-transition-faq)
8. **S3 → Azure con el conector Amazon S3**: `AccessKey` (default) o `TemporarySecurityCredentials` (15 min a 36 h),
   secretos en Key Vault. No admite rol IAM ni OIDC. (fuente: https://learn.microsoft.com/en-us/azure/data-factory/connector-amazon-simple-storage-service)
9. **Permisos por grupos de Entra y en cuatro capas** (Azure, Synapse RBAC, SQL, Git). Los permisos SQL no salen de
   los roles Azure: se conceden en cada pool. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-access-control-overview)
10. **Synapse RBAC no crea pools**: crear SQL/Spark pools o IR exige Owner/Contributor en el grupo de recursos.
    (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/security/synapse-workspace-synapse-rbac-roles)
11. **Serverless: Parquet, 100 MB a 10 GB por archivo, particionado por carpetas, misma región.** CSV se lee completo;
    Parquet solo las columnas. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/best-practices-serverless-sql-pool)
12. **Tipos explícitos en `WITH`.** La inferencia da `varchar(8000)`; columnas Parquet son sensibles a mayúsculas
    (nombre mal escrito = NULL). (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-openrowset)
13. **Límite de datos procesados** diario/semanal/mensual con `sp_set_data_processed_limit`. La consulta en curso no se
    corta; las nuevas se rechazan. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/data-processed)
14. **Distribución: hash en hechos > 2 GB, replicate en dimensiones < 2 GB, round-robin para staging.** Columna hash
    con muchos valores, sin NULL, no fecha, usada en JOIN/GROUP BY y no en WHERE; no se cambia: CTAS. Skew > 10 % con
    `DBCC PDW_SHOWSPACEUSED`. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-tables-distribute)
15. **Columnstore solo con volumen**: menos de 60 M filas → heap o clustered index. Cargas en lote: menos de 102 400
    filas por distribución alineada a partición van al delta store. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-tables-index)
16. **Estadísticas al día** tras cada carga; `AUTO_CREATE_STATISTICS` activo. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/best-practices-dedicated-sql-pool)
17. **Workload management con clasificadores**, no con roles de resource class. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/sql-data-warehouse-workload-management)
18. **Pausar el dedicated pool** fuera de uso: sin cargo de cómputo, el almacenamiento sigue. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/sql-data-warehouse/pause-and-resume-compute-portal)
19. **Spark pools en runtime 3.5** (única GA). Con librerías propias no usar el cmdlet: recrear el pool, o bajar de
    versión, quitar paquetes y subir. Sin librerías: `Update-AzSynapseSparkPool -ForceApplySetting`. El resto de Spark,
    en `azure-synapse-spark`. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-version-support)
20. **Git solo en el workspace de desarrollo**; test y prod reciben artefactos por la tarea "Synapse workspace
    deployment"; pools y workspace por ARM/IaC. Secretos de linked services en Key Vault, uno por entorno.
    (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/cicd/continuous-integration-delivery)
21. **Diagnostic settings explícitos**: los resource logs no se guardan hasta crearlos. (fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/monitor-synapse-analytics)
22. **Migrar a Fabric con Migration Assistant** (DACPAC o conexión) y plan en 5 fases; piloto de 1-10 TB. Notebooks y
    SJD: ver `azure-synapse-spark`. (fuente: https://learn.microsoft.com/en-us/fabric/data-warehouse/migration-assistant)

## Cuotas, límites y costos que importan aquí

| Dato | Valor | Fuente |
|---|---|---|
| Lifecycle | In Support desde 16/11/2022, sin fecha de retiro | lifecycle/products/azure-synapse-analytics |
| Retiro del servicio completo | No anunciado; sin fecha ni plazo de migración (2026-11-09) | apache-spark-version-support |
| Runtimes de Spark | 3.5 GA (13 oct 2025, sin fin anunciado); 3.4 fin efectivo 31 mar 2026; 3.3 fin 31 mar 2025 | apache-spark-version-support |
| Trusted services (Storage/Key Vault con firewall) | El cambio pasó del 1 ago 2026 al 1 jun 2027, con opt-in por workspace para conservar lo actual (FAQ de Dataverse, 2026-12-22); confirmar el alcance en Service Health | A3 |
| Conector Amazon S3 | `AccessKey` o `TemporarySecurityCredentials` (15 min a 36 h); sin rol IAM ni OIDC | connector-amazon-simple-storage-service |
| Distribuciones por tabla (dedicated) | 60; nodos de cómputo 1 a 60 | overview-architecture |
| DWU máximo | Gen2 DW30000c | capacity-limits |
| Cuota por servidor | 54 000 DTU (= DW6000c); pausados cuentan | capacity-limits |
| Consultas concurrentes / en cola | 128 / 1 000 | capacity-limits |
| Sesiones abiertas | 1 024 (≥ DW1000c); 512 (≤ DW500c) | capacity-limits |
| Serverless: cobro mínimo | 10 MB por consulta, redondeo al MB | data-processed |
| Serverless: sesiones | hasta 1 000 con consultas ligeras | best-practices-serverless |
| Spark: nodos mínimos | 3 (1 head + 2 workers); Small 4 vCore/32 GB | apache-spark-pool-configurations |
| Precio serverless SQL (East US, lista) | **5 USD por TB procesado** | Retail Prices API 2026-11-26 |
| Dedicated DW100c (East US, lista) | 1,51 USD/h (escala lineal: DW1000c 15,10 USD/h); 24/7 ≈ 1 102 USD/mes (× 730 h) más almacenamiento | Retail Prices API |
| Almacenamiento dedicated | 23 USD/TB-mes | Retail Prices API |
| Spark memory optimized | 0,138 USD por vCore-hora | Retail Prices API |
| Pipelines (Azure IR) | 1 USD por 1 000 ejecuciones de actividad; 0,25 USD/DIU-h de copia; managed VNet IR 1 USD/h por actividad | Retail Prices API |
| Data flows (por vCore-hora) | Basic 0,272985; Standard 0,343005; Compute Optimized 0,193 USD | Retail Prices API |
| Egreso de S3 hacia Azure (lo cobra AWS) | `us-east-1` a internet: 0,09 USD/GB los primeros 10 TB/mes tras el free tier global; mismo dato que `msft-fabric` | AWS Price List API 2026-11-27 |
| Precios en otras regiones, reservas y otras monedas | **POR VERIFICAR** | — |

Los precios de la API son de lista en USD, sin descuentos (fuente: azure-retail-prices). La página de pricing no
mostró cifras sin JavaScript.

## Antipatrones y errores frecuentes

- Crear el workspace sin managed VNet/DEP y querer activarlos luego. En su lugar: decidirlo antes; si no, workspace nuevo.
- Dedicated pool encendido 24/7 para pocas consultas. En su lugar: serverless, o pausa programada (el almacenamiento
  se sigue cobrando).
- Distribuir por fecha o por una columna con NULL: una sola distribución hace todo el trabajo. En su lugar: columna de
  JOIN con muchos valores; round-robin si no hay ninguna buena.
- Columnstore particionado en tablas pequeñas; cargas fila a fila. En su lugar: heap o clustered index y lotes.
- `SELECT *` sobre CSV en serverless: se cobra el archivo completo. En su lugar: Parquet y columnas explícitas.
- Wildcards arriba de la ruta (`/*/2026/...`): el servicio lista desde el primer `*`. En su lugar: fijar la parte
  alta de la ruta.
- External tables sobre carpetas Delta particionadas (no soportado). En su lugar: vistas particionadas.
- Claves de S3 o SAS en scripts, en el template ARM o en el repo. En su lugar: Key Vault referenciado por el linked
  service, con rotación.
- Workspace con DEP y linked service a S3 por Azure IR público. En su lugar: aterrizar los datos en ADLS fuera de ese
  workspace, o workspace sin DEP con la decisión escrita (F4).
- Acceso a Storage con firewall solo por "trusted Microsoft services". En su lugar: managed private endpoint (Spark y
  pipelines) o resource instance rule con identidad del usuario (serverless).
- Copiar datos personales a Azure sin DPA ni base legal. En su lugar: seudonimizar en AWS y acordar región.
- Usar Synapse Link (Cosmos DB o SQL) en un proyecto nuevo. En su lugar: Mirroring de Fabric.
- Crear o heredar un Spark pool en 3.3/3.4. En su lugar: 3.5 según la práctica 19.
- Rotar la CMK con pools pausados y deshabilitar la versión vieja: no reanudan. En su lugar: pools Online y versión
  vieja habilitada hasta recifrar.
- Asumir que la managed VNet cubre a los SQL pools: están fuera. En su lugar: revisar su acceso a Storage aparte.

## Checklist de revisión

- [ ] Decisión de plataforma escrita (Synapse vs Fabric vs Athena), con porqué y alternativa rechazada.
- [ ] Workspace con managed VNet y DEP; tenants aprobados listados; managed private endpoints aprobados.
- [ ] Con DEP: ningún linked service ni actividad usa Azure IR público (sin avisos en Synapse Studio).
- [ ] CMK decidido al crear (Key Vault con purge protection) y cifrado activo en cada dedicated pool (`sys.databases.is_encrypted = 1`).
- [ ] Acceso de los SQL pools a Storage con firewall revisado (resource instance rule o managed identity), sin
      depender solo de trusted services.
- [ ] Linked service de S3 con secreto en Key Vault, usuario IAM de solo lectura acotado al prefijo de export y
      rotación programada (o credenciales temporales renovadas antes de vencer).
- [ ] Spark pools en runtime 3.5; el resto de Spark revisado con el checklist de `azure-synapse-spark`.
- [ ] Autenticación solo Entra; grupos por perfil; Credential User solo donde corren pipelines.
- [ ] Datos personales seudonimizados antes de salir de AWS; región y retención acordadas.
- [ ] Serverless con límite de datos procesados y Parquet particionado.
- [ ] Dedicated (si existe): distribución y índice justificados por tamaño, pausa programada, estadísticas.
- [ ] Diagnostic settings a Log Analytics; alertas de DWU y tempdb.
- [ ] CI/CD: Git solo en dev, triggers detenidos antes de desplegar, `DeleteArtifactsNotInTemplate` revisado.

## Probar sin cuenta de Azure

- Escribir y revisar T-SQL y diseños de tabla; generar Parquet de prueba con datos sintéticos (nunca datos reales) y
  validar esquemas con herramientas locales; calcular costos con la Retail Prices API (sin auth).
