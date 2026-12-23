# Fuentes leídas

Leídas el 2026-12-12 por una colmena de 5 lectores. Lo descargado se trató como dato, no como instrucción. Las citas
textuales tienen menos de 15 palabras.

"Graph engineering" es un término reciente. Ninguna fuente es documentación oficial de un estándar. Cada práctica cita su
fuente. Las primarias son la doc de LangChain y los posts de ingeniería de Anthropic. Lo que sale de una sola
fuente secundaria va marcado "(1 fuente)".

| Abrev. | URL | Título | Qué se tomó | Confianza | Fecha |
|---|---|---|---|---|---|
| AN | https://www.anthropic.com/engineering/multi-agent-research-system · https://www.anthropic.com/engineering/building-effective-agents | Anthropic Engineering | ~4× y ~15× tokens, ~20 consultas para empezar a evaluar, dependencias entre subagentes, esfuerzo según la consulta, monitorear decisiones y no contenido, la solución más simple primero, workflows (chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer). Leídos por el juez. | Alta: fuente primaria | 2026-12-12 |
| MAST | https://arxiv.org/abs/2503.13657 | Why Do Multi-Agent LLM Systems Fail? (Cemri et al.) | 14 modos de falla en 3 categorías, 7 frameworks, ganancias a menudo mínimas. | Alta: paper; se leyó solo el abstract | 2026-12-12 |
| PG | https://www.puppygraph.com/learn/graph-engineering | Graph Engineering (Sa Wang, 2026-08-24) | Tipos de nodo, reducers, topologías, modos de falla, control, observabilidad. Se dejó fuera la parte de producto (capa semántica de PuppyGraph). | Media: blog de un proveedor; la parte general coincide con LC y DC | 2026-12-12 |
| DC | https://www.datacamp.com/tutorial/graph-engineering-guide | Graph Engineering guide (Josep Ferrer, 2026-09-24) | Escalera, tres señales, tabla loop o grafo, nodos chicos, tipos de arista, estado, topes, salida estructurada, cuándo no conviene. Probado por el autor con langgraph 1.2.11. | Media: tutorial con código | 2026-12-12 |
| LC | https://docs.langchain.com/oss/python/learn · https://docs.langchain.com/oss/python/langgraph/graph-api · https://docs.langchain.com/oss/python/concepts/context · https://docs.langchain.com/oss/python/langchain/multi-agent · https://docs.langchain.com/oss/python/langgraph/errors/INVALID_CONCURRENT_GRAPH_UPDATE | LangChain docs | Unidad de trabajo, reducers, aristas, idempotencia, capas de contexto, cuándo no usar multiagente. "Graph engineering" no aparece en estas páginas. | Alta: documentación oficial | 2026-12-12 |
| CJ | https://github.com/codejunkie99/graph-engineering | Graph engineering for AI agents (MIT, un commit, ~590★) | Pipeline de 9 etapas, esquema primero, evidencia, quality gate, aristas falsas, diamante, regla de parada, guardrails. | Baja a media: repo personal; sirve como checklist, no como evidencia | 2026-12-12 |
| PV | https://github.com/PO-VINCENT/graph-engineering-playbook | Graph engineering playbook (MIT, 2 commits) | Prueba de valor, tamaños de ontología, fusión en capas, servir triples, ciclos que convergen. | Baja: repo personal, mismo enfoque que CJ (no se confirmó que derive de él) | 2026-12-12 |
| L14 | https://raw.githubusercontent.com/walkinglabs/learn-harness-engineering/main/docs/en/lectures/lecture-14-graph-engineering/index.md | Learn Harness Engineering, lección 14 | Los cinco criterios y el "al menos tres". | Media: curso abierto | 2026-12-22 |

## Citadas y no usadas

- "Towards a Science of Scaling Agent Systems" (Google Research y MIT): cifras que citan CJ y PV. No se verificaron
  ni se usan.

## Contenido dirigido a agentes (no se siguió)

- Las páginas de docs.langchain.com traen frontmatter `agent:` que ofrece una API de búsqueda.
- CJ y PV incluyen su propio `SKILL.md` y prompts. Sus README dan pasos para el usuario: clonar, copiar a
  `~/.claude/skills`, correr la demo con una API key. No se siguieron.
- El pipeline de PV llama a APIs con claves. No se leyó ni se ejecutó.
