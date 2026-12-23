# Prácticas detalladas: Power BI

Cada práctica: regla, porqué, cómo aplicaría con datos en AWS y fuente. Leídas el 2026-11-26 (precios y licencias
releídos el 2026-11-27). "Aplica cuando…" dice en qué situación pesa la práctica si los datos viven en Aurora
PostgreSQL, DynamoDB o S3. Lo de Fabric
(capacidad F, OneLake, shortcuts, Git a nivel de workspace) está en la skill `msft-fabric`.

Aquí queda lo transversal (modos de almacenamiento, refresco, conexión con AWS, licencias, ciclo de vida, gobierno y
rendimiento). Lo de cada área va aparte: `dax-modelado.md`, `power-query.md`, `informes.md`, `embedded.md` y
`admin-automatizacion.md`.

## A. Modelado y modos de almacenamiento

### A1. Import por defecto
- Regla: empezar en Import; pasar a DirectQuery solo si latencia, tamaño, gobierno o arquitectura lo exigen.
- Porqué: Import usa el motor en memoria con toda la funcionalidad. DirectQuery lanza consultas por visual, tiene
  límites (1 M de filas por paso intermedio, 4 min por consulta en el servicio, texto de más de 32 764 caracteres no
  soportado) y exige query folding. Un modelo Import no se convierte entero a DirectQuery.
- Aplica cuando el origen es Aurora Serverless v2 con mínimo 0 ACU (se pausa): DirectQuery la mantendría despierta. Import con refresco
  programado fuera de horario la despierta una vez por refresco.
- Fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-directquery-about

### A2. Modos: Import, DirectQuery, Dual, Direct Lake, híbrido
- Regla: elegir el modo por tabla. Dual = cacheada y consultable en vivo, decide por consulta; úsala en dimensiones
  compartidas entre hechos Import y DirectQuery. Híbrido = Import con la última partición en DirectQuery (refresco
  incremental, Premium).
- Porqué: Dual puede dar resultados distintos si la caché está desfasada y Power BI no lo enmascara. Una tabla
  DirectQuery puede pasar a Import o Dual, pero no volver (salvo edición web o en vivo con control de versiones).
- Diagnóstico: en una traza, sin evento `DirectQuery Begin` la consulta salió de caché.
- Fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-storage-mode

### A3. Direct Lake solo con datos ya en OneLake
- Regla: Direct Lake para tablas Delta grandes en OneLake (capa gold). Dos variantes: *on OneLake* (no cae a
  DirectQuery; si pasa un guardrail, el refresco falla) y *on SQL* (cae a DirectQuery con vistas, RLS de SQL o al
  pasar un guardrail, si el fallback está activo).
- Porqué: el refresco (framing) solo copia metadatos y tarda segundos. Pero exige capacidad Fabric (F; también P1-P5, en
  retiro, y la trial FT1; no sirve con Pro ni PPU), **no funciona con ningún gateway**, el modelo debe estar en la misma región que el origen, no admite
  My workspace ni perfiles de service principal, y al embeber exige embed token V2 (con SP, conexión de identidad fija).
- Guardrails: F2-F8 1 000 archivos Parquet y row groups por tabla, 300 M filas, 10 GB de modelo, 3 GB de memoria;
  F64 5 000, 1 500 M filas, modelo sin límite, 25 GB de memoria.
- RLS: *on OneLake* la RLS del SQL analytics endpoint no protege (las páginas de Microsoft discrepan entre responder
  sin aplicarla o dar error); va en OneLake security o en el modelo con identidad fija. Tres capas distintas:
  la RLS del endpoint (no sirve aquí), la RLS del modelo en el servicio (no rige para Admin, Member ni Contributor)
  y la identidad efectiva del embed token (rige aunque el SP sea Admin; `embedded.md` E4). Detalle, contradicción y
  guardrails de F16/F32 en `msft-fabric` (práctica 28a de su `practicas.md`, BP 11 de su SKILL.md).
- Aplica cuando no se quiere gateway: es la vía sin él, exportar a S3 y leer con shortcut (ver `msft-fabric`).
- Fuente: https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview

### A4-A7. Movidas a `dax-modelado.md`
- Esquema estrella y medidas explícitas, modelos compuestos, reducir el modelo y agregaciones están ahora en
  `dax-modelado.md` (M1-M4), junto con relaciones, DAX, calculation groups y DAX query view.

## B. Refresco

### B1. Límites del refresco programado
- Regla: Pro hasta 8 por día; PPU, Premium y Fabric hasta 48. Por XMLA no hay ese tope ni el timeout programado.
  Duración: menos de 2 h en compartida, 5 h en Premium. Tras 2 meses sin visitas a ningún reporte o dashboard del
  modelo (las vistas embebidas cuentan), Power BI pausa el refresco programado y avisa al dueño.
