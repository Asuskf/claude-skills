<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `datos-microsoft:azure-synapse-spark`

**Apache Spark en Azure Synapse (a fondo)**

Especialista a fondo en Apache Spark de Azure Synapse Analytics. Úsala al escribir, revisar o depurar notebooks y Spark job definitions de Synapse (magics, %%configure, %run, parámetros, mssparkutils), al gestionar librerías del pool, tablas Delta y lake databases, rendimiento, credenciales (linked services, Key Vault, managed identity, DEP), lectura de S3, logs y límites de Spark, o al migrar notebooks a Fabric. Complementa azure-synapse (pools, precios, red).

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`datos-microsoft`](../../README.md) | 54 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install datos-microsoft@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "notebook de Synapse"
- "el notebook falla en el pipeline"
- "%%configure"
- "%run"
- "mssparkutils"
- "Spark job definition"
- "requirements.txt del pool"
- "workspace package"
- "%pip en pipeline"
- "OPTIMIZE"
- "Z-order"
- "VACUUM"
- "lake database"
- "versión de Delta"
- "MAXIMUM_WORKSPACE_CAPACITY_EXCEEDED"
- "cuota de vCores"
- "dynamic allocation"
- "leer S3 desde Spark"
- "S3A"
- "getSecret"
- "Log Analytics de Spark"
- "mssparkutils a notebookutils"

Para forzarla:

```text
/datos-microsoft:azure-synapse-spark notebook de Synapse
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Casos típicos (datos en AWS), Buenas prácticas (resumen; cada una con su URL en `references/practicas.md`), Cuotas, límites y costos que importan aquí, Antipatrones y errores frecuentes, Checklist de revisión, Probar sin cuenta de Azure |
| [`references/delta-metastore.md`](references/delta-metastore.md) | Delta Lake, lake database y metastore compartido |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/monitoreo-limites.md`](references/monitoreo-limites.md) | Monitoreo, límites y migración a Fabric |
| [`references/notebooks-librerias.md`](references/notebooks-librerias.md) | Notebooks, Spark job definitions y librerías |
| [`references/practicas.md`](references/practicas.md) | Buenas prácticas de Spark en Synapse (resumen) |
| [`references/rendimiento.md`](references/rendimiento.md) | Rendimiento de Spark en Synapse |
| [`references/seguridad-datos-externos.md`](references/seguridad-datos-externos.md) | Seguridad, credenciales y datos externos desde Spark |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/azure-synapse-spark.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
