<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `agentes-llm:graph-engineering`

**Graph engineering**

Método para diseñar los grafos con que trabajan los agentes LLM, sin atarse a un framework. Cubre el grafo de tareas (nodos, aristas, estado compartido, topologías, verificadores, puertas humanas, topes) y el grafo de conocimiento que les sirve de memoria (ontología, extracción con evidencia, quality gate, fusión de entidades, servir triples). Úsala para decidir si un flujo necesita un grafo o basta un loop, partir un proceso en nodos, elegir topología, diseñar el estado y quién escribe cada campo, poner límites y observabilidad, o modelar un knowledge graph para agentes.

La API de LangGraph va en `langgraph`; subagentes de Claude Code, en `trabajo-con-agentes:crear-subagentes`.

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

- "graph engineering"
- "¿necesito un grafo o basta un loop?"
- "diseña el grafo del agente"
- "qué nodos pongo"
- "orchestrator-worker"
- "evaluator-optimizer"
- "verificador independiente"
- "fake edges"
- "knowledge graph para el agente"
- "ontología"
- "quality gate de extracción"

Para forzarla:

```text
/agentes-llm:graph-engineering graph engineering
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Cómo trabajar, Buenas prácticas, Cifras que importan, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Graph engineering: prácticas con fuente |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/graph-engineering.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
