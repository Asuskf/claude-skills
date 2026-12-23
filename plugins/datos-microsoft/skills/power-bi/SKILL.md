---
name: power-bi
description: Especialista en Power BI, sobre todo con datos que viven en AWS (Aurora PostgreSQL, DynamoDB, S3) y reportes embebidos en una app propia. Úsala para embeber un reporte con app owns data (service principal, embed token, RLS por tenant), modelar (estrella, relaciones, calculation groups), informes y paginados, elegir modo (Import, DirectQuery, Dual, Direct Lake), llegar a Aurora, DynamoDB o S3 por gateway, licencias y capacidad (Pro, PPU, F, A), PBIP y Git, refresco por API, auditoría, gobierno y Copilot. Se dispara con "Power BI", "embeber un reporte en mi app", "embed token", "RLS por tenant", "powerbi-client", "setAccessToken", "gateway para Aurora", "Import o DirectQuery", "Direct Lake", "calculation groups", "DAX query view", "paginated", "PBIP", "XMLA", "enhanced refresh", "activity log", "Publish to web", "apps de Power BI", "perspectivas", "Copilot en Power BI", "capacidad A o F", "cuánto cuesta Power BI". DAX va en `dax`; Power Query y M, en `power-query`.
---

# Power BI

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/power-bi.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Lo esencial está aquí; el detalle y la fuente de cada práctica, en `references/`. Lo no verificado dice
**POR VERIFICAR**. Páginas leídas: `references/fuentes.md`.

## Referencias: cuál leer y cuándo

| Léela cuando… | Archivo | Qué trae |
|---|---|---|
| Vas a implementar el embed en tu app o revisar su seguridad | `references/embedded.md` | Arquitectura genérica y flujo de punta a punta (backend propio → Entra → GenerateToken V2 con el tenant del JWT), `powerbi-client`, renovación del token, paginados, capacidad A y pausa, tabla de errores |
| Eliges modo de almacenamiento, gateway, licencia o ciclo de vida | `references/practicas.md` | Import/DirectQuery/Dual/Direct Lake, refresco, gateways y conectores de AWS, licencias y SKU, PBIP/Git, pipelines, tenant settings de exportación, XMLA, rendimiento |
| Diseñas el modelo (para escribir o corregir medidas, carga antes la skill `dax`) | `references/dax-modelado.md` | Estrella, relaciones (RLS solo por activas), role-playing, M2M, fechas, jerarquías, perspectivas; CALCULATE, variables, iteradores, time intelligence, calculation groups, UDF, DAX query view |
| Escribes consultas de Power Query para Power BI (lo general está en la skill `power-query`) | `references/power-query.md` | Query folding y cómo verificarlo, SQL nativo parametrizado, parámetros, privacidad y firewall, diagnóstico |
| Diseñas o distribuyes informes | `references/informes.md` | Temas, bookmarks, drillthrough, tooltips, accesibilidad, paginados, apps y alertas |
| Automatizas o administras el tenant | `references/admin-automatizacion.md` | Enhanced refresh, activity log, scanner API, operaciones de auditoría, developer settings, Copilot |

Lo que es de Fabric (capacidad F y CU, pausa de F, OneLake y shortcuts a S3, mirroring, RLS de OneLake, Git a nivel
de workspace) vive en `msft-fabric`; la alternativa Synapse, en `azure-synapse`; el lenguaje DAX en sí (funciones,
contextos, consultas, UDF), en `dax`; Power Query y M en general, en `power-query`. Aquí solo lo que toca a Power BI.

## Casos típicos (datos en AWS)

Usos candidatos cuando los datos viven en Aurora PostgreSQL, DynamoDB o S3, en subredes privadas:

| Caso típico | Cómo encajaría | Lo que pesa |
|---|---|---|
| Panel interno de ventas agregadas | Import desde Aurora por gateway, refresco programado de madrugada. Con solo Pro: PBIP en el repo y publicar desde Desktop | Gateway en una VM Windows siempre encendida + NAT. Cada refresco despierta Aurora Serverless (mín. 0 ACU). Git y deployment pipelines exigen capacidad (o PPU para pipelines). Tras 2 meses sin visitas se pausa el refresco |
| Reporte embebido para el `tenant_admin` de cada cliente en tu app | *Embed for your customers* (app owns data): el backend pide un embed token con identidad efectiva = su tenant (RLS). Ver `embedded.md` | Exige capacidad F o A (no por usuario). Certificado de Entra en Secrets Manager. CSP y salida a internet del backend |
| Analítica de eventos a escala | Exportar a S3 en Parquet/Delta, shortcut de OneLake a S3 y modelo Direct Lake (`msft-fabric`) | Sin gateway ni carga sobre Aurora. Exige capacidad Fabric; egreso de S3 según `msft-fabric` 10c. Direct Lake no admite perfiles de SP: no combina con aislar el caso 2 por perfiles. Sin conector oficial de DynamoDB: exportar a S3 |
| Export de datos a Excel para clientes | Analyze in Excel o export con conexión en vivo | **No** funciona con app owns data ni con usuarios externos al tenant |

