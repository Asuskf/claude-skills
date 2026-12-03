<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `datos-microsoft:power-query`

**Power Query**

Especialista en Power Query y M en Excel, Power BI, dataflows, Fabric y Power Platform. Úsala para conectar a orígenes, transformar y combinar datos, escribir o revisar M, conseguir y comprobar el plegado de consultas, acelerar consultas lentas, diagnosticar errores de tipos, de privacidad y del firewall, y diseñar dataflows (staging, refresco incremental, gateway, licencias).

El modelo y los modos de Power BI están en `power-bi`; DAX en `dax`; costos de Dataflow Gen2 en `msft-fabric`.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`datos-microsoft`](../../README.md) | 72 | 2026-12-02 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install datos-microsoft@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "Power Query"
- "lenguaje M"
- "editor avanzado"
- "query folding"
- "no pliega"
- "View Native Query"
- "Value.NativeQuery"
- "Formula.Firewall"
- "niveles de privacidad"
- "combinar archivos"
- "merge o append"
- "fuzzy merge"
- "unpivot"
- "try otherwise"
- "parámetros de Power Query"
- "Table.Buffer"
- "mi consulta se ejecuta varias veces"
- "Query Diagnostics"
- "dataflow"
- "refresco incremental del dataflow"
- "ODBC a ADBC"
- "conector personalizado"
- "The key didn't match any rows"

Para forzarla:

```text
/datos-microsoft:power-query Power Query
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Cómo trabajar una consulta, Reglas que más fallan, Elegir la herramienta, Límites que importan, Antipatrones, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: Power Query |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/power-query.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
