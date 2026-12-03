<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-lambda`

**AWS Lambda**

Especialista en AWS Lambda. Úsala al revisar, cambiar o depurar funciones Lambda - un backend web Node con Lambda Web Adapter dentro de una VPC, funciones Python detrás de API Gateway (incluidos autorizadores REQUEST) y consumidores con origen SQS. Cubre runtimes, VPC, concurrencia y maximum_concurrency, partial batch response, timeouts, memoria, arm64, logs JSON, SnapStart, capas, extensión Parameters & Secrets, AWS_LWA_*, Web Functions, cuotas y precio.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 54 | 2029-04-30 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa la Lambda"
- "el backend no arranca en Lambda"
- "Web Adapter"
- "run.sh sin permiso"
- "la extensión de secretos"
- "rotó la contraseña de Aurora"
- "el consumidor SQS reintenta"
- "batchItemFailures"
- "throttling de Lambda"
- "cold start"
- "logs en JSON"
- "qué runtime usar"
- "Lambda Web Functions"
- "cuotas de Lambda"

Para forzarla:

```text
/aws:aws-lambda revisa la Lambda
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de AWS Lambda en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-lambda.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