### Por qué hace falta un gateway para una base en VPC privada
El servicio de Power BI corre en Azure y no ve la VPC. Desktop puede conectar desde un equipo con acceso, pero el
refresco en el servicio necesita una ruta. Opciones, de menor a mayor esfuerzo de red:
1. **On-premises data gateway** (modo estándar) en una EC2 Windows de la subred privada. Solo usa conexiones
   salientes; no abre puertos de entrada. Necesita NAT. Los conectores Amazon Athena
   (driver ODBC) y Amazon Redshift privado también pasan por aquí: no son "sin gateway".
2. **VNet data gateway** en una VNet de Azure + VPN o ExpressRoute hacia la VPC. Microsoft lo gestiona (sin VM),
   pero exige capacidad P, F o A4+ y consume CU de esa capacidad. PostgreSQL, Amazon S3 y Amazon Redshift están en
   su lista de orígenes.
3. **Sin gateway**: llevar los datos a S3 y leerlos desde Fabric con Direct Lake (no admite gateway de ningún tipo).
4. Endpoint público de Aurora: **descartado** por seguridad (rompe el aislamiento de la VPC privada).

## Buenas prácticas

1. **Import por defecto**; DirectQuery solo si latencia, tamaño o gobierno lo exigen. Aurora con pausa automática no
   aguanta DirectQuery: cada visual la despierta. (fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-directquery-about)