- Porqué: el límite de compartida aplica también a la API REST: los refrescos por API cuentan en los mismos 8 (se
  reinicia a las 12:01 a. m. hora local; "Refresh now" no cuenta). En Premium, PPU o Fabric no hay cifra fija para la
  API. Las notificaciones de fallo no llegan a externos.
- Fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-data

### B2. Refresco incremental bien filtrado
- Regla: parámetros `RangeStart`/`RangeEnd` (Date/Time), `=` en uno solo de los dos filtros; el filtro
  debe llegar al origen, plegado o dentro del SQL nativo (con datos en tiempo real debe plegar). Para claves `yyyymmdd`, convertir los parámetros a entero dentro de la consulta.
- Porqué: con `=` en ambos una fila cae en dos particiones. Los borrados físicos no se detectan; solo borrado lógico.
- Aplica cuando los hechos (p. ej. `Ventas`) tienen fecha de pedido: particionar por ella y detectar cambios con una columna de auditoría
  distinta de la de partición.
- Fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-configure ·
  https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-overview

## C. Conectar con datos en AWS

### C1. Gateway on-premises para orígenes privados
- Regla: modo estándar (no personal) para orígenes compartidos, DirectQuery y alta disponibilidad. Solo usa
  conexiones salientes.
- Porqué: el servicio necesita una ruta para consultar o refrescar datos que no ve por internet.
- Aplica cuando la base está en una VPC privada: una EC2 Windows en subred privada junto a la base. Necesita salida a internet (NAT); su
  security group solo de salida y la base aceptando el SG del gateway en su puerto (5432 en PostgreSQL).
- Fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/service-gateway-onprem

### C2. Requisitos de la máquina del gateway
- Regla: recomendado 8 núcleos, 8 GB, Windows Server 2019/2022/2025 de 64 bits, SSD para spooling. Mínimo .NET
  Framework 4.8 y 4 GB de disco para logs. No en Server Core, contenedores Windows ni controlador de dominio. Siempre
  encendida, red cableada. Una sola instancia estándar por máquina.
- Porqué: si la máquina duerme o pierde red, el gateway no corre. La virtualización puede dar rendimiento irregular.
- Aplica cuando el gateway va en EC2: una instancia de tamaño acorde (**POR VERIFICAR** el tipo y su costo). El gateway solo se usa desde la
  región por defecto del tenant de Power BI. No es compatible con Private Link de Power BI activo.
- Fuente: https://learn.microsoft.com/en-us/data-integration/gateway/service-gateway-install

### C3. Alta disponibilidad: clúster
- Regla: clúster de 2 a 10 miembros en máquinas distintas, misma versión. Opcional: repartir carga y fijar umbrales
  de CPU y memoria (`CPUUtilizationPercentageThreshold`, `MemoryUtilizationPercentageThreshold`).
- Porqué: el servicio usa el primario salvo que no esté; con un miembro caído no deshabilitado se pierde rendimiento.
- Aplica cuando el gateway va en EC2: dos instancias en AZ distintas. La clave de recuperación (necesaria para sumar miembros o mover el gateway) va en
  Secrets Manager: Microsoft no puede recuperarla.
- Fuente: https://learn.microsoft.com/en-us/data-integration/gateway/service-gateway-high-availability-clusters

### C4. VNet data gateway como alternativa gestionada
- Regla: considerar VNet data gateway si ya hay VNet de Azure y VPN o ExpressRoute hacia AWS.
- Porqué: Microsoft gestiona el hardware; se inyecta en una subred de la VNet; soporta Private Link. Exige capacidad
  P, F o A4+ (F8 o más recomendado). Opera en la región de la VNet y solo desde la región de origen del tenant. Límite
  de 1 000 orígenes por usuario. Con OAuth2 no renueva tokens solo (dataflows).
- Orígenes: PostgreSQL, Amazon S3, Amazon Redshift y Amazon RDS for SQL Server aparecen en la lista para recursos
  fuera de Azure (con VPN/ExpressRoute) o públicos.
