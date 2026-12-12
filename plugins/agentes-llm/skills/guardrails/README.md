<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `agentes-llm:guardrails`

**Guardrails para agentes LLM**

Guardrails para agentes LLM en código propio. Cubre controles deterministas y basados en modelo antes y después del agente, del modelo y de las tools; PII; aprobación humana; límites de llamadas; middleware de LangChain (built-in y propio); la librería Guardrails AI (Guard, validators, on_fail) y su riesgo de supply chain; y archivos de reglas tipo GUARDRAILS.md, que son instrucciones y no imposición. Úsala para diseñar, revisar o depurar las defensas de un agente, elegir dónde poner cada control o decidir entre regex, clasificador, LLM juez o humano.

Los hooks y permisos de Claude Code van en `trabajo-con-agentes:buenas-practicas-claude-code`.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`agentes-llm`](../../README.md) | 0 | 2026-12-12 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install agentes-llm@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "guardrails"
- "guardarraíles"
- "moderar la salida del agente"
- "redactar PII"
- "bloquear una tool"
- "aprobación humana con middleware de LangChain"
- "prompt injection"
- "jailbreak"
- "LLM como juez"
- "limitar llamadas al modelo"
- "PIIMiddleware"
- "jump_to end"
- "Guardrails AI"
- "on_fail"
- "reask"
- "GUARDRAILS.md"

Para forzarla:

```text
/agentes-llm:guardrails guardrails
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cifras y versiones que importan, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Guardrails: prácticas con fuente |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/guardrails.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