2. **Esquema estrella**: dimensiones (p. ej. producto, cliente, tienda, fecha) y hechos (p. ej. `Ventas` por
   línea de pedido). Una tabla de fecha por rol. (fuente: https://learn.microsoft.com/en-us/power-bi/guidance/star-schema)
3. **Medidas explícitas en DAX**, no implícitas: controlan la agregación y son lo que ve Analyze in Excel. (fuente: star-schema)
4. **Dual para dimensiones compartidas** en modelos compuestos; acepta que la caché pueda quedar desfasada. (fuente: https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-storage-mode)
5. **Refresco incremental** con `RangeStart`/`RangeEnd`; `=` solo en uno de los dos filtros, o se duplican filas.
   El filtro debe llegar al origen, plegado o dentro del SQL nativo; con datos en tiempo real debe plegar. (fuentes: https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-configure · incremental-refresh-overview)
6. **Reducir el modelo**: quitar columnas sin uso, desactivar Auto date/time, columnas en Power Query y no en DAX. (fuente: https://learn.microsoft.com/en-us/power-bi/guidance/import-modeling-data-reduction)
7. **Gateway en clúster** de al menos 2 miembros, misma versión, en máquinas distintas; quitar o deshabilitar los
   miembros caídos. (fuente: https://learn.microsoft.com/en-us/data-integration/gateway/service-gateway-high-availability-clusters)
8. **Clave de recuperación del gateway en Secrets Manager**: Microsoft no puede recuperarla. (fuente: https://learn.microsoft.com/en-us/data-integration/gateway/service-gateway-install)
9. **TLS hacia PostgreSQL**: el conector avisa si la conexión no va cifrada; confiar la CA de RDS en la máquina del
   gateway. (fuente: https://learn.microsoft.com/en-us/power-query/connectors/postgresql)
10. **Usuario de BD de solo lectura** para Power BI, sobre vistas sin nombres ni correos. Datos personales fuera del
    modelo: identificadores, no datos. Razonamiento propio.
11. **App owns data con service principal y certificado**, no master user ni secreto; tenant settings solo para un
    grupo de seguridad dedicado; sin permisos de API en Azure. Detalle: `embedded.md` E2. (fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-service-principal)
12. **Embed token en el backend, mínimo y por tenant**: GenerateToken V2 con los IDs exactos, `allowEdit` falso e
    identidad = el tenant del JWT validado en el servidor (p. ej. `custom:tenant_id` de Cognito); nunca del cliente.
    Detalle: `embedded.md` E3, F1-F5. (fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/generate-embed-token)
13. **RLS por tenant en el modelo** (`[TenantId] = USERPRINCIPALNAME()`), aplicada por la identidad del embed
    token: con SP es obligatoria y rige aunque el SP sea Admin. No confundir con la RLS del modelo en el servicio
    (no rige para Admin, Member ni Contributor) ni con la del SQL endpoint en Direct Lake (`msft-fabric` BP 11).
    Detalle: `embedded.md` E4. (fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embedded-row-level-security)
14. **Si los clientes crecen, un SP dedicado por cliente** (perfiles de SP como opción, pero no con Direct Lake).
    (fuente: https://learn.microsoft.com/en-us/power-bi/developer/embedded/embed-multi-tenancy)
15. **Renovar el token antes de que caduque**; su vida = la vida restante del token de Entra usado. (fuente: generate-embed-token)
16. **OLS para columnas sensibles**; RLS no oculta columnas, y perspectivas o audiencias de app no son seguridad.
    (fuente: https://learn.microsoft.com/en-us/fabric/security/service-admin-object-level-security)
17. **PBIP + TMDL en Git**, sin `.pbi/localSettings.json` ni `.pbi/cache.abf`; UTF-8 sin BOM. (fuente: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
18. **Deployment pipelines** Dev → Test → Prod (cada etapa, workspace Premium o PPU); promover, no republicar a mano. (fuente: https://learn.microsoft.com/en-us/fabric/cicd/deployment-pipelines/intro-to-deployment-pipelines)
19. **Tenant settings de exportación cerrados**: Publish to web apagado, .csv acotado (no lleva etiqueta),
    Analyze in Excel solo a grupos. (fuente: https://learn.microsoft.com/en-us/fabric/admin/service-admin-portal-export-sharing)
20. **XMLA en solo lectura** salvo para el despliegue; escribir por XMLA impide bajar el .pbix. (fuente: https://learn.microsoft.com/en-us/fabric/enterprise/powerbi/service-premium-connect-tools)
21. **Llamadas a la API de Power BI con timeout, reintento y circuit breaker** y correlation ID. Razonamiento propio.

## Cuotas, límites y costos que importan aquí

| Dato | Valor | Fuente |
|---|---|---|
| Refrescos programados | Pro (compartida): 8/día; PPU, Premium, Fabric: 48/día; por XMLA sin ese tope | refresh-data, service-premium-connect-tools |
| Duración de refresco | < 2 h compartida; 5 h Premium | refresh-data |
| Modelo en capacidad compartida (Pro) | 1 GB; 10 GB de almacenamiento por usuario | service-features-license-type |
| Memoria por modelo | F2 3 GB; F64 25 GB; F1024 400 GB | service-premium-what-is, direct-lake-overview |
| Direct Lake | F2–F8: 300 M filas y 10 GB de modelo; F64: 1 500 M filas, sin límite de modelo (resto de SKU en `msft-fabric`) | direct-lake-overview |
| DirectQuery | 1 M de filas por paso intermedio; 4 min por consulta; 10 conexiones por origen en Pro | desktop-directquery-about |
| Gateway | hasta 10 miembros por clúster; recomendado 8 núcleos, 8 GB, Windows Server 2019/2022/2025, SSD | gateway HA, gateway install |
| VNet data gateway | capacidad P, F o A4+ (F8+ recomendado); 1 000 orígenes por usuario | vnet/overview |
| Service principal | 1 000 workspaces sin perfiles; 100 000 perfiles por SP | embed-multi-tenancy |
| Ver contenido sin licencia | solo en P o F64+; por debajo (y en toda A), cada visor necesita Pro o PPU. Embed for your customers: sin licencia de usuario final | embedded-capacity, licenses |
| Equivalencias | F8 = A1 = EM1; F64 = A4 = P1 | embedded-capacity, licenses |
| Integración Git / deployment pipelines | Git: capacidad Fabric (o P). Pipelines: workspace Premium por etapa (o PPU). Con solo Pro, ninguno | git-get-started, get-started-with-deployment-pipelines |
| Refresco programado inactivo | se pausa tras 2 meses sin visitas a reportes del modelo (las embebidas cuentan) | refresh-data |
| Embed token V2 | ≤ 50 informes, 50 modelos, 50 workspaces; `username` ≤ 256 sin espacios; `lifetimeInMinutes` solo acorta | generate-token (REST) |
| Activity log / scanner | GetActivityEvents: mismo día UTC, últimos 28 días, 200 pet./h. Scanner: 500/h, 16 simultáneas, resultado 24 h | get-activity-events, workspace-info |
| Enhanced refresh | 1 activo por modelo; 5 h por intento, ≤ 24 h con reintentos; Premium, PPU o Embedded. En F: probable (inferencia), **POR VERIFICAR** | asynchronous-refresh, service-premium-features |
| Copilot | F2+ o P1+ de pago; Pro/PPU no bastan; standalone y de apps en retiro (sin fecha oficial en Learn) | copilot-introduction |
| Pro / PPU | 14 / 24 USD por usuario al mes, pago anual (página de marketing) | microsoft.com pricing |
| SKU A (East US, lista, por hora) | A1 1,0081; A2 2,0081; A3 4,0242; A4 8,0565 USD. A1 24/7 ≈ 736 USD/mes; pausada no factura | Retail Prices API 2026-11-27 |
| SKU F (East US, lista) | 0,18 USD por CU-hora (F2 ≈ 263 USD/mes 24/7); overage, reserva y egreso de AWS en `msft-fabric` | `msft-fabric` prácticas 10 y 10c |
| EC2 Windows del gateway + NAT | NAT ≈ 36,5 USD/mes con su EIP (≈ 73 con alta disponibilidad) + 0,045 USD/GB (us-east-1, Price List API, vía `aws-vpc`); la EC2: **POR VERIFICAR** | — |

## Antipatrones y errores frecuentes

Cada uno con lo que se hace en su lugar.

- DirectQuery contra Aurora con pausa automática (la base nunca duerme) → Import con refresco programado.
- Abrir Aurora a internet para que el servicio la vea → gateway en la VPC o export a S3 (ver arriba).
- Gateway de un solo nodo, en modo personal o en un equipo que se apaga → clúster estándar de 2+ miembros.
- Embed token pedido desde el navegador, o con el tenant de un parámetro del cliente → backend, tenant del JWT.
- Token sin `EffectiveIdentity` en un modelo con RLS → identidad siempre; sin tenant válido, 403.
- Asignar el SP a roles de RLS (no se puede) → la RLS la da la identidad efectiva del token.
- Publish to web con datos personales (queda público) → apagarlo en tenant settings; embed con token.
- Secreto del SP en `.tf`, `.env` o en el artefacto desplegado → certificado en Secrets Manager.
- Tokens de prueba gratis en producción (banner "Free trial version") → asignar capacidad F o A al workspace.
- Editar `report.json` o archivos sin esquema del PBIP fuera de Desktop → editar en Desktop o en TMDL.
- Filtrar por tenant con `updateFilters` en el navegador → RLS en el token; y nunca cachear el token en el CDN.
- RLS en una dimensión que llega a los hechos solo por relaciones inactivas → relación activa a cada hecho.
- `FILTER` sobre tablas enteras, `IF(ISBLANK(...), 0)` e `IFERROR` en medidas → filtros booleanos y BLANK.
- Perspectivas, jerarquías o audiencias de app para ocultar datos (no son seguridad) → RLS u OLS.

## Checklist de revisión

- [ ] Modo de almacenamiento justificado; nada de DirectQuery sobre Aurora pausable.
- [ ] Ruta de red decidida (gateway en clúster, VNet gateway o S3/Direct Lake) y su costo anotado.
- [ ] Usuario de BD de solo lectura, TLS verificado, vistas sin PII.
- [ ] SP con certificado, en grupo de seguridad dedicado; certificado en Secrets Manager.
- [ ] Embed token V2 en backend, ítems mínimos, `EffectiveIdentity` desde el JWT validado, renovación antes de caducar.
- [ ] RLS (y OLS si aplica) probado con "View as role" y con un token por tenant.
- [ ] Capacidad F o A asignada al workspace de producción; nada en My workspace.
- [ ] CSP: solo se agrega `frame-src https://app.powerbi.com` (confirmar con el `embedUrl` de la API); `frame-ancestors 'none'` y `X-Frame-Options: DENY` se quedan.
- [ ] Tenant settings de exportación revisados; Publish to web apagado.
- [ ] PBIP en Git sin caché local; deployment pipeline con reglas por etapa.
- [ ] Llamadas a la API con timeout, reintento, circuit breaker y correlation ID.
- [ ] Modelo: RLS de `Tenant` llega a cada hecho por relaciones activas; medidas explícitas; sin BLANK→0 ni IFERROR; medidas probadas en DAX query view.
- [ ] Power Query: consultas que pliegan (View Native Query), SQL nativo solo con `Value.NativeQuery` y usuario de solo lectura, sin Fast Combine.
- [ ] Informe: alt text, orden de tabulación, contraste ≥ 4,5:1, color no como único canal; tema JSON en el repo.
- [ ] Embed: scope `https://analysis.windows.net/powerbi/api/.default` (también para enhanced refresh), ruta del token detrás del JWT y que falle cerrada sin tenant, mapa `tenant_id` → informe en el servidor, `Cache-Control: no-store`, token nunca en logs; renovación con `setAccessToken` (paginado: recarga).
- [ ] Automatización: enhanced refresh con `transactional` y estado vigilado; activity log diario (mismo día UTC, 28 días) a S3 con acceso restringido.
- [ ] Copilot solo con F2+/P1+ (una A sola no aparece en los requisitos), región revisada y sin depender del standalone ni del de apps (en retiro).

## Probar sin tenant de producción

- Power BI Desktop (gratis) contra un Postgres local con datos sintéticos; guardar como PBIP y revisar el TMDL en
  Git; probar roles con "View as role"; medir con Performance Analyzer.
- Embed tokens, gateway y capacidad solo con un tenant real (tokens de prueba gratis solo para desarrollo).
