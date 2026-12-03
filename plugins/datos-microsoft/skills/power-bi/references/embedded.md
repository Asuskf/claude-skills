# Power BI Embedded en una app propia: app owns data con RLS por tenant

Cada práctica: regla, porqué, cómo aplica en una app sobre AWS y fuente. Leídas el 2026-11-26. Las prácticas E1-E5
son los fundamentos; F, C, P y K, el diseño de punta a punta.

## Arquitectura de referencia (genérica)

Lo que no cambia, sea cual sea el stack: un **backend propio** pide el embed token a Power BI con un **service
principal** y se lo entrega al navegador; el navegador nunca habla con Entra. Lo que sí se elige:

- **Dónde corre el backend**: una función (p. ej. Lambda), un contenedor (ECS, App Runner) o un servidor existente.
  Delante puede ir API Gateway, un balanceador o un CDN; si hay CDN, la ruta del token va sin caché (F6).
- **Cómo autentica al usuario**: JWT validado en el servidor (p. ej. un user pool de Cognito con un claim de tenant
  como `custom:tenant_id` y un grupo `tenant_admin`) o sesión de servidor por cookie. En ambos casos, el tenant sale
  del servidor, nunca del cliente.
- **Dónde guarda el secreto del SP**: Secrets Manager (o un almacén equivalente), leído en tiempo de ejecución con
  caché; nunca en el código, en la configuración versionada ni en el artefacto desplegado.
- **Cómo aplica la RLS**: con la identidad efectiva del embed token (`username` = el tenant), sobre un rol del
  modelo. Es la única barrera entre tenants (E4).
- **Red**: si el backend corre en una red privada, necesita salida a internet (NAT o proxy de egreso) para llegar a
  `login.microsoftonline.com` y `api.powerbi.com`.

Los ejemplos de código usan Node y el payload 2.0 de API Gateway HTTP API (29 s de timeout) solo como una de esas
combinaciones; en otro stack se adaptan los nombres, no las reglas. Modelo de los ejemplos: `dax-modelado.md`.

Orden sugerido: F1 → F2 → F3 → F4 → F5 → F6 → F7 en el backend; C1 → C5 en el front; E5 en la CSP. Quedan **POR
VERIFICAR** que no bloquean el diseño: nombre exacto del setting de APIs para SP (E2), versión vigente de
`@azure/msal-node` (F3), la cabecera de contexto si el backend corre tras un adaptador HTTP en Lambda (F1) y
Copilot en embed (último apartado). Identidad de Entra, salida a internet del backend y CSP son prerrequisitos de
despliegue, no de código.

## E. Fundamentos (validados en rondas 1 y 2)

### E1. Embed for your customers (antes practicas D1)
- Regla: usuarios externos sin licencia de Power BI, autenticación no interactiva con service principal. Capacidad
  obligatoria en producción (A, EM, P o F); los tokens de prueba gratis son solo para desarrollo.
- Porqué: es el modelo que encaja con usuarios de un proveedor de identidad propio (p. ej. Cognito) que no tienen
  cuenta de Entra. Visuales R y Python no van en app owns data. Hasta comprar capacidad aparece el banner "Free trial
  version".
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-analytics-power-bi ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity

### E2. Service principal acotado (antes practicas D2)
- Regla: app de Entra con certificado (Microsoft lo recomienda sobre secreto); grupo de seguridad dedicado; activar
  "Embed content in apps" y el setting de APIs para service principals solo para ese grupo; SP como Member o Admin
  del workspace. Sin permisos de API en Azure.
- Porqué: el SP accede a todo tenant setting habilitado para él. No sirve para My workspace ni para "embed for your
  organization". No puede iniciar sesión en el portal de Power BI. Los permisos de API delegados no se usan con SP y
  pueden dar errores difíciles.
- Aplica cuando el backend corre en AWS: certificado o secreto en Secrets Manager (`aws-secrets-manager`), nunca en
  `.tf` ni en el artefacto desplegado.
- Nombre del setting: las páginas no coinciden. `embed-service-principal` dice "Allow service principals to use
  Power BI APIs"; el tutorial `embed-sample-for-customers`, "Service principals can use Fabric APIs"; la página de
  developer settings, "Service principals can call Fabric public APIs". **POR VERIFICAR** en el portal de admin.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-sample-for-customers ·
  https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-developer

