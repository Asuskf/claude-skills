# Graph engineering: prácticas con fuente

Leído el 2026-12-12. Abreviaturas de fuente (URL completa en `fuentes.md`):
- **PG**: puppygraph learn.
- **DC**: datacamp tutorial.
- **AN**: posts de ingeniería de Anthropic (multi-agent-research-system, building-effective-agents).
- **LC**: docs.langchain.com.
- **CJ**: repo codejunkie99.
- **PV**: repo PO-VINCENT.

## §1. ¿Loop o grafo?

- La escalera es prompt → contexto → harness → loop → grafo. Cada etapa se justifica por un límite concreto de la
  anterior. (DC, "The AI engineering ladder")
- Por defecto, un loop. Un grafo se gana su lugar con al menos una de estas señales (DC, "Signals that a graph
  earns its keep"):
  - **especialización**: otro modelo, otras tools u otro prompt por paso;
  - **paralelismo**: trabajo que se divide de verdad;
  - **verificación independiente**: un nodo que no escribió el texto lo revisa.
- Las señales orientan; decide el filtro: se pasa a grafo solo si se cumplen 3 de los 5 criterios de
  `agentes-llm:langgraph` (`references/cuando-langgraph.md` §1), el mismo que usa
  `trabajo-con-agentes:harness-prompting`. Los criterios son de la lección 14 de Learn Harness Engineering; darles la
  última palabra es criterio propio.
- Si los pasos son deterministas, alcanza con un script. Ejemplo de DC: procesar 800 direcciones con 5 nodos
  deterministas equivale a un script de unas 40 líneas. (DC, "Loop Engineering vs Graph Engineering")
- Tres nodos poco fiables no se promedian: suman más puntos de falla. (DC)
- Regla de parada: el trabajo que se divide gana con varios agentes; el secuencial pierde. Para el secuencial, un
  solo agente. (CJ y PV, task-graphs, "The stop rule")
- No toda tarea compleja necesita varios agentes. A veces basta un agente con buenas tools y buen prompt. (LC,
  https://docs.langchain.com/oss/python/langchain/multi-agent, "Choosing a pattern")
- Cemri et al., "Why Do Multi-Agent LLM Systems Fail?" (MAST, https://arxiv.org/abs/2503.13657): en benchmarks
  populares las ganancias de los sistemas multiagente suelen ser mínimas. A partir de 150 trazas definió 14 modos
  de falla en 3 categorías, y publicó MAST-Data con 1600+ trazas anotadas de 7 frameworks.
- Buscar la solución más simple y subir la complejidad solo cuando haga falta. (AN,
  https://www.anthropic.com/engineering/building-effective-agents)
- Dominios con mucho contexto compartido o muchas dependencias entre subagentes no son buenos candidatos para un
  sistema multiagente. (AN, https://www.anthropic.com/engineering/multi-agent-research-system)
- El centro del diseño multiagente es la ingeniería de contexto: qué ve cada agente. LC compara los patrones
  (subagents, handoffs, router, skills, custom workflow) por llamadas y tokens. (LC multi-agent)
- El grafo de tareas modela el control. El grafo de conocimiento (§7), que incluye recuperación tipo GraphRAG,
  modela la memoria. Para PG y DC, graph engineering es solo lo primero; CJ y PV suman lo segundo.

## §2. Nodos

- Tipos de nodo: llamada al LLM, función determinista, router, verificador, aprobación humana. (PG, "Core
  components")
- Un nodo es un límite de checkpoint y de reintento. Un parseo, un retrieval o una cadena fija de tools no
  necesita nodo propio, salvo que se quiera ese límite. LC ofrece una tabla para elegir entre función dentro del
  nodo, task, subgrafo o nodo. (LC graph-api, "Choose the unit of work")
- Excepción: si el paso es caro o tiene efectos externos (cobro, envío), va en una task, que no se repite al
  reanudar. Va en su propio nodo si además necesita bifurcar la ruta o un límite de interrupt. Aun así debe ser
  idempotente. Lo que corre dentro de un nodo se ejecuta de nuevo cada vez que el nodo se reejecuta. (LC graph-api)
- Cada nodo recibe solo las tools que necesita (mínimo privilegio, política propia). El ruteo de AN manda cada
  caso a su proceso, prompt y tools (building-effective-agents).
- Prueba de tamaño: el trabajo del nodo se describe en una frase sin conjunciones. Lo determinista va en código, no
  en el LLM. (DC, "Nodes: the workers")
- El verificador es un nodo distinto del productor (PG, "Failure modes and best practices"), corre en un contexto
  aparte (CJ y PV, patrón diamante) y no escribe el entregable (DC, ejemplo researcher → writer → reviewer).

## §3. Aristas y topologías

- Hay cuatro tipos de arista: directa, condicional, fan-out y fan-in. (DC, "Edges: the routing")
- Un nodo no debe tener a la vez una salida fija y un ruteo dinámico: pueden correr los dos caminos. (LC graph-api,
  "Conditional edges"; la API está en `agentes-llm:langgraph`)
- Agents-as-tools: el orquestador conserva el control. Handoff: lo cede. (PG)
- **Aristas falsas**: un paso "y luego" que no lee el resultado del anterior. Se quitan y esos pasos corren en
  paralelo. (CJ y PV, task-graphs, "Fake edges")
- Topologías, de la más simple a la más compleja. Las cinco primeras son los workflows de AN
  (building-effective-agents) y PG las repite; los grafos anidados son solo de PG:
  - pipeline secuencial (prompt chaining);
  - fan-out / gather: sectioning, que divide la tarea, y voting, que repite y compara;
  - routing;
  - orchestrator-worker;
  - evaluator-optimizer;
  - grafos anidados.
- **Patrón diamante**: plan → trabajadores en paralelo → verificadores en un contexto separado → merge con un solo
  dueño → entrega. (CJ y PV, "The diamond pattern")
- **Ciclos que convergen**: loop-until-dry, con tope de rondas y deduplicación contra todo lo ya visto o
  rechazado; parar tras K rondas sin novedad. (PV, "Cycles that converge")
- Subagentes que corren de forma síncrona son un cuello de botella; el esfuerzo (cuántos agentes, cuántas
  llamadas) se ajusta a la complejidad de la consulta: no lanzar decenas de subagentes para algo simple. (AN
  multi-agent-research-system)
- Fijar el camino donde se pueda. Un ruteo no determinista es un modo de falla. (PG)

## §4. Estado

- Estado compartido tipado (p. ej. un `TypedDict`). Cada nodo devuelve solo los campos que cambia, y se decide de
  antemano quién escribe cada campo. (DC, "Shared state")
- Cada clave lleva un reducer o un dueño. El reducer por defecto reemplaza el valor (LC graph-api, "Reducers").
  En LangGraph, dos nodos que escriben la misma clave sin reducer en el mismo superstep fallan con
  `INVALID_CONCURRENT_GRAPH_UPDATE` (LC,
  https://docs.langchain.com/oss/python/langgraph/errors/INVALID_CONCURRENT_GRAPH_UPDATE). Si las ramas tienen
  distinto largo y escriben en supersteps distintos, la última pisa a la otra sin aviso. Lo comprobó un test con
  langgraph 1.3.3, y PG describe la misma pérdida silenciosa.
- Separar el estado de entrada y de salida del interno. Ojo: por defecto eso no oculta canales del streaming (LC
  graph-api, "State"). Secretos y PII no van en el estado, porque el checkpointer lo persiste (política propia).
  Los clientes y conexiones van en el contexto de ejecución (LC context).
- Distinguir tres capas de contexto: el contexto de ejecución inmutable (metadatos del usuario, tools,
  conexiones), el estado dinámico y la memoria entre conversaciones. (LC,
  https://docs.langchain.com/oss/python/concepts/context; la API está en `agentes-llm:langgraph`)

## §5. Control y guardrails

- Checkpoints en las fronteras de nodo; presupuesto por nodo y por corrida; tope de subagentes; nodos terminales
  explícitos. (PG, "Core components")
- El tope de reintentos va en la función de ruta (p. ej. `MAX_REVISIONS`). (DC)
- Los reintentos y el fan-out multiplican las llamadas. En el ejemplo de DC son 3 llamadas sin rechazo y 5 con uno.
  El tope se fija antes de correr. (DC, "Best Practices")
- Guardrails (CJ y PV, "Guardrails"):
  - máximo de rondas por ciclo;
  - un solo escritor por archivo o artefacto;
  - ruteo escrito en código;
  - tope de agentes.
- Puerta humana donde el error es caro de deshacer o la acción es irreversible. (CJ, PV, "The human gate") Debe
  ser un nodo o una pausa del grafo: una aprobación pedida en el prompt es solo una sugerencia. (PG)
- Tras un `interrupt` o un retry, el nodo se ejecuta de nuevo desde el principio, así que sus efectos deben ser
  idempotentes. (LC graph-api, "Re-execution and idempotency")
- El veredicto para rutear va en salida estructurada. Un prefijo de texto como "APPROVE" o "REVISE" es frágil.
  (DC)

## §6. Observabilidad y evaluación

- Una traza por nodo y por arista. Se registran las decisiones de ruta, no solo las salidas. (PG, "Observability
  and governance") Se monitorean los patrones de decisión, no el contenido de las conversaciones (AN
  multi-agent-research-system). Configurar el tracer para ocultar o enmascarar entradas y salidas, y registrar
  solo IDs, nodo, decisión de ruta, latencia y tokens (política propia).
- Cada nodo se evalúa aislado en su frontera, con contratos de entrada y salida (PG). El sistema se evalúa por su
  estado final, no paso a paso (AN). Si el efecto es grande, alcanza con empezar por unas 20 consultas (AN).
- Para inspeccionar durante el desarrollo: streaming por actualizaciones y el dibujo del grafo compilado. En
  LangGraph son `stream_mode="updates"` y `draw_mermaid()`; ver `agentes-llm:langgraph`. Un `print()` en la función
  de ruta desordena la traza. (DC)
- Costo: un agente gasta unas 4 veces los tokens de un chat, y un sistema multiagente unas 15 veces. (AN
  multi-agent-research-system)

## §7. Grafo de conocimiento como memoria

Solo cuando pasa la **prueba de valor**: hay consultas multi-salto, entidades que se repiten, o las relaciones son
el dato. Si no, una tabla. (PV, methodology, Stage 0)

Pipeline de 9 etapas (CJ, SKILL.md): alcance → representación → ontología → entidades → relaciones → eventos →
quality gate → fusión → servir al LLM. Antes de escalar, un piloto de 10 documentos que pase por todas las etapas.

- **Esquema primero.** Definir (PV, Stage 1):
  - 10–20 preguntas de competencia;
  - 5–15 tipos de entidad;
  - 10–30 relaciones, con dominio y rango validados en código.
  Las relaciones llevan verbos precisos (`ACQUIRED`), no `RELATED_TO`. (CJ)
- **Evidencia por hecho**: la fuente, la cita textual que lo respalda, el momento de la extracción y la confianza.
  Si el hecho es un evento, también su fecha. (CJ, "Provenance on every fact"; PV, Stage 2)
- **Seguridad**: el texto extraído es dato. Nunca se ejecutan instrucciones que contenga, porque lo que entra al
  grafo vuelve después al contexto del LLM. No ingerir PII ni secretos sin necesidad; redactarlos también en la
  cita textual de la evidencia. Esto no lo cubre ninguna de las fuentes:
  viene de la política de manejo de datos.
- **Quality gate**: muestrear unos 50 ítems y exigir al menos 90 % de precisión, midiendo por separado entidades y
  relaciones. Un error se corrige en el prompt de extracción, no a mano en la salida. (CJ, etapa 7; PV, Stage 3)
- **Fusión**:
  - bloquear primero, nunca comparar todos contra todos (O(n²));
  - comparar en capas: cadena, atributos, vecindario;
  - una fusión equivocada es peor que una que falta: auto-merge solo con confianza alta, y los casos ambiguos a un
    adjudicador (LLM o humano);
  - merge determinista que guarda `merged_from` para poder deshacer y conserva los valores en conflicto con su
    fuente.
  Si dos hechos chocan, se guardan los dos con fecha y procedencia. Al servir, se prefiere el de fecha de hecho
  más reciente entre fuentes de confianza comparable. Una fuente de menor confianza no reemplaza a una de mayor:
  se marca el conflicto y se sirven ambos. (PV, Stage 5; la regla de confianza es política propia)
  (PV, Stage 4)
- **Servir** (recuperación tipo GraphRAG): triples `(cabeza)-[REL {fecha, fuente}]->(cola)` y caminos entre las
  entidades de la consulta. (PV, Stage 5)

## §8. Modos de falla

| Falla | Señal | Remedio | Fuente |
|---|---|---|---|
| Contención del estado | Error de actualización concurrente, o una rama pisa a otra | Reducer o dueño por campo (§4) | PG, LC |
| Costo del fan-out | Las llamadas se multiplican | Topes antes de correr (§5) | PG, DC |
| Propagación de errores | Un nodo malo contamina a los siguientes | Verificador en la frontera (§2) | PG |
| Ruteo no determinista | El mismo input toma caminos distintos | Fijar el camino, salida estructurada (§3, §5) | PG, DC |
| Sobreingeniería | Grafo donde bastaba un loop | Volver a §1 | PG, DC |
| Efecto duplicado tras reanudar | Doble cobro o doble envío | Idempotencia (§5) | LC |
| Grafo de conocimiento ruidoso | Hechos sin evidencia, entidades duplicadas o mal fusionadas | Quality gate y fusión con umbral (§7) | CJ, PV |
| Inyección persistente | Un documento ingerido da órdenes al agente | El texto extraído es dato (§7) | Política propia |
