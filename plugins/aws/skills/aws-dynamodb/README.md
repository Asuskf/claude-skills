<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-dynamodb`

**DynamoDB**

Especialista en Amazon DynamoDB. Úsala al revisar, cambiar o depurar tablas DynamoDB en Terraform (claves, GSI, stream, TTL, PITR, KMS, deletion protection, on-demand), el código que las lee o escribe, los permisos IAM de grano fino sobre ellas o la migración de hash_key/range_key de un GSI a key_schema.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 32 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa las tablas DynamoDB"
- "agrega un GSI"
- "hash_key is deprecated"
- "migra a key_schema"
- "el stream no dispara"
- "TTL no borra"
- "throttling en DynamoDB"
- "partición caliente"
- "límite de 400 KB"
- "PITR"
- "restaurar una tabla"
- "cifrado con KMS en DynamoDB"
- "idempotencia"
- "PutItem pisa otro ítem"
- "transacciones"
- "ConsistentRead"
- "LeadingKeys"
- "que el rol solo toque sus filas"
- "contador con TTL"
- "cuánto cuesta DynamoDB"

Para forzarla:

```text
/aws:aws-dynamodb revisa las tablas DynamoDB
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y qué hacer en su lugar, Checklist de revisión, Probar sin AWS |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de DynamoDB en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-dynamodb.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