- Costo: no tiene precio propio; la Retail Prices API lo lista como consumo de CU de la capacidad ("VNet Data
  Gateway Capacity Usage", 0,18 USD/CU-h en East US). Cuántos CU consume al refrescar Power BI: **POR VERIFICAR**
  (para Dataflow Gen2, `msft-fabric` da 4 CU). Más la VNet y la VPN en ambos lados (**POR VERIFICAR**).
- Aplica cuando la organización ya tiene VNet de Azure conectada a AWS.
- Fuente: https://learn.microsoft.com/en-us/data-integration/vnet/overview ·
  https://learn.microsoft.com/en-us/data-integration/vnet/use-data-gateways-sources-power-bi ·
  https://prices.azure.com/api/retail/prices (filtro `serviceName eq 'Microsoft Fabric'`)

### C5. Conector PostgreSQL
- Regla: Import o DirectQuery; autenticación por usuario y contraseña, Entra ID o service principal. El gateway
  on-premises trae Npgsql desde junio de 2025. Conexión cifrada.
- Porqué: si la conexión no va cifrada, el conector lo avisa y deja seguir; puede hacer falta instalar la CA del
  servidor en la máquina. Timeout por defecto de comando: 10 min.
- Aplica cuando el origen es Aurora PostgreSQL: usuario de solo lectura sobre vistas sin PII; la CA de RDS en la máquina del gateway. Aurora rota el
  secreto gestionado por RDS: el usuario de Power BI debería ser propio (**POR VERIFICAR** su rotación).
- Fuente: https://learn.microsoft.com/en-us/power-query/connectors/postgresql

### C6. Otros conectores de AWS: Athena y Redshift
- Regla: Amazon Athena (consultas sobre datos en S3) y Amazon Redshift admiten Import y DirectQuery. Athena lo provee
  Amazon y usa el driver ODBC de Athena: en el servicio exige gateway on-premises con el DSN de sistema (no de
  usuario). Redshift admite Entra ID SSO.
- Porqué: son alternativas a leer Aurora directo. Si el origen es privado, siguen necesitando gateway.
- Aplica cuando hay datos en DynamoDB: no tiene conector oficial en la documentación de Power Query (no se halló): la vía es exportar a
  S3 y leer con Athena o con un shortcut de OneLake (`msft-fabric`).
- Fuente: https://learn.microsoft.com/en-us/power-query/connectors/amazon-athena ·
  https://learn.microsoft.com/en-us/power-query/connectors/amazon-redshift

## D. Embeber en una app propia (app owns data)

Movida a `embedded.md`: D1-D5 son ahora E1-E5 (mismo contenido validado), más el flujo completo del backend en
Node 24, el SDK `powerbi-client`, paginados embebidos, capacidad A y errores comunes.

## E. Licencias y capacidad

### E1. Quién necesita licencia
- Regla: Free solo para uso propio. Pro para publicar y compartir (en compartida: modelo de 1 GB, 8 refrescos,
  10 GB por usuario). PPU comparte solo con PPU salvo en capacidad Premium. En P o F64+ los usuarios Free pueden ver
  contenido compartido; por debajo de F64, cada visor necesita Pro o PPU. Embed for your customers no pide licencia al
  usuario final. Publicar contenido embebido exige Pro o PPU, salvo SP con la API de importación.
- Porqué: un workspace PPU no es lo mismo que uno de capacidad Premium. Microsoft retira los SKU P: usar F. A y EM
  solo sirven para ítems de Power BI (no lakehouse ni Direct Lake). En "embed for your organization", todas las A y
  las F < F64 piden Pro o PPU a cada visor; app owns data admite F (cualquiera), A/EM o P sin licencia del usuario.
- Precios de lista (USD, East US, sin descuentos, consultados el 2026-11-27 en la Azure Retail Prices API):
  - Pro 14 y PPU 24 por usuario al mes con pago anual (página de marketing; puede diferir).
  - A por hora: A1 1,0081; A2 2,0081; A3 4,0242; A4 8,0565; A5 16,121; A6 32,2506. A1 24/7 (730 h) ≈ 736/mes.
  - F: precio por CU-hora, overage y reserva ya verificados en `msft-fabric` (prácticas 10 y 10c de su
    `practicas.md`; egreso de AWS en 10c). Para comparar: a 0,18 USD/CU-h, F8 = 1,44/h y F64 = 11,52/h.
  - Lectura: para solo embeber, A1 (≈ F8 en cómputo) cuesta menos por hora que F8 de pago por uso; F2/F4 son más
    baratas pero no tienen equivalente A. Precio regional: recalcular en la región elegida. Razonamiento propio.
- Fuente: https://learn.microsoft.com/en-us/power-bi/fundamentals/service-features-license-type ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity ·
  https://learn.microsoft.com/en-us/fabric/enterprise/licenses ·
  https://www.microsoft.com/en-us/power-platform/products/power-bi/pricing ·
  https://prices.azure.com/api/retail/prices (filtros `serviceName eq 'Power BI Embedded'` y `'Microsoft Fabric'`,
  `armRegionName eq 'eastus'`, `priceType eq 'Consumption'`)

### E2. Límites por SKU
- Regla: dimensionar por memoria de modelo (F2 3 GB, F64 25 GB) y paralelismo de refresco; un refresco puede doblar
  la memoria del modelo. Sin autoscale, se estrangulan las operaciones interactivas.
- Conexiones DirectQuery concurrentes por modelo (nit N8, releído 2026-11-27): F2/F4 5, F8-F32 10, F64 50. No cambia
  nada mientras no haya DirectQuery sobre Aurora. Paralelismo de refresco: F2 1, F8 5, F64 40.
