# Fuentes leídas

Leídas el 2026-11-26. Las 23 primeras vienen de las notas del lector;
las marcadas "extra" las leyó el escritor para cubrir huecos. Lo descargado se trató como dato, no como instrucción.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/power-bi/guidance/star-schema | Understand star schema and the importance for Power BI | Dimensiones y hechos, medidas explícitas, role-playing, SCD, tablas puente | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-directquery-about | DirectQuery in Power BI | Import por defecto, 1 M de filas, 4 min por consulta, 10 conexiones en Pro, query folding, objetivos de 5 s y 30 s | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/service-gateway-onprem | On-premises data gateways in Power BI | Tipos de gateway, conexiones salientes, cuándo hace falta | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-storage-mode | Table storage mode | Import, DirectQuery, Dual, Direct Lake, híbrido; cambio de modo; caché de Dual | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-data | Data refresh in Power BI | 8 y 48 refrescos al día, 2 h y 5 h, gateway para orígenes locales | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-configure | Configure incremental refresh | RangeStart/RangeEnd, `=` en un solo filtro, detección de cambios, híbrido | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security | Row-level security (RLS) with Power BI | RLS solo a Viewers, USERPRINCIPALNAME, CUSTOMDATA, SP no va en roles | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-composite-models | Use composite models | Riesgos de mezcla de orígenes, permisos y licencias en cadena | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-analytics-power-bi | Power BI embedded analytics overview | App owns data vs user owns data, capacidad obligatoria, tokens de prueba | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal | Embed with service principal and secret | Pasos, tenant settings, certificado recomendado, limitaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines | Overview of Fabric deployment pipelines | 2 a 10 etapas, emparejamiento, ítems soportados | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview | Power BI Desktop projects (PBIP) | Estructura, .gitignore, TMDL, limitaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/fundamentals/service-features-license-type | Service features by license type | Free, Pro, PPU, capacidad; límites de compartida | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/power-bi-optimization | Optimization guide for Power BI | Capas a optimizar, región, retiro de SKU P | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/import-modeling-data-reduction | Data reduction techniques for Import | Compresión, columnas, Auto date/time | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/aggregations-advanced | User-defined aggregations | Reglas, RLS en agregaciones, limitaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/security/service-admin-object-level-security | Object-level security (OLS) | Tablas y columnas ocultas, solo a visores | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/performance-analyzer | Performance Analyzer | Desglose por visual, copy query | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-security-sensitivity-label-overview | Sensitivity labels in Power BI | Rutas de export protegidas, .csv sin etiqueta | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/monitor-report-performance | Monitor report performance | Herramientas de monitoreo, Capacity Metrics app | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity | Capacity and SKUs in embedded analytics | Equivalencias F/A/EM/P, licencia de visor bajo F64 | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-what-is | What is Power BI Premium? | Memoria por SKU, render 225 s, autoscale, throttling | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-row-level-security | Security in embedded analytics | RLS, OLS, aislamiento por workspace; roles del servicio no afectan al token | 2026-11-26 |
| https://learn.microsoft.com/en-us/data-integration/gateway/service-gateway-high-availability-clusters | Gateway HA clusters and load balancing (extra) | Hasta 10 miembros, primario, misma versión, umbrales CPU/memoria | 2026-11-26 |
| https://learn.microsoft.com/en-us/data-integration/gateway/service-gateway-install | Install an on-premises data gateway (extra) | Requisitos mínimos y recomendados, clave de recuperación, sin Private Link, región | 2026-11-26 |
| https://learn.microsoft.com/en-us/data-integration/vnet/overview | What is a VNet data gateway (extra) | Capacidad P/F/A4+, 1 000 orígenes, región, limitaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/data-integration/vnet/use-data-gateways-sources-power-bi | Use VNet data gateway in Power BI (extra) | Escenarios por VPN/ExpressRoute; PostgreSQL, Amazon S3, Redshift en la lista | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview | Direct Lake overview (extra) | OneLake vs SQL, guardrails por SKU, sin gateway, embed token V2, misma región | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/generate-embed-token | Generate an embed token (extra) | V2 vs V1, vida del token, EffectiveIdentity, limitaciones SSO | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-multi-tenancy | Service principal profiles for multitenancy (extra) | 1 000 workspaces, 100 000 perfiles, perfiles no son identidades de Entra | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration | Overview of Fabric Git integration (extra) | Proveedores en la nube, informes y modelos soportados | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-export-sharing | Export and sharing tenant settings (extra) | Publish to web, Excel, .csv, Analyze in Excel, suscripciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-connect-tools | XMLA endpoint (extra) | Solo lectura por defecto, read-write, settings, SP sin roles, auditoría, sin .pbix tras escribir | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/collaborate-share/office-integration/service-analyze-in-excel | Analyze in Excel (extra; la URL corta redirige aquí) | Requisitos, 500 000 filas, 2 GB, no app owns data ni externos | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/connectors/postgresql | Power Query PostgreSQL connector (extra) | Import/DirectQuery, autenticación, Npgsql en gateway, cifrado, timeout 10 min | 2026-11-26 |
| https://www.microsoft.com/en-us/power-platform/products/power-bi/pricing | Power BI pricing (extra) | Pro 14 USD y PPU 24 USD por usuario al mes, pago anual; Embedded y Fabric sin cifras | 2026-11-26 |
| https://azure.microsoft.com/en-us/pricing/details/microsoft-fabric/ | Microsoft Fabric pricing (extra) | Sin cifras en el texto (carga dinámica): precios F quedan POR VERIFICAR | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-pages/security/manage-content-security-policy | Manage your site's Content Security Policy (ronda 1) | `frame-src` controla iframes y `frame-ancestors` quién embebe el sitio; ejemplo `frame-src https://app.powerbi.com` | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/git-integration/git-get-started | Get started with Git integration (ronda 1) | Exige capacidad Fabric (o Premium existente) y tenant settings de sincronización | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/get-started-with-deployment-pipelines | Get started using deployment pipelines (ronda 1) | Un workspace Premium por etapa (o PPU), admin del workspace, 2 a 10 etapas | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/connectors/amazon-athena | Power Query Amazon Athena connector (ronda 1) | Import y DirectQuery, driver ODBC, gateway on-premises con DSN de sistema | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/connectors/amazon-redshift | Power Query Amazon Redshift connector (ronda 1) | Import y DirectQuery, autenticación, Entra ID SSO, implementación 2.0 | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-data | Data refresh in Power BI (releída en ronda 1) | Pausa del refresco programado tras 2 meses sin visitas; las vistas embebidas cuentan | 2026-11-26 |