### E3. Generar el embed token (antes practicas D3)
- Regla: `GenerateToken` (V2) para informes y modelos, uno o varios; V1 solo para dashboards y tiles. Desde el
  backend. `allowEdit` falso. Identidad efectiva por usuario.
- Porqué: la vida del embed token = vida restante del token de Entra usado; reusar el mismo token de Entra acorta
  cada embed token. Hay que renovarlo antes de que caduque. No se genera para My workspace. Si modelo e informe están
  en workspaces distintos, el SP debe ser miembro de ambos. Direct Lake exige V2 (fuente: direct-lake-overview).
- RLS: con SP, la identidad es obligatoria en todo modelo con RLS. Sin `EffectiveIdentity` el token ve todo el
  modelo (solo master user). Con SSO en app owns data, solo Azure SQL Database admite DirectQuery con SSO.
- Aplica cuando la app es multi-tenant: el backend valida el JWT, toma el tenant del claim (p. ej.
  `custom:tenant_id`) y lo pone en la identidad efectiva. La ruta que emita el token va detrás del autorizador JWT o
  toma el tenant de la sesión del servidor. Timeout, reintentos y circuit breaker hacia `api.powerbi.com`.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/generate-embed-token ·
  https://learn.microsoft.com/en-us/fabric/fundamentals/direct-lake-overview

### E4. RLS, OLS y aislamiento (antes practicas D4)
- Regla: RLS dinámico en el modelo; OLS para columnas. Para muchos clientes, un workspace por cliente. Para
  soluciones nuevas, Microsoft recomienda empezar con un SP dedicado por cliente (managed identity y credenciales
  federadas cuando encajen); los perfiles de SP siguen siendo opción. RLS dentro de cada cliente.
- Porqué: asignar usuarios a roles en el servicio no afecta al embed token. En el servicio, RLS no limita a Admin,
  Member ni Contributor; pero con identidad en el embed token se aplica la RLS de esa identidad aunque el SP sea Admin
  o Member. El SP no puede ser miembro de roles. Roles aditivos. RLS no oculta columnas.
- Límites: un SP sin perfiles llega a 1 000 workspaces; hasta 100 000 perfiles por SP. Los perfiles no son
  identidades de Entra ni funcionan con la API REST de Fabric. Validar la pertenencia del cliente antes de elegir
  identidad o workspace. Direct Lake no admite perfiles de SP y un perfil no puede ser la identidad de la conexión
  Direct Lake: aislar por perfiles (caso embebido) y Direct Lake (caso a escala) no se combinan.
- Extra (notas C): un perfil no es transferible entre SP; borrar el SP en Entra borra sus perfiles. Los perfiles no
  crean una frontera criptográfica entre clientes: la separación depende de la app y de tokens bien acotados. Se
  llama con la cabecera `X-PowerBI-Profile-Id`. Si se usa managed identity, la asignada por el usuario (la del
  sistema se pierde con el recurso).
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-row-level-security ·
  https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security ·
  https://learn.microsoft.com/en-us/fabric/security/service-admin-object-level-security ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-multi-tenancy

### E5. CSP de la app (antes practicas D5)
- Regla: agregar solo `frame-src https://app.powerbi.com` (confirmar contra el `embedUrl` que devuelve la API);
  mantener `script-src 'self'` empaquetando la librería cliente, y conservar `frame-ancestors 'none'` y
  `X-Frame-Options: DENY`.
- Porqué: lo que bloquea el iframe es `default-src 'self'` sin `frame-src`. `frame-ancestors` controla quién puede
  embeber a la app, no lo que la app embebe: relajarlo abriría la app al clickjacking sin arreglar nada.
  Microsoft da `https://app.powerbi.com` como ejemplo de `frame-src` para Power BI. `powerbi.bootstrap` sin
  `embedUrl` usa ese host por defecto.
- Fuente: https://learn.microsoft.com/en-us/power-pages/security/manage-content-security-policy ·
  https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/bootstrap-better-performance

## F. Flujo completo del backend

