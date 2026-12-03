# Microsoft Fabric: prácticas con su fuente

Formato: regla, porqué y (fuente: URL). Base: las páginas de
`fuentes.md`. Lo no verificado dice **POR VERIFICAR**.

## Capacidad, costo y throttling

1. **Comprar F (Azure), no P.** F se factura por segundo con mínimo de un minuto, sin compromiso y con reserva anual
   opcional; Microsoft retira los SKU P. A y EM no soportan Fabric. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/licenses)
2. **PPU no basta para lakehouses, warehouses ni notebooks**: hace falta F o Trial. Crear items de Power BI fuera de
   My workspace exige Pro o PPU aunque la capacidad sea F. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/licenses)
3. **Con F < F64, cada lector de Power BI necesita Pro, PPU o trial.** Con F64+ los usuarios Free con rol viewer pueden
   ver. "App owns data" usa service principal y no exige licencia del usuario final. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/licenses)
4. **Leer el throttling por etapas**: hasta 10 min de uso futuro, nada; 10-60 min, retraso de 20 s en interactivas;
   60 min-24 h, rechazo de interactivas; más de 24 h, rechazo de todo. Las operaciones en curso no se cortan.
   Excepciones: Real-Time Intelligence no aplica la etapa de 20 s; Eventstream reduce el cómputo en vez de rechazar;
   casi todo Warehouse cuenta como background. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/throttling)
5. **Salir del throttling**: subir SKU, pausar/reanudar (factura el carryforward) o *overage billing* (3× la tarifa).
   Escalar cruzando F256/F512 puede ser más lento. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/throttling)
6. **La lentitud no siempre es throttling**: suele ser diseño del item. Mirar primero la Capacity Metrics app.
   (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/throttling)
7. **Pausa solo en F.** Al pausar se suma a la factura el uso pendiente; el contenido queda no disponible. Permisos:
   `Microsoft.Fabric/capacities/read`, `write`, `suspend/action`, `resume/action` en un rol propio. Programable con
   Azure Automation o la API REST. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/pause-resume)
8. **Capacity Metrics app con 10-15 min de latencia** y sin alertas propias: alertas con Capacity Overview Events en
   Real-Time hub. No modificar su modelo semántico. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/metrics-app)
