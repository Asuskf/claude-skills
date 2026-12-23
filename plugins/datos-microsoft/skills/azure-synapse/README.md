<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `datos-microsoft:azure-synapse`

**Azure Synapse Analytics**

Especialista en Azure Synapse Analytics. Úsala para decidir si Synapse sirve o si conviene Microsoft Fabric para analizar fuera de AWS datos que viven en S3, Aurora PostgreSQL o DynamoDB, y para revisar un diseño Synapse - dedicated SQL pool (DWU, pausa, distribución, columnstore, workload management), serverless SQL pool (OPENROWSET, CETAS, costo por TB), pipelines y data flows, copia desde S3, managed VNet, DEP, trusted services, cifrado (CMK, TDE), RBAC, monitoreo, CI/CD y migración a Fabric. Spark a fondo en azure-synapse-spark.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`datos-microsoft`](../../README.md) | 49 | 2026-12-22 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install datos-microsoft@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "¿usamos Synapse?"
- "Synapse o Fabric"
- "Synapse está deprecado"
- "migrar el dedicated pool a Fabric"
- "hash o replicate"
- "columnstore lento"
- "data skew"
- "pausar el pool"
- "cuánto cuesta Synapse"
- "costo por TB de serverless"
- "OPENROWSET"
- "CETAS"
- "copiar de S3 a ADLS"
- "access key de S3"
- "managed VNet"
- "exfiltración"
- "trusted services"
- "TDE"
- "CMK"
- "versión de Spark"
- "Synapse RBAC"
- "workspace_publish"

Para forzarla:

```text
/datos-microsoft:azure-synapse ¿usamos Synapse?
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Estado del servicio y casos típicos, Buenas prácticas, Cuotas, límites y costos que importan aquí, Antipatrones y errores frecuentes, Checklist de revisión, Probar sin cuenta de Azure |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: Azure Synapse Analytics |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/azure-synapse.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
