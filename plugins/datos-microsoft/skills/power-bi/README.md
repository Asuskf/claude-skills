<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `datos-microsoft:power-bi`

**Power BI**

Especialista en Power BI, sobre todo con datos que viven en AWS (Aurora PostgreSQL, DynamoDB, S3) y reportes embebidos en una app propia. Úsala para embeber un reporte con app owns data (service principal, embed token, RLS por tenant), modelar (estrella, relaciones, calculation groups), Power Query, informes y paginados, elegir modo (Import, DirectQuery, Dual, Direct Lake), llegar a Aurora, DynamoDB o S3 por gateway, licencias y capacidad (Pro, PPU, F, A), PBIP y Git, refresco por API, auditoría, gobierno y Copilot.

DAX va en `dax`; Power Query y M, en `power-query`.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`datos-microsoft`](../../README.md) | 145 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install datos-microsoft@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "Power BI"
- "embeber un reporte en mi app"
- "embed token"
- "RLS por tenant"
- "powerbi-client"
- "setAccessToken"
- "gateway para Aurora"
- "Import o DirectQuery"
- "Direct Lake"
- "calculation groups"
- "DAX query view"
- "paginated"
- "PBIP"
- "XMLA"
- "enhanced refresh"
- "activity log"
- "Publish to web"
- "apps de Power BI"
- "perspectivas"
- "Copilot en Power BI"
- "capacidad A o F"
- "cuánto cuesta Power BI"

Para forzarla:

```text
/datos-microsoft:power-bi Power BI
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Referencias: cuál leer y cuándo, Casos típicos (datos en AWS), Buenas prácticas, Cuotas, límites y costos que importan aquí, Antipatrones y errores frecuentes, Checklist de revisión, Probar sin tenant de producción |
| [`references/admin-automatizacion.md`](references/admin-automatizacion.md) | Administración, REST API y automatización: Power BI |
| [`references/dax-modelado.md`](references/dax-modelado.md) | DAX y modelado avanzado: Power BI |
| [`references/embedded.md`](references/embedded.md) | Power BI Embedded en una app propia: app owns data con RLS por tenant |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/informes.md`](references/informes.md) | Informes y paginados: Power BI |
| [`references/power-query.md`](references/power-query.md) | Power Query / M: Power BI |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: Power BI |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/power-bi.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