Secuencia propuesta, cada paso con su fuente. "Razonamiento propio" marca lo que es diseño, no documentación. La
ruta del ejemplo es ilustrativa.

```
navegador (tenant_admin)           [CDN / gateway sin caché]     autenticación (JWT o sesión)     backend
  GET /api/reports/{reportId}/embed  ->  sin caché  ->  valida JWT o sesión  ->  1. claims: tenant_id, grupos
                                                                                  2. allowlist tenant_id -> {workspace, report, dataset}
                                                                                  3. token de Entra (client credentials, caché)
                                                                                  4. GET report in group -> embedUrl, datasetId
                                                                                  5. POST GenerateToken V2 (identidad = tenant_id)
  <- { reportId, embedUrl, accessToken, expiration }  (Cache-Control: no-store)
```

### F1. Ruta autenticada y claims del servidor
- Regla: la ruta del token va detrás de la validación del JWT (o de la sesión del servidor); el backend lee el
  tenant y el grupo de los claims validados, nunca de la query, del cuerpo ni de una cabecera puesta por el cliente.
  Solo `tenant_admin` obtiene token con su propio `tenant_id`. Un administrador interno sin tenant elige el tenant en
  el servidor (validado contra el mapa de F2) o usa un rol propio del modelo definido a propósito. Si no hay tenant
  válido, la ruta **falla cerrada** (403) y nunca emite un token sin identidad. Razonamiento propio.
- Porqué: el SP ve todo el workspace; la única barrera por tenant es la identidad del token (E4).
- Aplica cuando el autorizador JWT es de API Gateway HTTP API: con payload 2.0 los claims llegan en
  `requestContext.authorizer.jwt.claims` (skill `aws-api-gateway-http`). Si el backend es un servidor HTTP dentro de
  Lambda con AWS Lambda Web Adapter, el adaptador reenvía el contexto como JSON en la cabecera
  `x-amzn-request-context` (resuelto 2026-11-27):
  `JSON.parse(req.headers['x-amzn-request-context']).authorizer.jwt.claims['custom:tenant_id']`. El ejemplo de la
  guía del adaptador lee `authorizer.claims` (formato REST API v1); con HTTP API v2 la ruta lleva `jwt`. Si la
  cabecera falta o no parsea, 403. Con sesión por cookie, el tenant sale de la sesión del servidor. Razonamiento
  propio sobre la guía.
- **POR VERIFICAR** (seguridad, solo con ese adaptador): que sobrescriba un `x-amzn-request-context` enviado por el
  cliente. Si no, un cliente podría inyectar claims. Probarlo con una petición que traiga esa cabecera; si pasa,
  quitarla en el CDN o en API Gateway antes del backend.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-multi-tenancy (validar pertenencia en
  el backend antes de elegir identidad o contenido) ·
  https://aws.github.io/aws-lambda-web-adapter/features/request-context.html

### F2. Mapa tenant → contenido en el servidor
- Regla: una tabla o parámetro del servidor dice qué `reportId`, `datasetId` y `workspaceId` puede ver cada
  `tenant_id`; el `{reportId}` de la URL se valida contra ese mapa. Un 404 genérico si no corresponde.
- Porqué: los IDs no son secretos pero sí autorizan; un cliente podría probar IDs de otro informe.
- Aplica cuando el backend vive en AWS: una tabla de configuración en la base de la app o Parameter Store
  (`/<app>/<entorno>/publico/...`, ver `aws-secrets-manager`). Razonamiento propio.

### F3. Token de Entra por client credentials
- Regla: autoridad `https://login.microsoftonline.com/<tenantId>/`, scope
  `https://analysis.windows.net/powerbi/api/.default`, flujo de credenciales de cliente con **certificado**
  (Microsoft lo recomienda sobre secreto). En Node, `@azure/msal-node` con un cliente confidencial, el mismo paquete
  del sample oficial (que fija una versión mayor vieja: **POR VERIFICAR** la vigente).
- Porqué: el mismo token sirve para todas las llamadas a `api.powerbi.com` (Get Report, GenerateToken, enhanced
  refresh): `api.powerbi.com` es el host, el recurso es `analysis.windows.net/powerbi/api`. Un token emitido para
  otro recurso (p. ej. Microsoft Graph o `api.powerbi.com`) devuelve 401. El SP no usa permisos delegados: el acceso
  lo da ser Member o Admin del workspace y el tenant setting.
