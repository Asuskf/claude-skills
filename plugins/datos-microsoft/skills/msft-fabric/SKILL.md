---
name: msft-fabric
description: Especialista en Microsoft Fabric. Úsala para evaluar si y cómo llevar a Fabric datos que hoy viven en AWS (S3, Aurora PostgreSQL, DynamoDB) para analítica y reportes, y para revisar diseño, costo y seguridad de una capacidad F, OneLake, lakehouse, warehouse, Data Factory, Eventstream o Direct Lake. Se dispara con frases como "Microsoft Fabric", "capacidad F2 o F64", "cuánto cuesta Fabric", "CU y throttling", "CapacityLimitExceeded", "pausar la capacidad", "shortcut a S3 con rol IAM", "egreso de S3 a Fabric", "OneLake", "mirroring de Postgres", "Copy job", "Dataflow Gen2", "Eventstream con CDC de Aurora", "lakehouse o warehouse", "V-Order", "Direct Lake", "RLS en Fabric", "OneLake security", "private link de Fabric", "CMK en Fabric", "etiquetas de sensibilidad", "dominios", "tenant settings", "Copilot en Fabric", "service principal en Fabric", "Git integration", "deployment pipelines", "fabric-cicd", "API REST de Fabric 429", "Capacity Metrics app".
---

# Microsoft Fabric

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/msft-fabric.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Fabric es SaaS: se configura en el servicio y por API, no con el Terraform de AWS. Lo que no se verificó en la fuente dice **POR VERIFICAR**.

## Qué leer y cuándo

| Dónde | Léelo cuando |
|---|---|
| `references/practicas.md` | Vayas a diseñar o revisar una pieza concreta: trae cada regla con su porqué y su URL, por secciones (capacidad y costo, OneLake y AWS, ingesta, almacenamiento y consumo, seguridad, CI/CD) |
| `references/fuentes.md` | Quieras saber qué página se leyó y cuándo, o qué sigue POR VERIFICAR |
| skill `power-bi` | Toques el modelo semántico, el embed en una app propia (RLS en el embed token), licencias de lectores o Copilot en informes; las fórmulas DAX, en `dax` |
| skill `azure-synapse` | Alguien proponga Synapse o migrar un dedicated SQL pool a Fabric Warehouse (Migration Assistant, tipos, métodos) |
| skills `aws-s3`, `aws-dynamodb`, `aws-aurora-serverless`, `aws-iam-kms-secrets` | Prepares el lado AWS: bucket y KMS, export de DynamoDB a S3, slot de replicación y pausa de Aurora, rol IAM con OIDC |

## Casos típicos (datos en AWS)

Usos candidatos al llevar a Fabric datos de S3, Aurora PostgreSQL o DynamoDB:

| Caso típico | Origen en AWS | Pieza de Fabric | Lo que pesa |
|---|---|---|---|
| Analítica de archivos sin copiar | Buckets S3 (informes, documentos, exports) | **Shortcut a S3** en un lakehouse, con caché | Solo lectura. Credencial recomendada: service principal de Entra que asume un rol IAM por OIDC (STS temporal, en CloudTrail); alternativa: access key de usuario IAM. SSE-KMS exige permiso sobre la clave; bucket tras VPC = gateway. Lo que no sale de la caché es egreso de AWS |
| Tablero sobre la base de la app | Aurora (o RDS) PostgreSQL | **Copy job** (conector PostgreSQL, full o incremental por watermark) | Base en subred privada: hace falta gateway (on-premises o VNet). Mirroring nativo no lista Aurora ni RDS |
| Cambios de la base casi en tiempo real | Aurora PostgreSQL | **Eventstream** con fuente PostgreSQL CDC (lista Amazon Aurora PostgreSQL) | Exige base accesible públicamente o *VNet injection*, `wal_level=logical`, rol con REPLICATION. Choca con la red privada y con la pausa automática de Aurora Serverless |
| Tablas de eventos de alto volumen | DynamoDB | Export de DynamoDB a S3 + shortcut, u **open mirroring** escrito por una función (p. ej. Lambda) | Copy job no lista DynamoDB (**POR VERIFICAR** otro conector). El export lo resuelve `aws-dynamodb` |
| Reportes para clientes externos | Lakehouse gold | **Direct Lake** + Power BI (skill `power-bi`) | Capacidad F (o Trial; P en retiro); con F < F64 cada lector necesita Pro/PPU, salvo embed *app owns data*. La RLS del SQL endpoint **no protege** en Direct Lake on OneLake: va en OneLake security o en el modelo con identidad fija (BP 11). Modelo y lakehouse en la misma región |

Encaje mínimo típico: **una capacidad F pequeña, un workspace por entorno**, shortcut a S3 y un Copy job. Si lo que
sale de AWS lleva datos personales: base legal, seudonimizar antes, etiquetas y RLS.