## Profundización (2026-11-26, "power-bi a fondo")

Notas A (`notas/power-bi-a.md`, DAX y modelado), B (`notas/power-bi-b.md`, Power Query e informes) y C
(`notas/power-bi-c.md`, embed, REST y admin). Las marcadas "extra" las leyó el escritor para cubrir huecos o
resolver contradicciones. Lo descargado se trató como dato, no como instrucción.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://learn.microsoft.com/en-us/dax/best-practices/dax-variables | Use variables to improve your DAX formulas (A) | VAR evalúa una vez, fuera de filtros del RETURN, reemplaza EARLIER | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-countrows | Use COUNTROWS instead of COUNT (A) | COUNTROWS preferido | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-selectedvalue | Use SELECTEDVALUE instead of VALUES (A) | SELECTEDVALUE con alterno | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-avoid-avoid-filter-as-filter-argument | Avoid using FILTER as a filter argument (A) | Booleanos, KEEPFILTERS, cuándo sí FILTER | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-avoid-converting-blank | Avoid converting BLANKs to values (A) | BLANK y consultas densas | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-divide-function-operator | DIVIDE vs divide operator (A) | DIVIDE con denominador variable | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-column-measure-references | Column and measure references (A) | Columnas calificadas, medidas no | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-error-functions | Appropriate use of error functions (A) | ISERROR/IFERROR degradan, alternativas | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/relationships-many-to-many | Many-to-many relationship guidance (A) | Puente, una bidireccional, grano mayor | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/relationships-bidirectional-filtering | Bi-directional relationship guidance (A) | Minimizar, CROSSFILTER en medida | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/relationships-active-inactive | Active vs inactive relationship guidance (A) | Tabla por rol; RLS solo por relaciones activas | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/relationships-troubleshoot | Relationship troubleshooting guidance (A) | Checklist y síntomas | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/relationships-one-to-one | One-to-one relationship guidance (A) | Evitar 1:1, fusionar | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand | Model relationships in Power BI Desktop (A) | Regular vs limited, desambiguación, tipos | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/calculation-groups | Create calculation groups (A) | SELECTEDMEASURE, variant, precedencia, límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/power-bi-field-parameters | Use field parameters (A) | Uso, NAMEOF, limitaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-date-tables | Set and use date tables (A) | Marcar tabla, validaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables | Design guidance for date tables (A) | CALENDAR, CALENDARAUTO, clonar por rol | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/dax-overview | DAX overview (A) | Contextos, iteradores, tipos, herramientas | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-user-defined-functions | Use DAX user-defined functions (A) | Sintaxis, val/expr, límites, OLS no se transfiere; ejemplo mal formado | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/var-dax | VAR keyword (A) | Reglas de nombre y ámbito | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-time-intelligence | Implement time-based calculations (A) | Clásica vs calendarios (preview), límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/dax/calculate-function-dax | CALCULATE function (A) | Filtros, modificadores, transición de contexto | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view | DAX query view (extra) | DEFINE/EVALUATE, CodeLens, DAXQueries en PBIP, 15 MB, 1 M valores, 99 999 filas en web | 2026-11-26 |
| https://learn.microsoft.com/en-us/training/modules/optimize-semantic-model-performance/3-optimize-dax | Optimize DAX calculations (extra, módulo de training) | Variables, FILTER vs booleano, iteradores, patrones caros, mover cálculos al origen | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/query-diagnostics | Query diagnostics (B) | Uso, columnas, límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/power-query-what-is-power-query | What is Power Query (B) | Hosts, Desktop vs Online | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/query-folding-basics | Query folding basics (B) | Completo, parcial, ninguno; verificación | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/privacy-levels | Privacy levels (B) | Niveles, Fast Combine | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/data-privacy-firewall | Data Privacy Firewall (B) | Particiones, errores Formula.Firewall | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/step-folding-indicators | Query folding indicators (B) | Cinco indicadores, solo Online | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/query-folding-examples | Query folding examples (B) | 361/184/31 s; operadores locales | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/query-diagnostics-folding | Folding with Query Diagnostics (B) | Ver la consulta enviada | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/security-best-practices-power-query | Security best practices for Power Query (B) | Parámetros, cifrado, nativas, diagnósticos | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-query/power-query-query-parameters | Parameters, Power Query (extra) | Propiedades, sugeridos, step/function argument, listas solo Online | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/power-query-folding | Query folding guidance (B) | DirectQuery debe plegar, Value.NativeQuery, incremental sin SQL nativo | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/power-query-referenced-queries | Referencing Power Query queries (B) | Re-ejecución, dataflow intermedio | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/power-query-background-refresh | Disable background refresh (B) | 1 000 filas de vista previa | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-bookmarks | Report bookmarks (B) | Qué guarda, Data, grupos | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-drillthrough | Report page drillthrough (B) | Pasos, cross-report | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-tooltips | Report tooltips (B) | Limitaciones, lector de pantalla | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-report-themes | Report themes (B) | Tema base y personalizado, colores | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/ | Guidance documentation (B) | Índice de guías | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/report-page-tooltips | Report page tooltips guidance (B) | 320 × 240 px, ocultar página | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/report-drillthrough | Drillthrough guidance (B) | Recomendaciones | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/report-paginated-or-power-bi | When to use paginated reports (B) | Criterios, capacidades exclusivas | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/report-paginated-data-retrieval | Paginated data retrieval (B) | Orígenes, caché 10 min, no es frontera de seguridad | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/paginated-report-cascading-parameter | Cascading parameters (B) | Patrones, procedimientos con gateway | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/guidance/report-paginated-blank-page | Avoid blank pages (B) | Ancho, altura, ConsumeContainerWhitespace | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-overview | Overview of accessibility (extra) | WCAG 2.1, EN 301 549 | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports | Design reports for accessibility (extra) | Alt text 250, tab order, 4,5:1, marcadores, checklist | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/paginated-reports/paginated-reports-report-builder-power-bi | What are paginated reports (extra) | Licencia igual a informes, Report Builder gratis, exportes, suscripciones, límites | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity | Capacity and SKUs in embedded (C, releída) | Equivalencias A/EM/P/F, Post Import con SP | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal | Embed with SP and secret (C, releída) | Pasos, limitaciones, nombre del setting | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-row-level-security | Security in embedded analytics (C, releída) | Escenarios, roles del servicio no afectan | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-multi-tenancy | SP profiles for multitenancy (C, releída) | Perfiles no transferibles, X-PowerBI-Profile-Id, sin frontera criptográfica | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/generate-embed-token | Generate an embed token (C, releída) | V2/V1, vida, datasourceIdentities | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/asynchronous-refresh | Enhanced refresh (C + extra) | Endpoints, defaults, 24 h, 6 h InProgress; sin mención de F | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/ | Power BI embedded Client APIs (C) | Índice del SDK | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/refresh-token | Refresh the access token (C) | setAccessToken, 30 s / 10 min, visibilitychange | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/handle-events | Handle events (C) | Eventos e IError | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/control-report-filters | Use filters (C) | Tipos, operaciones, niveles | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/bootstrap-better-performance | Bootstrap (C) | bootstrap/embed/reset, no paginados | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/metadata-scanning-setup | Metadata scanning setup (C) | Dos tenant settings | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer | Developer admin settings (C + extra) | Defaults: crear workspaces OFF, Fabric public APIs ON; 10 000 identidades | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/track-user-activities | Track user activities (C) | Purview, 7 días por defecto | 2026-11-26 |
| https://learn.microsoft.com/en-us/fabric/admin/operation-list | Operation list (C) | Operaciones de embed, export, admin | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction | Copilot for Power BI overview (C + extra) | F2+/P1+, retiro standalone y apps, 10 000 caracteres, región | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/power-bi/ | Power BI REST APIs (C) | Grupos de operaciones, 429 + Retry-After | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/power-bi/admin/workspace-info-post-workspace-info | Scanner PostWorkspaceInfo (C) | 1-100 workspaces, 500/h, 16 simultáneas | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/power-bi/admin/workspace-info-get-scan-result | Scanner GetScanResult (C) | 24 h, 500/h | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/azure-pbie-scale-capacity | Scale Embedded capacity (C) | Vertical, runbook, métricas | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-analytics-power-bi | Embedded analytics overview (C, releída) | Customers vs organization, R/Python | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/embed-paginated-report | Embed a paginated report, JS (extra) | IPaginatedReportLoadConfiguration, parameterValues, sin bootstrap ni multivalor | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-paginated-reports | Embed paginated reports (extra) | Solo SP, sin PPU, XMLA ReadOnly, sin eventos ni setAccessToken | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/power-bi/admin/get-activity-events | Admin - Get Activity Events (extra) | Mismo día UTC, 28 días, comillas, continuationToken, 200/h | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/azure-pbie-pause-start | Pause and start Embedded capacity (extra) | Pausa sin factura, desasignar workspaces, Suspend/Resume | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-sample-for-customers | Embed content for your customers (extra) | Parámetros, SP vs master user, nombre del setting | 2026-11-26 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/embed-report | Embed a report, JS (extra) | IReportLoadConfiguration, permissions, tokenType | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal-certificate | Embed with SP and certificate (extra) | Scope `.../powerbi/api/.default`, autoridad por tenant | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/troubleshoot-rest-api | Troubleshoot REST APIs (extra) | 401 por audiencia y settings, 403 TokenExpired, preferClientRouting | 2026-11-26 |
| https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-troubleshoot | Troubleshoot embedded app (extra) | Errores de identidad efectiva, tabla de IError, RequestId | 2026-11-26 |
| https://learn.microsoft.com/en-us/rest/api/power-bi/embed-token/generate-token | Embed Token - Generate Token (extra) | Cuerpo V2, lifetimeInMinutes, username ≤ 256, 50 roles, auditableContext, tokenId | 2026-11-26 |
| https://github.com/microsoft/PowerBI-Developer-Samples | Power BI Developer Samples (ronda 1 de profundización, vía validador) | Sample Node usa `@azure/msal-node` y recurso `analysis.windows.net/powerbi/api`; trae secreto y master user en `config.json` (antipatrón) | 2026-11-26 |
| https://github.com/microsoft/Analysis-Services | RestApiSample (ronda 1 de profundización, vía validador) | El sample que enlaza enhanced refresh usa el recurso `analysis.windows.net/powerbi/api` | 2026-11-26 |