- **No copiar el patrón del sample de Node**: usa secreto y modo master user, con `clientSecret` y `pbiPassword` en
  `config.json`. Lo seguro: certificado (o secreto como paso intermedio) en Secrets Manager y nada de credenciales
  en archivos del repo ni del artefacto.
- Aplica cuando el backend es una Lambda: certificado (o secreto, como paso intermedio) en Secrets Manager, leído con
  la extensión de Parameters & Secrets y caché (skill `aws-secrets-manager`). `tenantId` (de Entra, no el de la app)
  y `clientId` no son secretos: variables de entorno. Validar todas las variables al arrancar.
- Caché: guardar el token de Entra en memoria fuera del handler y **pedir uno nuevo cuando le quede poca vida**,
  porque el embed token no puede durar más que el token de Entra usado (E3). Razonamiento propio sobre la regla E3.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal-certificate ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/troubleshoot-rest-api ·
  https://github.com/microsoft/PowerBI-Developer-Samples (NodeJS, Embed for your customers)

### F4. embedUrl del informe
- Regla: `GET https://api.powerbi.com/v1.0/myorg/groups/{workspaceId}/reports/{reportId}` (Reports - Get Report In
  Group) para obtener `embedUrl` y `datasetId`. Cachear por informe unos minutos.
- Porqué: el `embedUrl` es el `src` del iframe; la CSP (E5) debe cubrir su host.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/embed-report

### F5. GenerateToken V2 con identidad por tenant
- Regla: `POST https://api.powerbi.com/v1.0/myorg/GenerateToken` con el mínimo:

  ```json
  {
    "reports":  [{ "id": "<reportId>", "allowEdit": false }],
    "datasets": [{ "id": "<datasetId>" }],
    "identities": [{ "username": "<tenant_id>", "roles": ["Tenant"], "datasets": ["<datasetId>"] }],
    "lifetimeInMinutes": 30
  }
  ```

  Sin `targetWorkspaces` (no se crean ni guardan informes). Rol `Tenant` en el modelo con la regla
  `[TenantId] = USERPRINCIPALNAME()`; alternativa: `customData` + `CUSTOMDATA()` (solo modelos en la nube o AAS).
- Porqué: `username` es obligatorio en toda identidad, sin espacios, hasta 256 caracteres; `datasets` también es
  obligatorio; `roles` si el modelo lo exige (`IsEffectiveIdentityRolesRequired`); hasta 50 roles de hasta 50
  caracteres. `lifetimeInMinutes` solo acorta, nunca alarga; 0 = default. Máximo 50 informes, 50 modelos y 50
  workspaces destino por token. Respuesta: `token`, `tokenId`, `expiration` (UTC).
- Auditoría: `auditableContext` pone el valor en el registro de auditoría; `tokenId` correlaciona con el log
  `GenerateEmbedToken`. Usar el `tenant_id` (un identificador) y nunca un correo (dato personal).
- Aplica siempre: el backend registra `tokenId`, `tenant_id`, `reportId`, el `RequestId` de Power BI y el
  correlation ID de la app; **nunca** el token. El valor de `lifetimeInMinutes` es una elección de diseño, no un
  dato oficial.
- Fuente: https://learn.microsoft.com/en-us/rest/api/power-bi/embed-token/generate-token ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-troubleshoot

### F6. Respuesta al navegador
- Regla: devolver solo `{ reportId, embedUrl, accessToken, expiration }` con `Cache-Control: no-store`; si hay un
  CDN delante (p. ej. CloudFront, skill `aws-cloudfront-waf`), la ruta del token sin caché.
- Porqué: un token cacheado por el CDN podría servirse a otro tenant. Razonamiento propio.

### F7. Llamadas salientes resilientes dentro del timeout
- Regla: tres llamadas en serie (Entra, Get Report, GenerateToken), cada una con timeout corto, reintento con backoff
  solo ante 429/5xx (respetando `Retry-After`) y circuit breaker; presupuesto total por debajo del timeout del
  backend y del de lo que haya delante (p. ej. 29 s en API Gateway HTTP API).
