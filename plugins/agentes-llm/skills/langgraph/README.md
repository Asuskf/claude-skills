<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `agentes-llm:langgraph`

**LangGraph**

Especialista en LangGraph (LangChain) en Python con Claude como modelo. Úsala para diseñar, escribir, revisar o depurar grafos de agentes - StateGraph, estado tipado y reducers, nodos, aristas condicionales, Send y Command, checkpointer (SQLite, Postgres), memoria y store, human-in-the-loop con interrupt y Command(resume), time travel, RetryPolicy, subgrafos y multiagente, streaming, langgraph dev y LangSmith Agent Server; y para decidir si conviene LangGraph frente a Claude Code, Claude Agent SDK, create_agent con middleware o Deep Agents. Se mantiene al día sola revisando docs.langchain.com y PyPI.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`agentes-llm`](../../README.md) | 44 | 2026-12-08 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install agentes-llm@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "langgraph"
- "grafo de agentes"
- "StateGraph"
- "checkpointer"
- "human-in-the-loop"
- "interrupt"
- "aprobación humana en el agente"
- "reanudar tras una caída"
- "multiagente con supervisor"
- "¿loop o grafo?"
- "GRAPH_RECURSION_LIMIT"
- "INVALID_CONCURRENT_GRAPH_UPDATE"
- "actualiza la skill de langgraph"

Para forzarla:

```text
/agentes-llm:langgraph langgraph
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Paso 0: ¿cambió LangGraph? (siempre, salvo que se acabe de hacer), Paso 1: refinar con lo nuevo, Paso 2: según el pedido, Checklist de revisión (los errores que más rompen grafos), Ejemplos (`ejemplos/`), Criterios fijos |
| [`ejemplos/analista_tpch.py`](ejemplos/analista_tpch.py) | script / datos de la skill |
| [`ejemplos/calculadora.py`](ejemplos/calculadora.py) | script / datos de la skill |
| [`ejemplos/patrones.py`](ejemplos/patrones.py) | script / datos de la skill |
| [`estado.json`](estado.json) | script / datos de la skill |
| [`references/BITACORA.md`](references/BITACORA.md) | Bitácora de la revisión en curso |
| [`references/REFINAMIENTOS.md`](references/REFINAMIENTOS.md) | Registro de refinamientos |
| [`references/conceptos.md`](references/conceptos.md) | LangGraph · conceptos y API (Python) |
| [`references/cuando-langgraph.md`](references/cuando-langgraph.md) | ¿LangGraph u otro harness? |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`scripts/check_updates.py`](scripts/check_updates.py) | script / datos de la skill |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/langgraph.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