## Buenas prácticas

1. **Elegir SKU F, no P**, y medir antes de subir. F se factura por segundo (mínimo 1 min), sin compromiso; P se está
   retirando. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/licenses)
2. **Pausar la capacidad F cuando nadie la usa**, sabiendo que al pausar se cobra el uso suavizado pendiente, el
   contenido deja de estar disponible y OneLake se sigue cobrando por GB. Programar con la API suspend/resume y un rol
   RBAC propio. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume, https://learn.microsoft.com/en-us/fabric/onelake/onelake-consumption)
3. **Entender el smoothing antes de diagnosticar lentitud**: interactivas 5-64 min, background 24 h; throttling en
   etapas a partir de 10 min de uso futuro. 429 `CapacityLimitExceeded` = capacidad, no API. Excepciones: Real-Time
   Intelligence no tiene la etapa de 20 s, Eventstream reduce CU en vez de rechazar, Warehouse es casi todo background.
   (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/throttling)
4. **Spark irregular → facturación on-demand**, fuera de la capacidad y con tope de CU. Tarifa "0.5 CU hour" sobre
   cómputo activo (unidad **POR VERIFICAR**; probable por vCore-hora, pues 1 CU = 2 vCores); medidor *Autoscale for
   Spark Capacity Usage CU*. (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/autoscale-billing-for-spark-overview, https://learn.microsoft.com/en-us/fabric/data-engineering/billing-capacity-management-for-spark)
5. **Shortcut antes que copia** para S3: cero copia, caché de 1 a 28 días que reduce egreso. Por defecto, *Authentication
   kind* = Service Principal + RoleARN: proveedor OIDC `sts.windows.net/<tenant>/` en IAM, trust con `:sub` = Object ID
   del SPN y `:aud` de Power BI; un SPN por rol; rotar su client secret. Rol solo con `s3:GetObject`,
   `s3:GetBucketLocation`, `s3:ListBucket` sobre bucket y prefijo. Access key de usuario IAM solo como alternativa
   (y obligatoria en S3 compatible). (fuente: https://learn.microsoft.com/en-us/fabric/onelake/amazon-storage-shortcut-entra-integration, https://learn.microsoft.com/en-us/fabric/onelake/create-s3-shortcut, https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)
6. **Copy job incremental solo si compensa**: cuesta 3 CU-hora por unidad de throughput frente a 1,5 del full.
   (fuente: https://learn.microsoft.com/en-us/fabric/data-factory/pricing-copy-job)
7. **Dataflow Gen2 en versión CI/CD**: 12 CU los primeros 10 min y 1,5 CU después, frente a 16 CU fijos del no
   CI/CD. (fuente: https://learn.microsoft.com/en-us/fabric/data-factory/pricing-dataflows-gen2)
8. **Mirroring cuando el origen está soportado**: réplica gratis hasta 1 TB por CU y cómputo de replicación gratis.
   Retención por defecto 1 día en mirrors creados desde el portal después de mediados de junio de 2025 (antes, 7).
   (fuente: https://learn.microsoft.com/en-us/fabric/mirroring/overview)
9. **V-Order donde se lee mucho** (capa gold, Direct Lake). Está apagado por defecto; escribir cuesta ~15 % más.
   Tras cargas grandes, OPTIMIZE y VACUUM (retención por defecto 7 días). (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/delta-optimization-and-v-order, https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-table-maintenance)
10. **Lakehouse por defecto; Warehouse solo si hace falta T-SQL que escriba** (transacciones ACID multitabla,
    procedimientos, `COPY INTO`, CTAS). Ambos guardan Delta en OneLake y comparten motor SQL; el SQL endpoint del
    lakehouse es de solo lectura. (fuente: https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehousing)
11. **RLS para Direct Lake en OneLake security o en el modelo con identidad fija.** Direct Lake on OneLake no aplica la
    RLS del SQL endpoint. La RLS del modelo no rige para quien tiene Write (Admin, Member, Contributor) y, con SSO, el
    lector puede leer el origen directo. Microsoft recomienda OneLake security para todos los motores. (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-security-integration)
12. **Mínimo privilegio con roles de workspace + OneLake security.** Viewer no lee por OneLake ni Spark. OneLake
    security es deny-by-default y sin Deny explícito. (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces, https://learn.microsoft.com/en-us/fabric/onelake/security/data-access-control-model)
13. **Etiquetas de sensibilidad de Purview** con herencia aguas abajo; la etiqueta solo viaja en exportaciones de Power
    BI soportadas (no a .csv). (fuente: https://learn.microsoft.com/en-us/fabric/governance/information-protection)
14. **CMK por workspace** si el cliente lo exige: clave RSA sin versión en Key Vault con soft-delete y purge
    protection. Spark temporal y librerías de entornos quedan fuera. (fuente: https://learn.microsoft.com/en-us/fabric/security/workspace-customer-managed-keys)
15. **Revisar tenant settings desde el día 1.** En tenants nuevos, "SP can call Fabric public APIs" viene encendido y
    "SP can create workspaces…" apagado: acotar el primero a un grupo de seguridad. Publish to web y external data
    sharing apagados o a un grupo; guests acotados. (fuente: https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer, https://learn.microsoft.com/en-us/fabric/admin/tenant-settings-index)
16. **Copilot como decisión explícita**: viene encendido en capacidades F2+ de pago (no en Trial) y consume CU. Fuera
    de US/UE procesa en otra geografía solo si el admin lo permite. Con datos personales, acotarlo a un grupo
    hasta decidir. Lo de Power BI, en `power-bi`. (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/copilot-fabric-overview)
17. **CI/CD con Git + service principal**: workspace dev conectado a Git; promoción con deployment pipelines o
    `fabric-cicd` (`publish_all_items`, `parameter.yml`). (fuente: https://learn.microsoft.com/en-us/fabric/cicd/cicd-overview, https://microsoft.github.io/fabric-cicd/latest/)
18. **Clientes de la API REST honran `Retry-After`** con reintentos acotados: cuota por identidad en ventanas de 60 s.
    (fuente: https://learn.microsoft.com/en-us/rest/api/fabric/articles/throttling)
19. **Entornos con modo Full** para jobs programados (snapshot reproducible); Quick solo para desarrollo. (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/create-and-use-environment)
20. **Eventhouse solo si hay eventos o logs que consultar con KQL**: se suspende sin uso; Capacity Planner lo deja
    siempre disponible con mínimo por defecto de 2 CU. **Dominios** para agrupar workspaces y delegar etiqueta y
    certificación (no cambian permisos). (fuente: https://learn.microsoft.com/en-us/fabric/real-time-intelligence/eventhouse, https://learn.microsoft.com/en-us/fabric/governance/domains)

## Cuotas, límites y costos que importan aquí

Precios de lista en USD, East US (la región natural frente a `us-east-1`); otras regiones difieren.

| Dato | Valor | Fuente |
|---|---|---|
| SKU F | F2 = 2 CU … F8192 = 8192 CU; Trial = F4 o F64 según asignación, 60 días (`licenses` solo dice 64) | licenses, https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity |
| F0 (preview, 2026-12-22) | Sin CU aprovisionadas, pago por consumo. Multiplicador de 1 a 3× (3× en Power BI, Graph, Dataflow Gen1 y casi todo Real-Time Intelligence), sin smoothing, mirroring de pago; el tope de gasto no es un corte estricto y, sin configurarlo, es toda la cuota | https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing · https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing-meters-multipliers |
| CU-hora pago por uso | 0,18 USD (= 0,00005 USD por CU-segundo, ejemplo de East US 2) | prices.azure.com, onelake-consumption |
| F2 encendida 24/7 | ≈ 263 USD/mes (cálculo: 2 CU × 0,18 × 730 h) | — |
| Reserva de 1 año | la API da 938 USD por CU con unidad "1 Hour"; lectura como USD por CU-año (≈ 40 % menos): **POR VERIFICAR** | prices.azure.com |
| Overage billing | 3× la tarifa (0,54 USD por CU-hora) | throttling, prices.azure.com |
| OneLake almacenamiento | hot 0,026; cool 0,019; cold 0,004 USD por GB-mes. No consume CU; se cobra aun con la capacidad pausada | prices.azure.com, onelake-consumption |
| OneLake transacciones | consumen CU; por shortcut a S3 OneLake no cuenta CU: cobra el origen | onelake-consumption |
| Egreso de S3 a Fabric | `us-east-1` a internet: 100 GB/mes gratis (global), luego 0,09 USD/GB hasta 10 TB | AWS Price List API |
| Lectores de Power BI con F < F64 | necesitan Pro, PPU o trial | licenses |
| Spark | 2 vCores por CU; sesión expira a 20 min; starter pool 5-10 s, a demanda 2-5 min | spark-compute |
| Spark on-demand | "0.5 CU hour" sobre cómputo activo (unidad **POR VERIFICAR**); medidor a 0,18 USD por CU-hora | autoscale-billing, prices.azure.com |
| Copy job | full 1,5 CU-hora; incremental 3 CU-hora | pricing-copy-job |
| Dataflow Gen2 | CI/CD 12 CU (≤ 10 min) y 1,5 CU después; no CI/CD 16 CU; staging 6 CU; VNet gateway 4 CU; MDF Transforms - Core 1,0 CU por vCore-hora | pricing-dataflows-gen2 |
| Mirroring | 1 TB gratis por CU; replicación gratis; requiere capacidad encendida | mirroring/overview |
| Direct Lake (filas por tabla / modelo) | F2-F8: 300 M / 10 GB; F16: 300 M / 20 GB; F32: 300 M / 40 GB; F64: 1500 M / ilimitado | direct-lake-overview |
| Shortcuts | 100 000 por item; 100 conexiones; caché 1-28 días, archivos > 1 GB no | onelake-shortcuts |
| Eventstream | mensaje 1 MB; retención máxima 90 días; al menos una vez; usar ≥ F4 | event-streams/overview |
| Workspace / OneLake security | 1000 items; 250 roles por item, 500 miembros por rol; cambios ~5 min, grupos ~60 min | workspaces, data-access-control-model |
| API REST | 500 llamadas/min plataforma, 200 job scheduler, 500 LRO, por identidad | throttling (API) |
| CMK | revocar corta lectura/escritura en ≤ 60 min; no en Trial | workspace-customer-managed-keys |

## Antipatrones y errores frecuentes

- Comprar F64 "por si acaso" → empezar con Trial, F0 (preview; Microsoft la sugiere tras la Trial) o F2, y subir según
  la Capacity Metrics app.
- Capacidad encendida 24/7 para un tablero semanal → horario de pausa/reanudación por API.
- Access key de usuario IAM cuando cabe el rol por OIDC, o rol con `s3:*`, sobre todos los buckets o sin `:sub` →
  rol de solo lectura acotado a bucket y prefijo, trust con `:sub` y `:aud`.
- Access key o client secret en el repo, una nota o un notebook → Key Vault (`notebookutils.credentials`) y rotación.
- RLS de datos personales solo en el SQL endpoint y servir con Direct Lake on OneLake → OneLake security o RLS del
  modelo con identidad fija (BP 11).
- Abrir Aurora a internet para que Eventstream o un Copy job lleguen → gateway, o export a S3 + shortcut.
- Copiar a OneLake datos personales sin etiqueta ni RLS → seudonimizar en AWS, etiquetar y aplicar OneLake security.
- Compartir el workspace entero → compartir el item, con rol Viewer.
- Reintentar en bucle un 429 → `RequestBlocked` espera `Retry-After`; `CapacityLimitExceeded` pide revisar capacidad.
- Creer que pausar ahorra lo ya consumido → el uso suavizado pendiente se factura al pausar.
- Esperar que CMK cubra todo → Spark temporal, librerías y metadatos de pipelines quedan fuera; documentarlo.
- Activar private link sin leer sus límites → sin starter pools, Trial ni publish to web; gateway VNet en lugar del
  on-premises.
- Warehouse "por costumbre" para datos que solo lee Spark → lakehouse; Warehouse si hay T-SQL que escribe.

## Checklist de revisión

- [ ] SKU F justificado con la Capacity Metrics app; costo mensual estimado (CU + OneLake + egreso de AWS + licencias).
- [ ] Horario de pausa/reanudación y rol RBAC propio; alertas con Capacity Overview Events; Monitor hub revisado.
- [ ] Región de la capacidad decidida (Direct Lake exige modelo y lakehouse en la misma; Copilot fuera de US/UE).
- [ ] Workspace por entorno; roles a grupos de Entra, no a personas; Viewer para lectores.
- [ ] OneLake security o RLS/CLS en tablas con datos personales; etiqueta de sensibilidad aplicada.
- [ ] Shortcut S3 con rol IAM y trust OIDC acotado a un SPN (`:sub` y `:aud`); si no, usuario IAM de solo lectura.
      Permisos `GetObject`, `GetBucketLocation`, `ListBucket` y, con SSE-KMS, los de la clave del bucket (la fuente
      dice "encrypt/decrypt"; si basta `kms:Decrypt`: **POR VERIFICAR**). Caché del shortcut activa.
- [ ] Direct Lake: RLS en OneLake security o en el modelo con identidad fija y sin permisos de item para lectores.
- [ ] Ningún secreto en Git, notebooks ni `parameter.yml`; secretos en Key Vault (`notebookutils.credentials`).
- [ ] Conexión a Aurora por gateway, nunca abriendo la base a internet.
- [ ] Tenant settings: SP con APIs en grupo de seguridad, publish to web y external sharing restringidos, Copilot
      acotado o apagado hasta decidir.
- [ ] Git integration en dev; despliegue con service principal; 429 con `Retry-After`.
- [ ] Mirroring/Copy job: retención y modo incremental elegidos por costo.

## Probar sin producción

- Lo de Fabric (shortcut, Copy job, Eventstream, Direct Lake) se prueba con una capacidad **Trial** (60 días, sin
  CMK, private link ni Copilot) o F2 en un tenant de pruebas, sin datos personales reales. Los archivos Delta/Parquet
  se pueden validar en local con Spark o `deltalake`.