- Porqué: la API de Power BI limita llamadas por usuario y devuelve 429 con `Retry-After`. Timeout, reintento y
  circuit breaker en toda llamada externa. Razonamiento propio sobre los tiempos. (El caso `preferClientRouting=true` → 307 con `Location` es para
  timeouts de import/export y no aplica a este flujo.)
- Red: un backend en subred privada sin NAT no llega a `login.microsoftonline.com` ni a `api.powerbi.com`: hace
  falta salida a internet (NAT o proxy de egreso).
- Fuente: https://learn.microsoft.com/en-us/rest/api/power-bi/ ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/troubleshoot-rest-api

## C. Front: SDK `powerbi-client`

### C1. Empaquetar el SDK y embeber
- Regla: instalar `powerbi-client` por npm y empaquetarlo con la app (sin CDN, por `script-src 'self'`). Config:

  ```js
  const config = {
    type: 'report',
    id: reportId,
    embedUrl,
    accessToken,
    tokenType: models.TokenType.Embed,   // Aad solo para "embed for your organization"
    permissions: models.Permissions.Read,
    settings: { panes: { filters: { visible: false } } } // ajuste de UI, no de seguridad
  };
  const report = powerbi.embed(contenedor, config);
  ```

- Porqué: `IReportLoadConfiguration` admite además `filters`, `slicers`, `pageName`, `bookmark`, `theme`,
  `viewMode` y `contrastMode`. `permissions` acepta Read, ReadWrite, Copy, Create y All: para clientes, solo Read;
  `permissions` solo funciona si el embed token lo permite (con `allowEdit: false`, no hay edición).
- `settings.panes` (confirmado 2026-11-27): `bookmarks`, `fields`, `filters`, `pageNavigation`, `selection`,
  `syncSlicers` y `visualizations`, con `visible` (y `expanded` en fields, filters y visualizations). `panes`
  reemplaza a `filterPaneEnabled` y `navContentPaneEnabled`: no mezclarlos. `hideErrors: true` permite mostrar
  errores propios (C3). `theme` y `contrastMode` juntos: gana el contraste. El idioma (`localeSettings`) no cambia
  tras cargar.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/embed-report ·
  https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/ ·
  https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/configure-report-settings

### C2. Bootstrap mientras llega el token
- Regla: `powerbi.bootstrap(contenedor, { type: 'report' })` al abrir la página y `powerbi.embed` con el mismo
  contenedor cuando el backend responda; `powerbi.reset(contenedor)` para cambiar de tipo o layout.
- Porqué: adelanta la carga del iframe (desde SDK 2.9.0). No sirve para paginados.
- Aplica cuando el backend o la base tienen arranque en frío (función serverless, base con pausa): tapa parte de
  esa espera.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/bootstrap-better-performance

### C3. Eventos
- Regla: `report.on('loaded')` antes de llamar APIs del informe; `report.on('rendered')` para medir; `report.on
  ('error', e => ...)` siempre; `report.off(nombre)` al desmontar. `visualRendered` solo si hace falta (hay que
  activarlo con `visualRenderedEvents: true`).
- Porqué: el error trae `message`, `detailedMessage`, `errorCode`, `level` y `technicalDetails.requestId` (para
  soporte). Otros eventos: `pageChanged`, `dataSelected` (no con slicers de rango ni relativos),
  `selectionChanged`, `buttonClicked`, `visualClicked`, `saved`, `exportDataCompleted`.
- Aplica siempre: enviar al backend `errorCode` y `requestId` con el correlation ID de la app; nunca el token.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/handle-events

### C4. Filtros por código: comodidad, no seguridad
- Regla: `report.updateFilters(models.FiltersOperations.Replace, [...])` / `getFilters()` para preseleccionar vistas
  (tienda, categoría de producto, periodo). Tipos: Basic (`In`, `NotIn`, `All`), Advanced (hasta dos condiciones),
  TopN (solo visual), RelativeDate, RelativeTime. Niveles: informe, página, visual. `displaySettings.isLockedInViewMode`
  e `isHiddenInViewMode` para bloquear u ocultar.
