<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-bedrock-agentcore`

**AgentCore Runtime y ECR**

Especialista en Amazon Bedrock AgentCore Runtime y Amazon ECR. Úsala al revisar, cambiar o depurar un runtime de agente en Terraform (aws_bedrockagentcore_agent_runtime, rol de ejecución, repositorio ECR), una Lambda despachadora que llama a InvokeAgentRuntime, o al preparar la imagen y el Dockerfile de un agente (Python, LangGraph u otro framework).

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 29 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa el runtime de AgentCore"
- "contrato del contenedor"
- "/ping y /invocations"
- "el trabajo se corta a los 15 minutos"
- "RuntimeClientError 424"
- "This runtime is not MMDSv2-enabled"
- "ValidationException al invocar"
- "MMDSv2"
- "runtimeSessionId"
- "HealthyBusy"
- "trabajo asíncrono en AgentCore"
- "PUBLIC o VPC"
- "rol de ejecución del agente"
- "versiones y endpoints"
- "qualifier"
- "V1 o V2"
- "imagen arm64"
- "exec format error"
- "push a ECR"
- "lifecycle de ECR"
- "escaneo de imágenes"
- "no veo spans del runtime"
- "cuánto cuesta AgentCore"

Para forzarla:

```text
/aws:aws-bedrock-agentcore revisa el runtime de AgentCore
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón típico, Contrato del contenedor, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Probar el contrato en local |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: AgentCore Runtime y ECR |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-bedrock-agentcore.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
