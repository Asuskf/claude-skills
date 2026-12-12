<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `agentes-llm:langsmith`

**LangSmith**

Especialista en LangSmith, la plataforma de LangChain para trazar, evaluar y monitorear agentes LLM. Cubre tracing (variables, regiones, @traceable, wrappers, metadata), privacidad (ocultar inputs, outputs y metadata, anonymizer, sampling), serverless y flush, OpenTelemetry, Studio con langgraph dev, evaluación offline y online (datasets, evaluadores, LLM-as-judge, experimentos), dashboards y reglas de automatización, claves de API, workspaces, retención, precios y Prompt Hub. Úsala para instrumentar una app, depurar trazas que no llegan, armar un experimento, configurar un evaluador online o revisar costos y retención.

La API de LangGraph va en `langgraph`; guardrails, en `guardrails`.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`agentes-llm`](../../README.md) | 4 | 2026-12-12 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install agentes-llm@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "LangSmith"
- "trazas de LangChain"
- "LANGSMITH_TRACING"
- "@traceable"
- "no aparecen las trazas"
- "Studio de LangSmith"
- "trazas de langgraph dev"
- "dataset de evaluación"
- "evaluate()"
- "LLM-as-judge"
- "online evaluator"
- "ocultar inputs en LangSmith"
- "retención de trazas"

Para forzarla:

```text
/agentes-llm:langsmith LangSmith
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cifras y versiones que importan, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | LangSmith: prácticas con fuente |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/langsmith.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