- Porqué: IncludeExclude y Tuple no están soportados. Un filtro puesto desde JavaScript lo controla el navegador:
  **la separación por tenant la da solo la RLS del token**, nunca un filtro por `TenantId` en el cliente. La guía
  de troubleshooting lo respalda: quien tiene lectura del modelo ve todo su esquema y datos, y las únicas vías para
  limitarlo son RLS, OLS o separar modelos.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/control-report-filters ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-troubleshoot

### C5. Renovar el token antes de que expire
- Regla: guardar `expiration`; un `setInterval` (el ejemplo oficial: cada 30 s) compara con un margen (el ejemplo:
  10 min), pide un token nuevo al mismo endpoint y llama `report.setAccessToken(nuevo)`. Escuchar
  `visibilitychange` y revisar al volver a la pestaña.
- Porqué: los navegadores frenan los timers en pestañas ocultas. El hook `accessTokenProvider` es solo para embed for
  your organization; en app owns data la renovación es manual. Los márgenes del ejemplo no son un valor oficial.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/refresh-token

### C6. Visual, dashboard y paginado
- Regla: el SDK también embebe un visual suelto, dashboards (V1, `GenerateTokenInGroup`) y paginados. Preferir
  informe o visual con V2.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/

## P. Paginados embebidos

### P1. Paginado en app owns data
- Regla: solo con service principal (sin master user), con capacidad, sin PPU. Config `IPaginatedReportLoadConfiguration`
  con `type: 'report'`, `tokenType: Embed`, `parameterValues` para parámetros de informe (`rp:`), y
  `settings.commands.parameterPanel` (`enabled`, `expanded`).
- Porqué: no admite `bootstrap`, parámetros multivalor, eventos de cliente (`loaded`, `rendered`) ni
  `setAccessToken`: para renovar el token hay que **recargar** el paginado. Tampoco push datasets. Con modelo
  semántico como origen: tenant setting "Allow XMLA endpoints and Analyze in Excel with on-premises datasets"
  activo (hoy "... semantic models", `practicas.md` G3), XMLA en Read Only o Read Write en la capacidad, el `datasetId` en el token con `xmlaPermissions: "ReadOnly"`, informe y
  modelo en workspaces de capacidad, y quien genera el token con permiso Write en ambos. En el token, la identidad de
  un paginado usa `reports` (solo para paginados).
- Aplica cuando se embebe un paginado (p. ej. una factura o un resumen de pedidos imprimible): el token debe incluir
  la identidad por tenant también para el modelo; el `lifetimeInMinutes` debe cubrir el tiempo de lectura porque no
  se renueva en caliente.
- Fuente: https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/embed-paginated-report ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-paginated-reports ·
  https://learn.microsoft.com/en-us/rest/api/power-bi/embed-token/generate-token

## K. Capacidad para embed

### K1. SKU y equivalencias
- Regla: A (Power BI Embedded, por hora, sin compromiso, escala y pausa), EM (mensual con compromiso anual), P (en
  retiro), F (Fabric). F8 = EM1 = A1; F16 = EM2 = A2; F32 = EM3 = A3; F64 = P1 = A4; hasta F1024 = P5 = A8. F2 y
  F4 no tienen equivalente en Power BI.
- Porqué: el límite de memoria es por ítem, no acumulado. "Secure URL embedding" no funciona con A.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-capacity

### K2. Escalar y pausar la capacidad A
- Regla: escalar solo verticalmente (A); autoescala con la API ARM de Power BI Embedded (`Capacities - Update`)
  desde un runbook disparado por alertas de Azure Monitor (Overload, CPU). Pausar (`Suspend`) cuando no se usa:
  pausada no factura; reanudar (`Resume`) vuelve a facturar.
- Porqué: escalar puede cortar el servicio un momento. Pausar puede dejar contenido no disponible: desasignar los
  workspaces antes. Con la capacidad pausada el informe abierto falla con `OpenConnectionError` o
  `ExplorationContainer_FailedToLoadModel_DefaultDetails`. Un enhanced refresh en curso queda InProgress hasta 6 h y
  se reanuda si la capacidad vuelve a tiempo. La pausa de F se documenta aparte (`msft-fabric`).