9. **Spark on-demand para cargas irregulares**: no consume CU de la capacidad, sin bursting ni smoothing, tope de CU
   fijado por el admin; al tope, interactivos se throttlean y background se encola. Tarifa "0.5 CU hour" sobre
   cómputo activo; la otra página la llama "cost per Spark job". Unidad **POR VERIFICAR**: lo probable es 0,5 CU-hora
   por vCore-hora, porque cada CU equivale a 2 vCores de Spark (inferencia, no dicho por la fuente). Se ve en Cost
   Analysis con el medidor *Autoscale for Spark Capacity Usage CU*, que la Retail Prices API cotiza a 0,18 USD por
   CU-hora en East US (práctica 10). (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/autoscale-billing-for-spark-overview, https://learn.microsoft.com/en-us/fabric/data-engineering/billing-capacity-management-for-spark)
10. **Precio de la capacidad (lista, USD, East US, leído 2026-11-27)**: 0,18 por CU-hora pago por uso (producto
    *Fabric Capacity*: cada carga tiene su medidor "<carga> Capacity Usage CU" y todos cuestan 0,18); overage 0,54 por
    CU-hora (3×). La página de OneLake da el mismo precio expresado como 0,00005 USD por CU-segundo en East US 2. Una
    F2 encendida todo el mes (730 h) sale ≈ 263 USD (cálculo propio). La reserva aparece como 938 USD (1 año) y
    2814 USD (3 años) por CU, con unidad "1 Hour"; leer 938 como USD por CU-año (≈ 0,107 por CU-hora, ≈ 40 % menos) es
    inferencia: **POR VERIFICAR** en la calculadora. La página de precios no renderiza cifras; sí
    confirma 1 TB de mirroring gratis por CU (F2 = 2 TB). (fuente: https://prices.azure.com/api/retail/prices?$filter=serviceName%20eq%20%27Microsoft%20Fabric%27%20and%20armRegionName%20eq%20%27eastus%27, https://learn.microsoft.com/en-us/fabric/onelake/onelake-consumption, https://azure.microsoft.com/en-us/pricing/details/microsoft-fabric/)
10b. **OneLake se cobra aparte de la capacidad**: almacenamiento por GB-mes sin consumir CU (hot 0,026, cool 0,019,
    cold 0,004 USD en East US; cool y cold cobran además la recuperación en CU). Se sigue cobrando con la capacidad
    pausada, y lo borrado en soft-delete cuesta igual. Las transacciones (lecturas, escrituras) sí consumen CU de la
    capacidad del workspace donde está el shortcut. Por un shortcut a un origen externo (S3), OneLake no cuenta CU:
    esa petición la cobra el servicio externo. (fuente: https://learn.microsoft.com/en-us/fabric/onelake/onelake-consumption, https://prices.azure.com/api/retail/prices?$filter=serviceName%20eq%20%27Microsoft%20Fabric%27%20and%20armRegionName%20eq%20%27eastus%27)
10c. **Egreso de AWS**: leer S3 desde Fabric es transferencia de `us-east-1` a internet. Los primeros 100 GB al mes
    son gratis (agregado global de la cuenta); luego 0,09 USD/GB los primeros 10 TB, 0,085 los 40 TB siguientes
    (Price List API, publicación 2026-11-19). La caché del shortcut (práctica 14) evita releer. Aplica igual a un Copy
    job o a un gateway que saque datos de Aurora. (fuente: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json)

## OneLake y conexión con AWS

11. **Shortcut a S3 = solo lectura, sin copiar ni convertir**, cualquier formato. El destino incluye al menos el
    bucket; los prefijos acotan. (fuente: https://learn.microsoft.com/en-us/fabric/onelake/create-s3-shortcut)
12. **Por defecto, service principal de Entra + rol IAM por OIDC.** En IAM: proveedor OIDC
    `https://sts.windows.net/<tenant-id>/` con audiencia `https://analysis.windows.net/powerbi/connector/AmazonS3`;
    rol *Web identity* con `sts:AssumeRoleWithWebIdentity` y condiciones `:sub` = Object ID del SPN (de Enterprise
    applications) y `:aud`. En Fabric: *Authentication kind* = Service Principal, RoleARN, tenant, client ID y client
    secret. AWS entrega credenciales temporales de STS y CloudTrail registra cada asunción. Un SPN por rol; rotar el
    secret. Límites: S3 compatible solo key/secret; OAuth y Workspace Identity aún no. (fuente: https://learn.microsoft.com/en-us/fabric/onelake/amazon-storage-shortcut-entra-integration)
12b. **Alternativa: access key y secret de un usuario IAM** (delegada). Permisos en ambos casos: `s3:GetObject`,
    `s3:GetBucketLocation`, `s3:ListBucket`. Con SSE-KMS hace falta permiso "encrypt/decrypt" sobre la bucket key o
    da 403 (si basta `kms:Decrypt` para leer: **POR VERIFICAR**). No hace falta desactivar Block Public Access.
    (fuente: https://learn.microsoft.com/en-us/fabric/onelake/create-s3-shortcut)
13. **Si el endpoint S3 está tras firewall o VPC, hace falta on-premises data gateway**, también con la vía de rol.
    (fuente: https://learn.microsoft.com/en-us/fabric/onelake/create-s3-shortcut, https://learn.microsoft.com/en-us/fabric/onelake/amazon-storage-shortcut-entra-integration)
14. **Activar caché del shortcut** (Workspace settings > OneLake) para reducir egreso: 1-28 días, se renueva en cada
    acceso, archivos > 1 GB no se cachean. (fuente: https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)
15. **Borrar dentro de un shortcut borra en el destino** si hay permiso de escritura (en S3 no aplica: es solo
    lectura). Borrar el shortcut no toca el destino. (fuente: https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)
16. **En Tables, shortcuts solo en el nivel superior**; nombres de tabla sin espacios para que se reconozcan como Delta.
    (fuente: https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)

## Ingesta: mirroring, Copy job, Dataflow Gen2, Eventstream

17. **Mirroring de base**: réplica casi en tiempo real a Delta en OneLake, con SQL analytics endpoint. La lista de
    orígenes incluye Azure Database for PostgreSQL pero **no Amazon RDS ni Aurora**. (fuente: https://learn.microsoft.com/en-us/fabric/mirroring/overview)
18. **Costo de mirroring**: replicación gratis; almacenamiento gratis hasta 1 TB por CU; se paga OneLake si se excede o
    si la capacidad está pausada; sin capacidad encendida no replica. Retención por defecto 1 día en mirrors creados desde el portal después de mediados de junio de 2025; los anteriores, 7
    (`retentionInDays`).
    (fuente: https://learn.microsoft.com/en-us/fabric/mirroring/overview)
19. **Open mirroring** para orígenes sin conector (p. ej. DynamoDB): la aplicación escribe cambios en una landing zone
    y Fabric los fusiona en Delta. Mismo modelo de costo. (fuente: https://learn.microsoft.com/en-us/fabric/mirroring/open-mirroring)
20. **Copy job**: full, incremental por watermark o CDC; escritura append (defecto), merge, overwrite o SCD2. Reanuda
    desde la última corrida exitosa. Admite gateway on-premises o VNet. (fuente: https://learn.microsoft.com/en-us/fabric/data-factory/what-is-copy-job)
21. **Conectores de Copy job**: Amazon S3 (origen y destino, full e incremental), PostgreSQL (origen y destino; lee
    full e incremental por watermark, escribe append; sin CDC), Amazon Redshift (origen). CDC en SQL, Oracle, BigQuery,
    Snowflake, lakehouse y orígenes SAP Datasphere (ADLS, S3, GCS). DynamoDB no aparece. (fuente: https://learn.microsoft.com/en-us/fabric/data-factory/copy-job-connectors)
22. **Precio de Copy job**: full 1,5 CU-hora y incremental 3 CU-hora por unidad de throughput; la estimación fiable
    sale de la Metrics app. (fuente: https://learn.microsoft.com/en-us/fabric/data-factory/pricing-copy-job)
23. **Dataflow Gen2 CI/CD**: 12 CU por segundo hasta 10 min y 1,5 CU
    después; no CI/CD 16 CU; staging 6 CU; fast copy 1,5 CU; MDF Transforms - Core 1,0 CU por vCore-hora de Spark; VNet data gateway 4 CU mientras
    está encendido. No aplica
    a Trial. (fuente: https://learn.microsoft.com/en-us/fabric/data-factory/pricing-dataflows-gen2)
24. **Eventstream con PostgreSQL CDC** soporta Amazon RDS y Aurora PostgreSQL **accesibles públicamente**; si no, VNet
    injection. Requiere CDC (Debezium: `wal_level=logical`; usuario admin o dueño de las tablas, en ambos casos con
    `REPLICATION`; para mínimo privilegio, el dueño) y solo autenticación Basic. Dar
    nombre de slot propio: sin él se crea uno con GUID, lo que pide más permisos. Crear la
    publicación a mano evita darle superusuario. (fuente: https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/add-source-postgresql-database-change-data-capture)
25. **Eventstream**: fuentes AWS Kinesis Data Streams y MSK; mensaje 1 MB, retención máxima 90 días, entrega al menos una
    vez; usar con al menos F4. Razonamiento propio: un slot de replicación lógica abierto retiene WAL en el origen (**POR VERIFICAR** su
    efecto en la pausa automática de Aurora; ver `aws-aurora-serverless`). (fuente: https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/overview)

## Almacenamiento y consumo

26. **Lakehouse por defecto; Warehouse solo si hace falta T-SQL que escriba.** Warehouse: T-SQL con transacciones
    ACID multitabla, vistas materializadas, funciones y procedimientos; carga con `COPY INTO`, CTAS, `INSERT..SELECT`,
    pipelines o Spark. Su caso ideal son esquemas estrella y data marts curados. El SQL analytics endpoint del
    lakehouse es de solo lectura (vistas, funciones, permisos) y solo ve tablas Delta. Ambos guardan Delta en OneLake y
    usan el mismo motor SQL, así que se puede sumar uno al otro después. Casi todo Warehouse cuenta como background
    para el smoothing (práctica 4).
    Aplica cuando ningún consumidor escribe con T-SQL: la capa gold de un lakehouse basta para Direct Lake.
    (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-overview, https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehousing)
26b. **Migrar desde Synapse dedicated SQL pool** con Migration Assistant (también SQL Server y Teradata). El plan, el
    mapeo de tipos y los métodos manuales están en la skill `azure-synapse` (sección B de su `practicas.md`); aquí no
    se repiten. (fuente: https://learn.microsoft.com/en-us/fabric/data-warehouse/data-warehousing, https://learn.microsoft.com/en-us/fabric/data-warehouse/migration-assistant)
27. **V-Order apagado por defecto** en workspaces nuevos; la sesión gana sobre la propiedad de tabla; OPTIMIZE aplica
    V-Order a archivos existentes. (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/delta-optimization-and-v-order)
28. **Direct Lake** solo con capacidad Fabric (F o Trial; P en retiro); guardrails por SKU: F2-F8 300 M filas por
    tabla y 10 GB de modelo; F16 20 GB; F32 40 GB; F64 1500 M filas y tamaño ilimitado. Ningún gateway. Al pasar un
    guardrail, on OneLake falla el refresco; on SQL cae a DirectQuery si el fallback está activo. No se crea un modelo
    en otra región que el lakehouse origen; eso fija la región de la capacidad. Embed: token V2 y, con service
    principal, conexión de identidad fija (detalle en `power-bi`, `references/embedded.md`).
    (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview)
28a. **Dónde poner la RLS con Direct Lake.** La RLS del SQL analytics endpoint **no protege** en Direct Lake on
    OneLake, pero las páginas de Microsoft difieren en cómo: direct-lake-overview dice que la consulta responde sin
    aplicarla; direct-lake-security-integration dice que devuelve error. En los dos casos, no sirve. On SQL, esa RLS
    fuerza DirectQuery (o falla si el fallback está apagado). Opciones: **OneLake security** (aplica en todos los
    motores; Microsoft la recomienda) o **RLS del modelo con identidad fija** y sin permisos de item para los
    lectores. La RLS del modelo no rige para quien tiene Write (Admin, Member, Contributor) y, con SSO, el lector
    puede ir al origen y saltársela. Con OneLake security: sin relaciones bidireccionales ni backup del modelo; un
    rol por usuario. Para un embed en una app propia, la RLS sigue a la identidad efectiva del token (ver `power-bi`).
    (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-security-integration, https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview)
28b. **Mantenimiento de tablas Delta** tras cargas grandes: OPTIMIZE (opcional V-Order, ~15 % más lento al escribir),
    VACUUM y limpieza de deletion vectors. VACUUM retiene 7 días por defecto; portal y API rechazan menos de 7 (afecta
    time travel). Programable con la actividad Lakehouse Maintenance (preview) y visible en Monitoring hub.
    (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-table-maintenance)
28c. **Eventhouse** (bases KQL) para telemetría y logs: se suspende sin uso y reanuda con segundos de latencia; con
    Capacity Planner queda siempre disponible y el mínimo por defecto es 2 CU. (fuente: https://learn.microsoft.com/en-us/fabric/real-time-intelligence/eventhouse)
29. **Entornos**: Quick publica en ~5 s e instala al abrir sesión; Full tarda 3-6 min y suma 1-3 min al arranque pero
    es reproducible. Con private link, el primer job tarda ~10-15 min en crear la VNet. (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/create-and-use-environment)
30. **Secretos en notebooks vía Key Vault** con `notebookutils.credentials`; nunca en celdas ni recursos del entorno.
    (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/notebook-utilities)
31. **Starter pools solo nodo Medium**; otro tamaño o private link = arranque a demanda de 2-5 min. (fuente: https://learn.microsoft.com/en-us/fabric/data-engineering/spark-compute)

## Seguridad y gobierno

32. **Roles de workspace a grupos.** Solo Admin conecta Git y gestiona acceso; Viewer no lee por OneLake/Spark.
    (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces)
33. **OneLake security**: Grant sin Deny, deny-by-default; dentro de un rol se intersectan RLS/CLS, entre roles se unen;
    en el SQL endpoint CLS es más estricto. Shortcuts externos (S3) siempre en modo delegado. (fuente: https://learn.microsoft.com/en-us/fabric/onelake/security/data-access-control-model)
34. **Private link** de tenant o de workspace; con Block Public Internet Access no hay publish to web, Trial ni starter
    pools; el gateway on-premises no se registra (usar VNet data gateway). (fuente: https://learn.microsoft.com/en-us/fabric/security/security-private-links-overview)
34b. **Dominios** agrupan workspaces (y sus items) por área; los crea un Fabric admin; domain admins y contributors
    asignan workspaces; se delegan etiqueta por defecto y certificación. No cambian permisos ni visibilidad.
    (fuente: https://learn.microsoft.com/en-us/fabric/governance/domains)
35. **Managed private endpoints** para salir hacia orígenes privados de Azure desde Spark; solo capacidad Fabric.
    (fuente: https://learn.microsoft.com/en-us/fabric/security/security-managed-private-endpoints-overview)
36. **CMK por workspace**: tenant setting "Apply customer-managed keys", app Fabric Platform CMK con rol Key Vault
    Crypto Service Encryption User, clave RSA sin versión de 2048/3072/4096 bits (SQL database no admite 4096),
    soft-delete y purge protection. Revocar bloquea en ≤ 60 min. No en Trial. Workspace con items no soportados no
    puede activarlo. (fuente: https://learn.microsoft.com/en-us/fabric/security/workspace-customer-managed-keys)
37. **Etiquetas de sensibilidad**: requieren licencia de Purview Information Protection y, para items de Power BI, Pro
    o PPU. Herencia aguas abajo activa por defecto; etiqueta obligatoria completa solo en Power BI; la exportación
    conserva la etiqueta solo en Excel, PDF, PowerPoint y .pbix; .csv la pierde. (fuente: https://learn.microsoft.com/en-us/fabric/governance/information-protection)
38. **Tenant settings clave**: "Service principals can call Fabric public APIs", "Service principals can create
    workspaces, connections, and deployment pipelines", "Publish to web", "External data sharing", "Guest users can
    access Microsoft Fabric", "Users can access data stored in OneLake with apps external to Fabric", "Apply
    customer-managed keys", "Block Public Internet Access", "Users can use Copilot and other features powered by
    Azure OpenAI". Defaults confirmados (tenants nuevos): "Service principals can call Fabric public APIs"
    **encendido**; "Service principals can create workspaces, connections, and deployment pipelines" **apagado**;
    "Guest users can work with shared semantic models in their own tenants" **apagado**; "Allow DirectQuery
    connections to Power BI semantic models" **encendido**; Copilot **encendido** con capacidad F2+ de pago. Sin CMK
    se usan claves de Microsoft. Las páginas no dan el default de Publish to web, External data sharing, Guest users
    can access Microsoft Fabric ni el acceso a OneLake desde apps externas: **POR VERIFICAR** en el portal de admin
    del tenant al crearlo, y anotar el valor elegido.
    (fuente: https://learn.microsoft.com/en-us/fabric/admin/tenant-settings-index, https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer, https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-export-sharing, https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-onelake)
38b. **Copilot en Fabric**: encendido por defecto en tenants con capacidad de pago F2 o superior (también P); no en
    Trial. Consume CU de la capacidad, como cualquier operación, y puede llevar a throttling. Azure OpenAI de Fabric
    corre en US y en la EU Data Boundary: con la capacidad fuera de esas zonas, Copilot queda apagado salvo que el
    admin permita procesar fuera de la geografía. Se envían prompts, esquema e historial; datos de tablas solo si el
    usuario lo pide. Aplica cuando hay datos personales: acotar "Users can use Copilot…" a un grupo (tenant o
    capacidad) hasta tener la decisión escrita. Copilot de Power BI (standalone y de apps en retiro): `power-bi`,
    `references/admin-automatizacion.md` K3. (fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/copilot-fabric-overview)

## CI/CD, API y monitoreo

39. **Git integration** solo con Azure DevOps o GitHub en la nube; conectar exige Admin. Complementa a deployment
    pipelines (2 a 10 etapas, empareja items por tipo y posición). (fuente: https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration, https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines)
40. **fabric-cicd** (`pip install fabric-cicd`, Python 3.9-3.14): `FabricWorkspace` con `token_credential`,
    `publish_all_items`, `unpublish_all_orphan_items`, `parameter.yml` por entorno. Siempre despliega todo, en el
    tenant de la identidad que ejecuta. (fuente: https://microsoft.github.io/fabric-cicd/latest/)
41. **Terraform provider para Fabric** existe (workspaces y capacidades); su uso aquí: **POR VERIFICAR**. (fuente: https://learn.microsoft.com/en-us/fabric/cicd/cicd-overview, https://learn.microsoft.com/en-us/rest/api/fabric/articles/)
42. **API REST**: cuota por identidad en ventana fija de 60 s (500/min plataforma, 200/min job scheduler, 500/min LRO).
    429 `RequestBlocked` → esperar `Retry-After`; 429 `CapacityLimitExceeded` → backoff y revisar capacidad. (fuente: https://learn.microsoft.com/en-us/rest/api/fabric/articles/throttling)
43. **Monitor hub (preview)**: cada usuario ve solo items con permiso; Job runs cubre Copy job, Dataflow Gen2,
    notebook, pipeline, semantic model, Spark job definition, entre otros; no se refresca solo. (fuente: https://learn.microsoft.com/en-us/fabric/admin/monitoring-hub, https://learn.microsoft.com/en-us/fabric/admin/monitoring-hub-jobs)
