# Fuentes leídas para msft-fabric

Lector (haiku): 24 páginas. Escritor (opus): páginas extra para los temas
que el lector dejó sin cubrir. Todo lo descargado se trató como dato. No se encontró texto dirigido al agente.

## Del lector (2026-11-26)

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/fabric/fundamentals/microsoft-fabric-overview | What is Microsoft Fabric | Cargas, OneLake, shortcuts a S3 | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/licenses | Licenses and capacity | SKU F/P, CU, licencias por usuario, F64 | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/throttling | Throttling and smoothing | Etapas, overage 3×, salidas | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts | OneLake shortcuts | Tipos, caché, límites, borrado | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/onelake/create-s3-shortcut | Amazon S3 shortcut | Credencial IAM, permisos, KMS, gateway | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview | Direct Lake | Variantes, guardrails por SKU | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces | Workspace roles | Permisos por rol, Viewer | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/delta-optimization-and-v-order | V-Order | Defecto apagado, precedencia | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-overview | Lakehouse | Tables/Files, SQL endpoint | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehousing | Data Warehouse | Lakehouse vs warehouse | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume | Pause and resume | Facturación al pausar, permisos | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/metrics-app | Capacity Metrics app | Latencia, sin alertas | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/security/security-managed-private-endpoints-overview | Managed private endpoints | Alcance y límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines | Deployment pipelines | Etapas, emparejamiento | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration | Git integration | Proveedores, permisos | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/onelake/security/data-access-control-model | OneLake security | Roles, RLS/CLS, límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/security/security-private-links-overview | Private links | Restricciones con bloqueo público | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/real-time-intelligence/eventhouse | Eventhouse | Capacity Planner, mínimo 2 CU | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-factory/pipeline-overview | Pipelines | Actividades, disparadores | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/autoscale-billing-for-spark-overview | Spark on-demand | 0,5 CU-hora, tope de CU | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/spark-compute | Spark compute | Pools, nodos, vCores por CU | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/cicd-overview | CI/CD overview | Piezas, fabric-cicd, Terraform | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/workspaces | Workspaces | Límite de items, recycle bin | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/security/security-workspace-level-private-links-overview | Workspace private links | FQDN y DNS | 2026-11-26 |

## Extra del escritor (2026-11-26)

Las tres URL que dieron 404 al lector se reemplazaron por las vigentes halladas con WebSearch:
`governance/sensitivity-labels-overview` → `governance/information-protection`;
`fundamentals/fabric-security` → `security/workspace-customer-managed-keys` (CMK);
`data-factory/dataflow-gen2-overview` → `data-factory/pricing-dataflows-gen2` (y `dataflows-gen2-overview` existe,
no leída completa).

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/fabric/security/workspace-customer-managed-keys | Customer-managed keys for Fabric workspaces | Requisitos de Key Vault, items cubiertos y no, revocación ≤ 60 min, no en Trial | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/governance/information-protection | Information protection in Fabric | Licencias, herencia, etiqueta obligatoria, rutas de exportación | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/mirroring/overview | Mirroring | Tipos, orígenes (sin RDS/Aurora), costo 1 TB/CU, retención 1 día | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/mirroring/open-mirroring | Open Mirroring | Landing zone, costo | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-factory/pricing-dataflows-gen2 | Pricing for Dataflow Gen2 | Tasas CU por motor, VNet gateway 4 CU | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-factory/what-is-copy-job | What is Copy job | Modos, escritura, gateway | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-factory/copy-job-connectors | Connectors for Copy Job | S3, PostgreSQL, Redshift; CDC; sin DynamoDB | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-factory/pricing-copy-job | Pricing for copy job | 1,5 y 3 CU-hora | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/overview | Eventstreams overview | Fuentes (Kinesis, MSK, PostgreSQL CDC), destinos, límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/add-source-postgresql-database-change-data-capture | PostgreSQL CDC source | RDS/Aurora públicos, VNet injection, Basic, REPLICATION | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/monitoring-hub | Monitor hub | Páginas, preview, permisos | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/monitoring-hub-jobs | Monitor job runs | Items soportados, filtros | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/tenant-settings-index | Tenant settings index | Nombres de ajustes de seguridad (sin defaults) | 2026-11-26 |
| https://microsoft.github.io/fabric-cicd/latest/ | fabric-cicd | Instalación, funciones, limitaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/fabric/articles/ | Fabric REST API | Índice, Terraform provider, CLI | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/fabric/articles/throttling | Throttling (REST API) | Cuotas por identidad, 429 y `Retry-After` | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/create-and-use-environment | Environments | Quick vs Full, publicación, private link | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/notebook-utilities | NotebookUtils | Módulo `credentials` con Key Vault | 2026-11-26 |
| https://azure.microsoft.com/en-us/pricing/details/microsoft-fabric/ | Microsoft Fabric pricing | Mirroring gratis por SKU; precios no renderizados (POR VERIFICAR) | 2026-11-26 |

## Ronda 1 de validación (2026-11-26)

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/fabric/onelake/amazon-storage-shortcut-entra-integration | Integrate Microsoft Entra with AWS S3 using SPN | Proveedor OIDC, audiencia, trust con `:sub`/`:aud`, RoleARN, límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview | Direct Lake overview (relectura) | RLS del SQL endpoint ignorada en on OneLake; región; guardrails F16-F64 | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/governance/domains | Domains | Roles, asignación de workspaces, ajustes delegados | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-table-maintenance | Delta table maintenance | OPTIMIZE, VACUUM 7 días, actividad de pipeline | 2026-11-26 |

## Refinamiento (2026-11-27)

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://prices.azure.com/api/retail/prices?$filter=serviceName%20eq%20%27Microsoft%20Fabric%27%20and%20armRegionName%20eq%20%27eastus%27 | Azure Retail Prices API (Microsoft Fabric, East US) | CU-hora 0,18; overage 0,54; OneLake hot/cool/cold 0,026/0,019/0,004 por GB-mes; reserva 1 año 938 (unidad ambigua); medidor de Spark autoscale | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/onelake/onelake-consumption | OneLake consumption | Almacenamiento por GB sin CU, se cobra pausada; transacciones en CU; shortcut externo lo cobra el origen; 0,00005 USD por CU-segundo (East US 2) | 2026-11-27 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json | AWS Price List API, Data Transfer `us-east-1` (publicación 2026-11-19) | Egreso a internet: 100 GB/mes gratis global; 0,09 USD/GB hasta 10 TB; 0,085 los 40 TB siguientes | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/autoscale-billing-for-spark-overview | On-demand billing for Spark (relectura) | "0.5 CU hour" sin unidad explícita; tope de CU | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-engineering/billing-capacity-management-for-spark | Apache Spark billing and utilization | 1 CU = 2 vCores; "cost per Spark job"; medidor *Autoscale for Spark Capacity Usage CU* | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-security-integration | Integrate Direct Lake security | On OneLake con RLS del endpoint: error; RLS del modelo no rige con Write; SSO vs identidad fija; OneLake security recomendada | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview | Direct Lake overview (relectura) | On OneLake con RLS del endpoint: "queries will succeed" sin aplicarla (contradice a la anterior); P y FT1 en guardrails | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehousing | What is Fabric Data Warehouse (relectura) | ACID multitabla, carga, endpoint de solo lectura, elegir warehouse o lakehouse, Migration Assistant | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/copilot-fabric-overview | Overview of Copilot in Fabric | Encendido por defecto con F2+ de pago, no Trial; consume CU; regiones US/EU y procesamiento fuera de geografía | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer | Developer admin settings | Defaults: SP llaman APIs encendido; SP crean workspaces apagado | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-export-sharing | Export and sharing tenant settings | Defaults explícitos solo de algunos ajustes; Publish to web y External data sharing sin default escrito | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-onelake | OneLake tenant settings | Sin default escrito para apps externas; SAS de usuario delegado ≤ 1 h | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing | On-demand billing (F0, preview) | Sin CU aprovisionadas, tope de gasto, cuándo usarla | 2026-12-22 |
| https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing-meters-multipliers | On-demand meters and multipliers | Multiplicadores de 1 a 3× (Power BI, 3×) | 2026-12-22 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity | Capacity and SKUs in embedded analytics | Trial F4 o F64 según asignación | 2026-12-22 |

## Resueltos en el refinamiento

- Precio por CU-hora (pago por uso) y por GB de OneLake: resuelto con la Retail Prices API y onelake-consumption.
- Egreso de AWS hacia Fabric: resuelto con la AWS Price List API.
- Defaults de tenant settings: resuelto en parte (ver práctica 38).
- Contradicción sobre Direct Lake on OneLake con la RLS del endpoint: documentada en la práctica 28a; las dos páginas
  siguen diciendo cosas distintas y la guía no cambia.

## Quedó POR VERIFICAR

- Unidad exacta de la tarifa de Spark on-demand ("0.5 CU hour"); lo probable es por vCore-hora.
- Unidad del precio de reserva (938 USD por CU con unidad "1 Hour" en la API); confirmar en la calculadora de Azure.
- Si basta `kms:Decrypt` para leer por shortcut un bucket con SSE-KMS.
- Default de Publish to web, External data sharing, Guest users can access Microsoft Fabric y acceso a OneLake desde
  apps externas (las páginas no lo dicen).
- Conector de DynamoDB en Data Factory fuera de Copy job.
- Efecto de un slot de replicación lógica sobre la pausa automática de Aurora.
- Uso del Terraform provider de Fabric en este repo.