- Aplica cuando la app solo se usa en horario laboral: pausar la A de noche ahorra; la app debe mostrar un mensaje
  propio cuando el SDK devuelve esos errores. Si el runbook desasigna los workspaces antes de `Suspend`, el de
  `Resume` debe **reasignarlos** con el SP (`Groups - AssignToCapacity`): si no, quedan en capacidad compartida
  (banner "Free trial version" y 403 al generar tokens). Si no se desasignan, la app ve `OpenConnectionError`
  mientras esté pausada. Razonamiento sobre pause-start y troubleshoot-rest-api.
- Precio de lista (East US, 2026-11-27): A1 1,0081 USD/h (≈ 736 USD/mes 24/7); 12 h × 22 días laborables ≈ 266 USD.
  Tabla completa y comparación con F en `practicas.md` E1. Razonamiento propio sobre el horario.
- Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/azure-pbie-pause-start ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/azure-pbie-scale-capacity ·
  https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-troubleshoot ·
  https://learn.microsoft.com/en-us/power-bi/connect-data/asynchronous-refresh

## X. Errores comunes

| Síntoma | Causa probable | Arreglo | Fuente |
|---|---|---|---|
| 401 al pedir datos con token del SP | Token de Entra para otro recurso (Graph, o `api.powerbi.com` tomado como recurso); SP fuera del grupo del tenant setting | Scope `https://analysis.windows.net/powerbi/api/.default` para todas las llamadas; revisar grupo | troubleshoot-rest-api |
| 401 en APIs `/admin/` con SP | Solo está activo el setting de APIs de usuario | Activar el de APIs de admin de solo lectura | troubleshoot-rest-api |
| 403 `TokenExpired` | Token de Entra o embed token vencido | Renovar (C5); en el backend, token de Entra nuevo | troubleshoot-rest-api, embedded-troubleshoot |
| 403 al generar tokens en capacidad compartida | Se agotaron los tokens de prueba | Asignar el workspace a una capacidad | troubleshoot-rest-api |
| GenerateToken falla con identidad | Falta `username`, `roles` o `datasets`, o el modelo no admite identidad | Ver `IsEffectiveIdentityRequired` y `IsEffectiveIdentityRolesRequired` del modelo | embedded-troubleshoot |
| `LoadReportFailed` 403 | `reportId` no coincide con el token | Mismo ID en config y token | embedded-troubleshoot |
| `LoadReportFailed` 403 "Couldn't resolve cluster" | Tipo de token equivocado (Aad vs Embed) o token malo | `tokenType: Embed` | embedded-troubleshoot |
| `PowerBINotAuthorizedException` 401 | Workspace equivocado o SP sin acceso | SP Member/Admin del workspace | embedded-troubleshoot |
| Banner "Free trial version" | Workspace sin capacidad | Asignar capacidad A/EM/F | embedded-capacity |
| Iframe en blanco y error de CSP en consola | Falta `frame-src` | E5 | manage-content-security-policy |
| Un tenant ve datos de otro | Identidad tomada del cliente, o RLS por relación inactiva | F1, M6 de `dax-modelado.md` | embedded-row-level-security, relationships-active-inactive |

Siempre registrar el `RequestId` de la respuesta de Power BI y el `requestId` del error del SDK: es lo que pide
soporte. Fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-troubleshoot

## Copilot y embed

- La documentación dice que el límite de 10 000 caracteres por prompt aplica también en Power BI Embedded, pero no
  hay página oficial que diga que Copilot funcione en informes embebidos con app owns data, ni con qué identidad se
  cobra (revisado 2026-11-27: `copilot-introduction`, `configure-report-settings` y búsqueda en Learn).
- Lo que sí se deduce: el Copilot del informe exige que el workspace esté en P1+ o en una F de pago; las A no
  aparecen en los requisitos. Con una A sola, no contar con Copilot. Inferencia sobre la lista de requisitos.
- Hay respuestas de Microsoft Q&A que hablan de un "Enable Copilot" al embeber; son de comunidad, no fuente válida.
- **POR VERIFICAR** antes de prometerlo a clientes; y, si se activa, revisar región y la minimización de datos personales (los prompts van
  a Azure OpenAI). Requisitos generales en `admin-automatizacion.md` K3.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction
