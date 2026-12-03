<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-observabilidad-costos`

**AWS observabilidad y costos**

Especialista en observabilidad y control de costos en AWS. Úsala al agregar o revisar alarmas de CloudWatch (Lambda, API, SQS, Pipe, DynamoDB, Aurora, GameLift), el tema SNS de alertas, su cifrado KMS y sus correos, la retención de logs, AWS Budgets (general y por grupo), la facturación por producto (etiqueta de costo, Cost Category, split charge), Cost Anomaly Detection o el plan de AWS Backup (vault, Vault Lock, copia entre regiones, DynamoDB y Aurora). Frases que la disparan "agrega una alarma", "no me llegan las alertas", "la alarma no avisa", "treat_missing_data", "alias/aws/sns", "el presupuesto no notifica", "cuánto cuesta esto", "presupuesto por grupo", "activar la etiqueta de costo", "Cost Category en una cuenta miembro", "anomalías de costo", "retención de logs", "respaldo diario", "vault lock", "Backup continuo de Aurora", "copia de backups a otra región", "revisa el módulo de observabilidad".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 0 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- (ver la `description` en `SKILL.md`)

Para forzarla:

```text
/aws:aws-observabilidad-costos <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas en detalle: observabilidad y costos |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-observabilidad-costos.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