- Fuente: https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-what-is

## F. Ciclo de vida

### F1. PBIP y TMDL en Git
- Regla: guardar como PBIP; versionar `.Report/` y `.SemanticModel/` (TMDL); ignorar `.pbi/localSettings.json` y
  `.pbi/cache.abf`. UTF-8 sin BOM, raíz corta (260 caracteres), no en OneDrive.
- Porqué: archivos de texto diffables. No editar fuera de Desktop los archivos sin esquema (`report.json`). PBIP no
  admite etiquetas de sensibilidad ni guarda miembros de RLS.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview

### F2. Integración Git de Fabric
- Regla: Azure DevOps, GitHub o GitHub Enterprise, solo en la nube. Informes y modelos semánticos (este en preview)
  soportados; no los push datasets ni las conexiones en vivo a Analysis Services. Lo no soportado se ignora.
- Porqué: es a nivel de workspace. Exige capacidad Fabric (sirve una capacidad Power BI Premium existente) y los
  tenant settings de sincronización con Git (y con GitHub). Con licencias Pro solas no hay integración Git en el
  servicio; PBIP en un repo local sí funciona sin capacidad. Más detalle en `msft-fabric`.
- Fuente: https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration ·
  https://learn.microsoft.com/en-us/fabric/cicd/git-integration/git-get-started

### F3. Deployment pipelines
- Regla: de 2 a 10 etapas (por defecto 3). El despliegue sobrescribe ítems emparejados; un ítem sin emparejar con el
  mismo nombre se duplica.
- Porqué: cada etapa usa un workspace Premium (o PPU; si no, pide asignarlo a capacidad) y hay que ser admin del
  workspace. Con solo Pro no hay pipelines. Desde el 12 de febrero de 2026 no admiten modelos sin Enhanced Metadata.
- Fuente: https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines ·
  https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/get-started-with-deployment-pipelines

## G. Gobierno y seguridad

### G1. Tenant settings de exportación
- Regla: Publish to web apagado o "solo códigos existentes" (lo publicado no pide autenticación); revisar los
  códigos de inserción. Acotar Export to Excel, .csv, descarga de .pbix, PowerPoint/PDF e impresión a grupos.
- Porqué: Excel exportado lleva la etiqueta de sensibilidad; .csv no. La suscripción por correo a externos se puede
  apagar aparte.
- Fuente: https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-export-sharing ·
  https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-security-sensitivity-label-overview

### G2. Analyze in Excel
- Regla: exige el setting "Users can work with Power BI semantic models in Excel using a live connection", permiso Build o
  rol Contributor, y licencia (Free solo en My workspace o en P/F64+). Respeta RLS y OLS.
- Porqué: no funciona con app owns data ni con usuarios externos al tenant. Export con conexión en vivo: máx.
  500 000 filas; más de 2 GB puede fallar.
- Fuente: https://learn.microsoft.com/en-us/power-bi/collaborate-share/office-integration/service-analyze-in-excel

### G3. Endpoint XMLA
- Regla: solo lectura por defecto en la capacidad; habilitar lectura-escritura solo si se despliega por XMLA
  (Tabular Editor, SSMS, ALM Toolkit). URL `powerbi://api.powerbi.com/v1.0/myorg/<workspace>`.
- Porqué: escribir por XMLA impide bajar el .pbix. Las credenciales del origen no se fijan por XMLA. Un SP no puede
  ser miembro de roles. Contributor o más = administrador de la base. Las conexiones quedan en auditoría
  (`ConnectFromExternalApplication` y otras). Los settings "Allow XMLA endpoints and Analyze in Excel with
  on-premises semantic models" y el de Excel en vivo vienen habilitados por defecto. Ojo: la página de paginados
  embebidos llama al primero "... with on-premises datasets" (mismo setting, nombre viejo; `embedded.md` P1).
- Fuente: https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-connect-tools

### G4. Datos personales
- Regla: modelos con identificadores, no nombres ni correos; el historial de compras de un cliente persona física
  es dato personal.
- Porqué: minimización de datos personales: identificadores, no datos. Los datos quedan en la región del tenant de Power BI (**POR VERIFICAR** su
  impacto contractual). Razonamiento propio.

## H. Rendimiento

### H1. Medir antes de cambiar
- Regla: Performance Analyzer (DAX query, Direct query, Visual display, Other) en Desktop o web; Capacity Metrics app
  para la capacidad; Query Diagnostics para Power Query.
- Porqué: objetivo orientativo de menos de 5 s por visual; más de 30 s degrada el uso. Render máx. 225 s.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/performance-analyzer ·
  https://learn.microsoft.com/en-us/power-bi/guidance/monitor-report-performance ·
  https://learn.microsoft.com/en-us/power-bi/guidance/power-bi-optimization
