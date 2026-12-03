<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-sqs-pipes`

**SQS + EventBridge Pipes**

Especialista en la cadena stream de DynamoDB → EventBridge Pipe con filtro → SQS + DLQ → Lambda consumidora. Úsala al revisar, cambiar o depurar aws_sqs_queue, aws_pipes_pipe, el rol de la pipe, la redrive policy, el event source mapping, el handler consumidor o la alarma de la DLQ.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 35 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "la pipe no entrega"
- "no llega el mensaje a SQS"
- "filtro anything-but"
- "eventName en el filtro"
- "input_template de la pipe"
- "un campo llega vacío"
- "mensajes en la DLQ"
- "llegó a la DLQ sin error"
- "redrive de la DLQ"
- "visibility timeout"
- "subo el timeout del consumidor"
- "maxReceiveCount"
- "SQS con KMS"
- "reintentos de la pipe"
- "dead_letter_config"
- "starting position LATEST o TRIM_HORIZON"
- "procesamiento duplicado"
- "logs de EventBridge Pipes"
- "cuánto cuesta la pipe"

Para forzarla:

```text
/aws:aws-sqs-pipes la pipe no entrega
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas, Cuotas, límites y costos, Antipatrones y qué hacer en su lugar, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: SQS + EventBridge Pipes |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-sqs-pipes.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
