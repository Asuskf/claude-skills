<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-bedrock-kb`

**Bedrock, Knowledge Base y S3 Vectors**

Especialista en Amazon Bedrock y en Knowledge Bases sobre S3 Vectors. Úsala al revisar, cambiar o depurar una KB, su data source, el índice de S3 Vectors, el rol de la KB o los permisos Bedrock de un agente en Terraform; al elegir modelo, ID e inference profile para un LLM juez o evaluador; o al planear cuotas, caché y costo de tokens.

o global.", "AccessDenied en InvokeModel", "ThrottlingException de Bedrock", "cuota de tokens", "burndown", "prompt caching", "Converse o InvokeModel", "batch inference", "Guardrails", "logging de invocaciones", "Managed Knowledge Base", "Titan v2 1024", "cuánto cuesta Bedrock".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 33 | 2027-09-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa la knowledge base"
- "la ingesta falla"
- "metadata too large"
- "AMAZON_BEDROCK_TEXT"
- "sincroniza la KB"
- "StartIngestionJob"
- "Retrieve no devuelve nada"
- "chunking de la KB"
- "reranking"
- "¿qué modelo uso para el juez?"
- "modelo Legacy"
- "Opus 5.5"

Para forzarla:

```text
/aws:aws-bedrock-kb revisa la knowledge base
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Qué no se prueba en un emulador |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: Bedrock, Knowledge Bases y S3 Vectors |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-bedrock-kb.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