## Refinamiento (2026-11-27)

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://prices.azure.com/api/retail/prices | Azure Retail Prices API (filtros `Power BI Embedded` y `Microsoft Fabric`, `eastus`, `Consumption`) | A1-A6 por hora; 0,18 USD/CU-h de F y medidor del VNet gateway en CU | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/enterprise/licenses | Microsoft Fabric licenses | A/EM solo ítems de Power BI; app owns data con F (cualquiera), A/EM o P; "P capacity (or F capacity)" para funciones Premium | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-features | Power BI Premium features | Asynchronous refresh como función de Premium (PPU y Embedded) | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-what-is | What is Power BI Premium? (relectura) | Conexiones DirectQuery por modelo (N8), paralelismo de refresco, trial F4 o F64 | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/asynchronous-refresh | Enhanced refresh (relectura) | Sigue sin nombrar F | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction | Copilot for Power BI overview (relectura) | Retiro sin fecha; Copilot de informe exige P1+ o F de pago | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/explore-reports/copilot-chat-with-data-standalone | Standalone Copilot (preview) | Retiro sin fecha | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-apps-overview | Copilot for Power BI apps | Retiro del de apps sin fecha; solo workspace apps | 2026-11-27 |
| https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer | Developer admin settings (relectura) | "Embed content in apps" sin default publicado | 2026-11-27 |
| https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/configure-report-settings | Configure embedded report settings | `settings.panes`, `hideErrors`, theme vs contrastMode, locale | 2026-11-27 |
| https://aws.github.io/aws-lambda-web-adapter/features/request-context.html | Lambda Web Adapter: request context | Cabecera `x-amzn-request-context` con el contexto y el autorizador | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/power-bi-personalize-visuals | Personalize visuals | Perspectivas por TMDL, no son seguridad, límites | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-dimensional-model-report | Tutorial: dimensional model to report | Crear jerarquías en Model view, ocultar claves | 2026-11-27 |
| https://learn.microsoft.com/en-us/analysis-services/tabular-models/hierarchies-ssas-tabular | Hierarchies in tabular models | Una tabla, sin medidas, no son seguridad (aplica a Power BI Premium) | 2026-11-27 |
| https://learn.microsoft.com/en-us/dax/understanding-functions-for-parent-child-hierarchies-in-dax | Parent-child functions in DAX | PATH, PATHITEM, PATHLENGTH | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-create-distribute-apps | Publish a workspace app | Licencias, audiencias, límites, contenido oculto | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/create-reports/service-set-data-alerts | Set data alerts | Solo tiles numéricos, por refresco, 250 alertas | 2026-11-27 |
| https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-overview | Incremental refresh overview | Admite SQL nativo con `RangeStart`/`RangeEnd` en la consulta; en tiempo real debe plegar | 2026-12-22 |
| https://learn.microsoft.com/en-us/dax/best-practices/dax-user-defined-functions | DAX user-defined functions | GA desde junio de 2026, compatibilidad 1702 | 2026-12-22 |

No leído o sin respuesta: el anuncio `aka.ms/PBINov26` redirige a community.fabric.microsoft.com (403); la fecha de
enero de 2027 sale de espejos del Message Center (MC1546429), no de fuente válida. No se halló conector oficial de
DynamoDB ni página oficial de Copilot en embed. Tampoco: FAQ de capacidad de paginados, suscripciones de informes
interactivos, Fabric CLI.
