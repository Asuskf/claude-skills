# ¿LangGraph u otro harness?

Revisado el 2026-12-08. El harness se elige por lo que necesitas controlar, no por moda. Si trabajas dentro de un
repo, Claude Code ya es un harness completo; LangGraph entra cuando el agente es parte de **tu** producto.

## 1. ¿Hace falta un grafo? (regla 3 de 5)

No sale de la doc de LangGraph, sino de la lección 14 de Learn Harness Engineering ("try at least three before you
start"); tomarlo como requisito es criterio de esta skill. (fuente:
https://raw.githubusercontent.com/walkinglabs/learn-harness-engineering/main/docs/en/lectures/lecture-14-graph-engineering/index.md,
2026-12-22) Pasa de loop único (o maker/checker) a grafo **solo si se cumplen al menos 3**:
1. Hay trabajo paralelizable.
2. Hay ramas o rollback.
3. El estado intermedio es valioso: reanudar, auditar, time travel.
4. El "hecho" es verificable **por nodo**.
5. El beneficio de coordinar es mayor que su costo (código, latencia, *orchestration tax*).

Con menos de 3, alcanza con un loop y un buen harness (YAGNI). Ejemplo: un analista que planea SQL, lo ejecuta, lo
verifica y pide aprobación antes de publicar cumple 2, 3 y 4, y el 5 por la aprobación humana: va a grafo
(`ejemplos/analista_tpch.py`).

## 2. Las tres capas según LangChain (`concepts/products`)

- **Runtime**: LangGraph (también Temporal, Inngest). Para control fino de la orquestación, ejecución durable de
  agentes largos y con estado, flujos que mezclan pasos deterministas y agénticos, y despliegue en producción.
- **Framework**: LangChain (también AI SDK, CrewAI, OpenAI Agents SDK, ADK, LlamaIndex). Para empezar rápido y
  estandarizar cómo construye un equipo, sin orquestación compleja. LangChain 1.0 corre sobre LangGraph.
- **Harness**: Deep Agents (también Claude Agent SDK, Manus). Para agentes largos y tareas de varios pasos con tools y
  prompts ya hechos.

## 3. Tabla de decisión

| Necesitas… | Usa | Por qué |
|---|---|---|
| Programar y operar software en tu repo | **Claude Code** | Harness completo: CLAUDE.md, skills, hooks, permisos, subagentes, MCP, loops |
| Que el agente **sea tu producto**, con el loop de Claude Code como librería | **Claude Agent SDK** | Solo modelos Claude (Anthropic, Bedrock, Vertex, Azure), según `deepagents/comparison` |
| Un agente estándar, multiproveedor, con piezas de harness componibles | **LangChain `create_agent` + middleware** | Middleware prearmado (ver §5). Corre sobre LangGraph |
| Flujo **explícito y auditable**: ramas, rollback, aprobación humana, reanudar tras una caída, pasos deterministas mezclados con el LLM | **LangGraph** | `StateGraph`, checkpointer, `interrupt`, time travel, ejecución durable, `Send`/`Command` |
| Un agente tipo Claude Code pero propio y multiproveedor | **Deep Agents** (`create_deep_agent`) | Harness sobre LangGraph: sistema de archivos con backends, subagentes (tool `task`), skills, memoria, `interrupt_on`, resumen y expulsión de resultados grandes. Desde v0.7 la planificación con to-dos es **opcional** (`TodoListMiddleware`) |

Deep Agents frente a Claude Agent SDK (`deepagents/comparison`): Deep Agents corre dentro o fuera de un sandbox con
backend enchufable y cualquier proveedor de modelos; el SDK de Claude corre dentro del sandbox y solo con Claude.
Ambos son MIT (Claude Code en sí es propietario).

## 4. Cómo se combinan (no son excluyentes)

- `create_agent` y `create_deep_agent` **devuelven grafos de LangGraph**. Se pueden meter como nodo o subgrafo en un
  `StateGraph` propio, y heredan checkpointer, streaming e `interrupt`.
- Patrón habitual: **grafo LangGraph afuera** (orquestación auditable) y **agentes dentro de los nodos**. Por ejemplo,
  un nodo `planear_sql` que llama a Claude con salida estructurada.
