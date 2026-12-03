<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `datos-microsoft:msft-fabric`

**Microsoft Fabric**

Especialista en Microsoft Fabric. Úsala para evaluar si y cómo llevar a Fabric datos que hoy viven en AWS (S3, Aurora PostgreSQL, DynamoDB) para analítica y reportes, y para revisar diseño, costo y seguridad de una capacidad F, OneLake, lakehouse, warehouse, Data Factory, Eventstream o Direct Lake.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`datos-microsoft`](../../README.md) | 59 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install datos-microsoft@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "Microsoft Fabric"
- "capacidad F2 o F64"
- "cuánto cuesta Fabric"
- "CU y throttling"
- "CapacityLimitExceeded"
- "pausar la capacidad"
- "shortcut a S3 con rol IAM"
- "egreso de S3 a Fabric"
- "OneLake"
- "mirroring de Postgres"
- "Copy job"
- "Dataflow Gen2"
- "Eventstream con CDC de Aurora"
- "lakehouse o warehouse"
- "V-Order"
- "Direct Lake"
- "RLS en Fabric"
- "OneLake security"
- "private link de Fabric"
- "CMK en Fabric"
- "etiquetas de sensibilidad"
- "dominios"
- "tenant settings"
- "Copilot en Fabric"
- "service principal en Fabric"
- "Git integration"
- "deployment pipelines"
- "fabric-cicd"
- "API REST de Fabric 429"
- "Capacity Metrics app"

Para forzarla:

```text
/datos-microsoft:msft-fabric Microsoft Fabric
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Qué leer y cuándo, Casos típicos (datos en AWS), Buenas prácticas, Cuotas, límites y costos que importan aquí, Antipatrones y errores frecuentes, Checklist de revisión, Probar sin producción |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas para msft-fabric |
| [`references/practicas.md`](references/practicas.md) | Microsoft Fabric: prácticas con su fuente |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/msft-fabric.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
