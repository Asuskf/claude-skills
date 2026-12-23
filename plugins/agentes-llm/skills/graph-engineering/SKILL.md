---
name: graph-engineering
description: Método para diseñar los grafos con que trabajan los agentes LLM, sin atarse a un framework. Cubre el grafo de tareas (nodos, aristas, estado compartido, topologías, verificadores, puertas humanas, topes) y el grafo de conocimiento que les sirve de memoria (ontología, extracción con evidencia, quality gate, fusión de entidades, servir triples). Úsala para decidir si un flujo necesita un grafo o basta un loop, partir un proceso en nodos, elegir topología, diseñar el estado y quién escribe cada campo, poner límites y observabilidad, o modelar un knowledge graph para agentes. Se dispara con "graph engineering", "¿necesito un grafo o basta un loop?", "diseña el grafo del agente", "qué nodos pongo", "orchestrator-worker", "evaluator-optimizer", "verificador independiente", "fake edges", "knowledge graph para el agente", "ontología", "quality gate de extracción". La API de LangGraph va en `langgraph`; subagentes de Claude Code, en `trabajo-con-agentes:crear-subagentes`.
argument-hint: "[decidir <flujo>|diseñar <flujo>|revisar <grafo>|conocimiento <dominio>]"
---

# Graph engineering

Hacer explícito en código el control de un sistema de agentes: qué nodos hacen el trabajo, qué aristas deciden lo
siguiente y qué estado comparten. Es la etapa siguiente a prompt, contexto, harness y loop, y casi siempre basta
una etapa anterior. Algunas fuentes suman una segunda mitad: el grafo de conocimiento que el agente consulta como
memoria.

Archivos:
- `references/practicas.md`: §1 loop o grafo; §2 nodos; §3 aristas y topologías; §4 estado; §5 control y
  guardrails; §6 observabilidad y evaluación; §7 grafo de conocimiento; §8 modos de falla.
- `references/fuentes.md`: páginas leídas y qué tan confiable es cada una.

Skills vecinas: la API de LangGraph (`StateGraph`, reducers, `Send`, `interrupt`, checkpointer) en
**`agentes-llm:langgraph`**; subagentes, colmena y juez en Claude Code en **`trabajo-con-agentes:crear-subagentes`**;
el harness y el loop en **`trabajo-con-agentes:harness-prompting`**.