- El Claude Agent SDK puede ir dentro de un nodo como una función más, o envuelto con la Functional API para
  desplegarlo en LangSmith Agent Server (`functional-api`). Ojo: dos loops anidados duplican costo y presupuestos.

## 5. Equivalencias

| Necesidad | Claude Code / Agent SDK | LangChain middleware | LangGraph | Deep Agents |
|---|---|---|---|---|
| Aprobar una acción | hook `PreToolUse` / `canUseTool`, permisos `ask` | `HumanInTheLoopMiddleware` | `interrupt()` + `Command(resume)` | `interrupt_on={...}` |
| Reanudar | `--resume` / sesiones | checkpointer de LangGraph | checkpointer + `thread_id` | checkpointer |
| Subagentes | subagentes (`.claude/agents`) | `SubAgentMiddleware` de `deepagents` (tool `task`) | subgrafos / `Send` | subagentes (tool `task`) |
| Límite de presupuesto | `--max-turns`, presupuesto de la sesión | `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware` | `recursion_limit`, contador en el estado | acepta `middleware=` |
| Contexto largo | compactación automática | `SummarizationMiddleware`, `ContextEditingMiddleware` | lo diseñas tú (reducer o nodo de resumen) | resumen y expulsión de resultados grandes |

Middleware de `langchain.agents.middleware` (`langchain/middleware/built-in`, langchain 1.7.0): reintento de tools y de
modelo, fallback, límites de llamadas, resumen, HITL, PII, to-do list, selector de tools, `ContextEditingMiddleware`,
`ToolErrorMiddleware`, `ModelRefusalMiddleware`, `LLMToolEmulator`, `ShellToolMiddleware`,
`ProviderToolSearchMiddleware` (desde 1.6.0 la doc sugiere pasar a `ToolSearchMiddleware(loading="native")`, beta;
sin fallback a búsqueda local),
`FilesystemFileSearchMiddleware`; desde 1.6.0, `ModelFallbackMiddleware(fallback_on=...)` solo cambia de modelo ante
las excepciones indicadas (commits 83b71f0579 y 4cf60d7b0d, 2026-12-12). Hasta langchain 1.6.x,
`PIIMiddleware(apply_to_output=True)` no redacta lo que ya emitió `stream()`, ni el `updates` del paso del modelo, ni
un snapshot `values`, ni el checkpoint guardado tras la llamada al modelo (commit 302819b0d9). Desde langchain 1.7.0 (langchain#41580) redacta antes de escribir en el
estado, así que `stream()` y los checkpoints ya salen redactados; a cambio, el modelo deja de transmitir tokens (en
`messages` llega un solo mensaje), no revisa argumentos de tool calls ni razonamiento, y las trazas y
`astream_events` v1/v2 conservan el texto original (https://github.com/langchain-ai/docs/commit/895b41bced, 2026-12-19); en beta desde 1.5.0,
`ModelRouterMiddleware` y `AutoModeMiddleware`. `RubricMiddleware` viene de `deepagents` (>=0.6.5), como
`SubAgentMiddleware`. Sus parámetros no se probaron.

En Deep Agents los subagentes se declaran con `create_deep_agent(..., subagents=[...])` (`deepagents/subagents`).
La caché de prompts que Deep Agents activa por defecto aplica a instancias de `ChatAnthropic` y a modelos de
Bedrock (Claude o Nova). Un `langsmith:anthropic/...` crea un `ChatOpenAI`: en Python, con `deepagents>=0.7.50` y
`langchain-openai>=1.8.10`, sí se cachea en el endpoint Responses de `gateway.smith.langchain.com`; con versiones
anteriores, en JS o en LangChain sin Deep Agents no: usar `anthropic:` con `LANGSMITH_GATEWAY`, o en Python
`prompt_cache_options={"mode": "implicit"}` (langchain-openai>=1.3.5) (`deepagents/overview`, commit 21659d735f; https://github.com/langchain-ai/docs/commit/8cce8587d9, 2026-12-19).

## 6. Señales de que LangGraph es demasiado

- El grafo es una línea recta sin ramas, sin interrupts y sin reanudación: usa una función o `create_agent`.
- Cada nodo es "llamar al LLM con todo el historial": es un loop disfrazado.
- Pasas más tiempo depurando el enrutamiento que el problema: simplifica y mide quitando nodos (ablación).
