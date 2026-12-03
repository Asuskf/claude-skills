# Administración, REST API y automatización: Power BI

Cada práctica: regla, porqué, cómo aplicaría con datos en AWS y fuente. Leídas el 2026-11-26 (más páginas extra:
GetActivityEvents, developer settings,
Copilot y enhanced refresh releídas para resolver contradicciones). Tenant settings de exportación y XMLA siguen en
`practicas.md` G1-G3; refresco programado en B1.

## R. Refresco por API

### R1. Enhanced refresh para modelos grandes
- Regla: `POST https://api.powerbi.com/v1.0/myorg/groups/{groupId}/datasets/{datasetId}/refreshes` con cuerpo
  (`type`, `commitMode`, `objects`, `maxParallelism`, `retryCount`, `timeout`); guardar el `requestId` del header
  `Location`; consultar con `GET .../refreshes/{requestId}`; cancelar con `DELETE`.
- Defaults: `type` automatic (full, clearValues, calculate, dataOnly, automatic, defragment; `add` no),
  `commitMode` transactional, `maxParallelism` 10, `retryCount` 0, `objects` modelo entero, `applyRefreshPolicy`
  true (con partialBatch debe ser false), `timeout` 05:00:00 por intento; total con reintentos ≤ 24 h.
- Porqué: es asíncrono (202 Accepted), no necesita conexiones HTTP largas y permite refrescar por tabla o partición.
  Un solo refresco activo por modelo (otro da 400). Si llegan muchas peticiones, Power BI ejecuta una, encola la
  siguiente y **descarta** el resto sin estado consultable. `partialBatch` puede dejar el modelo vacío o parcial.
  No refresca la caché de tiles. Desalojo del modelo: error `0xC11C0020`, reintentar. En AAS el estado final es
  `succeeded`; en Power BI, `Completed`.
- Requisitos: modelo en Premium, PPU o Power BI Embedded; permiso `Dataset.ReadWrite.All`; un token de Entra con
  scope `https://analysis.windows.net/powerbi/api/.default` sirve para todas las llamadas a `api.powerbi.com`,
  incluido este refresco (`api.powerbi.com` es el host, no el recurso del token; otro recurso da 401). La frase de la
  página sobre audiencia `https://api.powerbi.com` es redacción ambigua: su propio RestApiSample usa el recurso
  `analysis.windows.net`.
- Capacidad F (releído 2026-11-27): la página sigue sin nombrarla. Dos páginas la apoyan por inferencia: "Power BI
  Premium features" lista *Asynchronous refresh* como función de Premium válida para PPU y Embedded, y `licenses`
  da "P capacity (or F capacity)" para usar las funciones de Premium. Probable que sí; **POR VERIFICAR** con un 202
  en una F2 de pruebas antes de depender de ello.
- Aplica cuando el modelo es grande o el origen se pausa: un job programado (p. ej. EventBridge Scheduler + Lambda)
  que refresque solo la partición del día de la tabla de hechos, en horario en que el origen puede despertar, con `transactional` y alerta si el estado no es `Completed`. Respeta la
  cuota de refrescos (B1 de `practicas.md`). Razonamiento propio.
- Fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/asynchronous-refresh ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/troubleshoot-rest-api ·
  https://github.com/microsoft/Analysis-Services (RestApiSample) ·
  https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-features ·
  https://learn.microsoft.com/en-us/fabric/enterprise/licenses

### R2. Cuotas de refresco por API
- Ver `practicas.md` B1 (8 al día en Pro, también por API; sin cifra fija en Premium, PPU o Fabric; XMLA sin ese
  tope).

## A. Auditoría y gobierno

### A1. Activity log con GetActivityEvents
- Regla: `GET https://api.powerbi.com/v1.0/myorg/admin/activityevents?startDateTime='...'&endDateTime='...'` con
  fechas ISO 8601 UTC **entre comillas simples**, **del mismo día UTC** y dentro de los **últimos 28 días**. Seguir
  `continuationUri`/`continuationToken` hasta que no haya más; filtrar con `$filter` por `Activity` y/o `UserId`
  (solo `eq` y `and`).