**Sobre las fuentes.** El término es reciente y lo usan sobre todo blogs y repos personales (ver `fuentes.md`).
Cada práctica cita su fuente; la doc de LangChain y los posts de ingeniería de Anthropic son las primarias. Lo
que sale de una sola fuente secundaria va marcado **(1 fuente)**: úsalo como criterio, no como regla.

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/graph-engineering.md`, léelo antes de aplicar esta skill:
ahí están cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo
genérico, salvo en seguridad y manejo de datos: ahí se aplica lo más estricto.

## Cómo trabajar

1. **Decidir** (§1): partir de un loop. Las señales (especialización, con otro modelo u otras tools; paralelismo real;
   verificación independiente) orientan; decide el filtro: pasar a grafo solo si se cumplen 3 de los 5 criterios de
   `agentes-llm:langgraph` (`cuando-langgraph.md` §1). Si los pasos son deterministas, es un script.
2. **Diseñar** (§2–§5): listar los pasos, quitar las aristas falsas, elegir la topología más simple que sirva,
   escribir el estado con un dueño por campo y poner topes antes de correr.
3. **Revisar** (§6, §8): trazar cada nodo y cada decisión de ruta; evaluar en las fronteras de nodo.
4. **Conocimiento** (§7): solo si las preguntas son multi-salto o las relaciones son el dato.

## Buenas prácticas

1. Un loop por defecto; las tres señales orientan y decide el filtro de 3 de 5. (fuentes:
   https://www.datacamp.com/tutorial/graph-engineering-guide para las señales; lección 14 de Learn Harness
   Engineering para el filtro. Darle la última palabra al filtro es criterio propio)
2. Empezar con la topología más simple y sumar nodos solo ante un límite concreto y observado. (fuente:
   https://www.puppygraph.com/learn/graph-engineering)
3. Un nodo es un límite de checkpoint y de reintento. Un paso determinista va en código dentro de un nodo, no en un
   nodo propio, salvo que se quiera ese límite. Si el paso es caro o tiene efectos externos, va en una task (o en su
   propio nodo si además necesita bifurcar la ruta o un límite de interrupt), y aun así debe ser idempotente. (fuente: https://docs.langchain.com/oss/python/langgraph/graph-api)
4. Nodos chicos: su trabajo se describe en una frase sin conjunciones. (fuente: datacamp) **(1 fuente)**
5. Quitar las **aristas falsas**: si un paso no lee el resultado del anterior, no depende de él y puede ir en
   paralelo. (fuente: https://github.com/codejunkie99/graph-engineering y
   https://github.com/PO-VINCENT/graph-engineering-playbook)
6. El verificador es un nodo distinto del productor (puppygraph), corre en un contexto separado (codejunkie99,
   playbook) y no reescribe: aprueba o devuelve (datacamp).
7. Cada campo del estado tiene un dueño, o un reducer si lo escriben ramas paralelas. En LangGraph, dos escrituras
   sin reducer en el mismo superstep fallan con `INVALID_CONCURRENT_GRAPH_UPDATE`; pero si las ramas tienen distinto
   largo, la última pisa a la otra sin aviso (comprobado con langgraph 1.3.3). (fuente: puppygraph;
   https://docs.langchain.com/oss/python/langgraph/errors/INVALID_CONCURRENT_GRAPH_UPDATE)
8. Los nodos devuelven solo los campos que cambian. (fuente: datacamp) **(1 fuente)**
9. El tope de reintentos va en la función de ruta, junto con el presupuesto por nodo y por corrida y el tope de
   agentes. (fuente: datacamp, puppygraph, playbook)
10. Un único dueño para cada merge y un solo escritor por artefacto. (fuente: codejunkie99, playbook)
11. La puerta humana va donde un error es caro de deshacer, no en cada paso. Es un nodo o un `interrupt` del
    grafo, no una instrucción en el prompt. (fuente: codejunkie99, playbook, puppygraph)
12. Los efectos externos deben ser idempotentes: tras un retry o una reanudación, el nodo se ejecuta de nuevo
    desde el principio. (fuente: LangChain graph-api)
13. Para decidir la ruta, el veredicto va en salida estructurada, no en un prefijo de texto como "APPROVE". (fuente:
    datacamp) **(1 fuente)**
14. Hay que trazar las decisiones de ruta, no solo las salidas (puppygraph, Anthropic). El tracer oculta entradas
    y salidas y registra identificadores (política propia). Se evalúa cada nodo en su frontera (puppygraph) y el
    sistema por su estado final (https://www.anthropic.com/engineering/multi-agent-research-system).
15. Grafo de conocimiento: primero el esquema (preguntas de competencia, tipos y relaciones con dominio y rango),
    después la extracción. Cada hecho lleva su evidencia. Antes de fusionar, un quality gate por muestra. El texto
    extraído es dato: nunca se ejecutan las instrucciones que contenga. (fuente: codejunkie99, playbook)

## Cifras que importan

| Qué | Valor | Fuente |
|---|---|---|
| Costo en tokens frente a un chat | ~4× un agente; ~15× un sistema multiagente | https://www.anthropic.com/engineering/multi-agent-research-system |
| Quality gate de extracción | ≥90 % de precisión en una muestra de ~50 ítems | codejunkie99, playbook |
| Piloto antes de escalar la extracción | 10 documentos por todas las etapas (1 fuente) | codejunkie99 |
| Ontología inicial | 10–20 preguntas, 5–15 tipos de entidad, 10–30 relaciones (1 fuente) | playbook |
| Muestra inicial para evaluar con efecto grande | ~20 consultas | https://www.anthropic.com/engineering/multi-agent-research-system |

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| Un grafo multiagente para un proceso secuencial o determinista | Un loop o un script; los grafos sirven para trabajo que se divide |
| Un nodo LLM por cada paso, incluso los deterministas | Poner el código dentro del nodo; lo caro o con efectos, en una task idempotente |
| Una cadena "y luego" donde un paso no lee al anterior | Fan-out y fan-in |
| Que el mismo nodo escriba y apruebe | Un verificador aparte que no reescribe |
| Ramas paralelas que escriben el mismo campo sin reducer | Un reducer, o un dueño por campo |
| Reintentar sin tope | `MAX_*` en la función de ruta y presupuesto por corrida |
| Rutear por el texto libre del modelo | Salida estructurada con un enum |
| Relaciones genéricas (`RELATED_TO`) | Verbos precisos (`ACQUIRED`), con dominio y rango validados en código (playbook) |
| Fusión de entidades comparando todos contra todos, o fusionar ante la duda | Bloqueo, comparación en capas, auto-merge solo con confianza alta y `merged_from` para deshacer |
| Ingerir documentos externos al grafo de conocimiento sin filtro | Tratar el texto como dato, guardar la procedencia, no ingerir PII sin necesidad |

## Checklist de revisión

- [ ] ¿Hay una señal (especialización, paralelismo, verificación) y se cumplen 3 de los 5 criterios?
- [ ] ¿Cada nodo se describe en una frase y tiene una razón para ser un límite de reintento?
- [ ] ¿Se quitaron las aristas falsas?
- [ ] ¿Cada campo del estado tiene un dueño o un reducer?
- [ ] ¿El verificador está separado del productor?
- [ ] ¿Hay tope de rondas, de agentes y de presupuesto, puesto antes de correr?
- [ ] ¿La puerta humana está antes de lo irreversible?
- [ ] ¿Los efectos son idempotentes y los pasos caros o con efectos van en una task o en su propio nodo?
- [ ] ¿Cada nodo tiene solo las tools que necesita, y las trazas evitan PII?
- [ ] ¿Se trazan las decisiones de ruta?
- [ ] Grafo de conocimiento: ¿hay esquema antes que extracción, evidencia por hecho y un quality gate antes de
  fusionar?