- Porqué: ventanas más largas no se aceptan; para un histórico hay que exportar a diario y guardar fuera. Máximo
  200 peticiones por hora. Admin de Fabric o SP (con SP, sin permisos de Power BI que pidan consentimiento de
  admin; los scopes `Tenant.Read.All`/`Tenant.ReadWrite.All` solo con token delegado). Una fecha mal formateada puede
  dar 401.
- Aplica cuando hace falta histórico de más de 28 días: un job diario que baje el día anterior (paginando) a S3 con cifrado y ciclo de vida; alertas sobre
  `GenerateEmbedToken`, `ExportReport`, `ExportArtifact`, `AnalyzeInExcel`, `PublishToWebReport`. El log trae
  `UserId` y `ClientIP`: son datos personales; guardar con acceso restringido y retención acotada.
- Paginación: **POR VERIFICAR** el campo de fin de serie (`lastResultSet`); la página de la API no lo describe, solo
  `continuationUri` y `continuationToken`.
- Fuente: https://learn.microsoft.com/en-us/rest/api/power-bi/admin/get-activity-events ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/troubleshoot-rest-api ·
  https://learn.microsoft.com/en-us/fabric/admin/operation-list

### A2. Auditoría en Purview
- Regla: para búsquedas puntuales, el audit log de Microsoft Purview (rol Audit Logs de Exchange Online). Por defecto
  muestra los últimos 7 días en UTC.
- Porqué: es la fuente oficial de actividades; el ID y nombre de capacidad pueden faltar (consultar en la Capacity
  Metrics app).
- Fuente: https://learn.microsoft.com/en-us/fabric/admin/track-user-activities

### A3. Scanner API (metadatos)
- Regla: habilitar SP para APIs de admin de solo lectura y los dos tenant settings de metadatos ("Enhance admin APIs
  responses with detailed metadata" y, solo si hace falta, "... with DAX and mashup expressions"). Flujo: `POST
  /admin/workspaces/getInfo` (1 a 100 workspaces; `lineage`, `datasourceDetails`, `datasetSchema`,
  `datasetExpressions`, `getArtifactUsers`) → `GET scanStatus/{scanId}` hasta terminar → `GET scanResult/{scanId}`.
- Porqué: máximo 500 peticiones por hora y 16 simultáneas; el resultado vive 24 h. Sin los settings, `datasetSchema`
  y `datasetExpressions` vuelven vacíos. Las expresiones DAX y M exponen lógica de negocio: grupo de seguridad
  dedicado.
- Aplica cuando hay orígenes aprobados: inventario periódico para detectar orígenes que no sean las vistas
  aprobadas o columnas con PII.
- Fuente: https://learn.microsoft.com/en-us/fabric/admin/metadata-scanning-setup ·
  https://learn.microsoft.com/en-us/rest/api/power-bi/admin/workspace-info-post-workspace-info ·
  https://learn.microsoft.com/en-us/rest/api/power-bi/admin/workspace-info-get-scan-result

### A4. Operaciones de auditoría útiles
- Regla: alertar por nombre exacto de operación.
- Embed: `GenerateEmbedToken`, `GenerateMultiResourceEmbedToken`. Exportación: `ExportReport`, `ExportTile`,
  `ExportArtifact`, `AnalyzeInExcel`. Publicación: `PublishToWebReport`, `DeleteEmbedCode`. Refresco:
  `RefreshDataset`, `CancelDatasetRefresh`. Admin: `ExportActivityEvents`, `GetTenantSettingsViaAdminApi`,
  `ModifyWorkspaceCapacity`. Perfiles: `CreateServicePrincipalProfile`. Copilot: `CopilotInteraction`.
- Fuente: https://learn.microsoft.com/en-us/fabric/admin/operation-list

## T. Tenant settings de desarrollo

### T1. Developer settings y sus defaults
- Regla: grupos de seguridad dedicados para cada setting que habilite service principals.
- Defaults que la página sí da (clientes nuevos): "Service principals can create workspaces, connections, and
  deployment pipelines" **apagado**; "Service principals can call Fabric public APIs" **encendido**. "Define maximum
  number of Fabric identities": si está apagado, hasta 10 000 identidades por tenant. "Block ResourceKey
  Authentication" aplica a toda la organización (no a un grupo).
- Sin default publicado (releída la página el 2026-11-27): "Embed content in apps" (apagarlo bloquea el embed por
  REST API) y "Allow service principals to create and use profiles". **POR VERIFICAR** en el portal de admin el día
  que exista el tenant; mientras, tratar ambos como cerrados y abrirlos solo al grupo del SP.
- Contradicción de nombres: el setting de APIs para SP aparece con tres nombres según la página (ver `embedded.md`
  E2). El de APIs de admin ("Allow service principals to use read-only Power BI admin APIs") es **otro** setting:
  activar solo el de usuario da 401 en `/admin/`.
- Fuente: https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/troubleshoot-rest-api

### T2. Throttling de la REST API
- Regla: tratar 429 con espera según `Retry-After`, sin reintentos agresivos; circuit breaker.
- Porqué: el límite es por usuario y ventana; la página no da cifras generales. Las peticiones pueden procesarse en
  centros de datos de otra región (aviso de residencia).
- Fuente: https://learn.microsoft.com/en-us/rest/api/power-bi/

## K. Capacidad y Copilot

### K1. Monitoreo de capacidad
- Regla: Microsoft Fabric Capacity Metrics app para consumo por operación (incluido Copilot, como "Copilot in
  Fabric"); alertas de Azure Monitor (Overload, CPU) en capacidades A.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/azure-pbie-scale-capacity ·
  https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction

### K2. Pausar y escalar la capacidad A
- Ver `embedded.md` K2: pausada no factura; desasignar workspaces antes; API ARM o PowerShell
  (`Suspend-AzPowerBIEmbeddedCapacity`, `Resume-AzPowerBIEmbeddedCapacity`). La F se pausa por Fabric (`msft-fabric`).
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/azure-pbie-pause-start

### K3. Copilot en Power BI
- Regla: antes de contar con Copilot, confirmar: capacidad de pago F2 o superior, o Premium P1 o superior (trial y
  SKU gratis no sirven; Pro o PPU solos tampoco); el setting "Users can use Copilot and other features powered by
  Azure OpenAI" a nivel tenant (viene activo por defecto); región soportada; sin nubes soberanas.
- Porqué: confirmado en la página (2026-11-26): F2+/P1+ es el mínimo. Fuera de la frontera de datos de EE. UU. o UE,
  Copilot está apagado por defecto salvo que el admin permita procesar fuera de la región: decisión de privacidad
  para datos personales. Prompt de hasta 10 000 caracteres. Misma pregunta sobre modelo sin cambios en 24 h
  responde desde caché. Tras comprar o escalar capacidad puede tardar hasta 24 h en reconocerse. Se cobra por tokens
  contra la capacidad; lo que Copilot dispara (DAX, refrescos) se cobra aparte.
- Retiro parcial (confirmado en la página): se retiran el **Copilot standalone** y el **Copilot de apps de
  workspace** (anuncio `aka.ms/PBINov26`); el Copilot dentro de informes (panel del informe) **no** se ve afectado.
- Fecha (revisado 2026-11-27): ni `copilot-introduction`, ni la página del standalone, ni la de apps dan fecha. El
  anuncio redirige al blog de la comunidad de Fabric (403 al leerlo). Fuentes secundarias que citan el aviso
  MC1546429 del Message Center hablan de **enero de 2027**, sin día. **POR VERIFICAR** en el Message Center del
  tenant; no planear nada sobre el standalone ni sobre el de apps.
- Aplica cuando hay datos personales: cualquier Copilot sobre ellos exige revisar región, minimización de datos personales y la
  preparación del modelo para IA (página `copilot-prepare-data-ai`, no leída). En embed: ver `embedded.md`.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction ·
  https://learn.microsoft.com/en-us/power-bi/explore-reports/copilot-chat-with-data-standalone ·
  https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-apps-overview

## Sin cubrir (POR VERIFICAR)

- Fabric CLI y la API REST de Fabric para automatizar workspaces (fuera de la lectura; ver `msft-fabric`).
- Planificación de capacidad para embed (`embedded-capacity-planning`). Los precios de A y F ya están en
  `practicas.md` E1.
- Página propia de tenant settings de Copilot (`service-admin-portal-copilot`).
