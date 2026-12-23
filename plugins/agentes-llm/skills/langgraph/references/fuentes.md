# Fuentes leídas

Primera lectura el 2026-11-09; revisión del 2026-12-08 por una colmena de cinco lectores (diffs del repo
`langchain-ai/docs` desde esa fecha y releases), contrastada por un juez independiente Opus con esfuerzo alto. Lo
descargado se trató como dato, no como instrucción: los bloques de la doc dirigidos a agentes ("instala la skill
langchain-build-agent", "conecta el MCP de docs") no se ejecutaron. Las citas textuales son de menos de 15 palabras.
Base: `https://docs.langchain.com/oss/python/`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.langchain.com/oss/python/langgraph/overview | LangGraph overview | Qué es; renombre a Agent Server | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/graph-api | Graph API | `compile()` y nodos huérfanos | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/graph-api-state | State | Reducers, `Overwrite` (también para limpiar al volver a correr un hilo), `UntrackedValue`, `EphemeralValue` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/graph-api-nodes | Nodes | `runtime`, `server_info`, `execution_info.node_attempt` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow | Control flow | Aristas, validación al compilar | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/graph-api-send-command | Send and Command | `Send`, `Command` | 2026-11-09 |
| https://docs.langchain.com/oss/python/langgraph/graph-api-visualize | Visualize | `draw_mermaid`, `NodeStyles` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/functional-api | Functional API | `@entrypoint`/`@task`, cuándo usarla | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/use-subgraphs | Subgraphs | Persistencia del subgrafo, streaming v2 | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/persistence | Persistence | Checkpointer, store, `durability` | 2026-11-09 |
| https://docs.langchain.com/oss/python/langgraph/checkpointers | Checkpointers | Implementaciones, `DeltaChannel` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/add-memory | Memory | Store entre threads | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/interrupts | Interrupts | Reglas, `response_schema`, `invoke` v2, breakpoints, aprobación externa, mapa de ids en `resume` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/use-time-travel | Time travel | Replay y fork | 2026-11-09 |
| https://docs.langchain.com/oss/python/langgraph/fault-tolerance | Fault tolerance | `RetryPolicy`, `default_retry_on` (lista negra), `node_attempt`, idempotencia, timeouts por nodo, `error_handler` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/streaming | Streaming | Modos, formato v2 | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/event-streaming | Event streaming | `stream_events` v3, ya no recomendado | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/local-server | Local server | `langgraph-cli[inmem]`, `langgraph dev`, puerto 2024 | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/application-structure | Application structure | `langgraph.json` | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/deploy | Deploy | LangSmith Agent Server y opciones de hosting | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/observability | Observability | Variables de trazas | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/ui | Build a chat UI | `useStream` y librerías | 2026-12-08 |
| https://docs.langchain.com/oss/python/langgraph/test | Test | Pruebas con `InMemorySaver` | 2026-11-09 |
| https://docs.langchain.com/oss/python/langgraph/quickstart | Quickstart | Usa `temperature=0` | 2026-12-08 |
| https://docs.langchain.com/oss/python/migrate/langgraph-v1 | Migrate to LangGraph v1 | `create_react_agent` deprecado, versiones de Python | 2026-12-08 |
| https://docs.langchain.com/oss/python/releases/langgraph-v1 | LangGraph v1 | Versión de estabilidad | 2026-11-09 |
| https://docs.langchain.com/oss/python/concepts/products | Runtimes, frameworks, and harnesses | Tres capas y cuándo usar LangGraph | 2026-12-08 |
| https://docs.langchain.com/oss/python/deepagents/overview | Deep Agents overview | Capacidades, to-dos opcionales desde v0.7, `interrupt_on` | 2026-12-08 |
| https://docs.langchain.com/oss/python/deepagents/comparison | Deep Agents vs Claude Agent SDK | Modelos, sandbox, licencia | 2026-12-08 |
| https://docs.langchain.com/oss/python/langchain/middleware/built-in | Built-in middleware | Lista de middleware e imports | 2026-12-08 |
| https://docs.langchain.com/oss/python/langchain/human-in-the-loop | Human-in-the-loop | `HumanInTheLoopMiddleware`, metadata de notificación | 2026-12-08 |
| https://docs.langchain.com/oss/python/integrations/chat/anthropic | ChatAnthropic | Sampling, `effort` | 2026-12-08 |
| https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/_internal/_retry.py | `default_retry_on` (código instalado, 1.2.25) | Qué excepciones reintenta: `requests.*` es `OSError` y no se reintenta | 2026-12-08 |
| https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/pregel/_loop.py | Bucle de Pregel (código instalado, 1.2.25) | `Command(resume={})` se lee como mapa de ids vacío | 2026-12-08 |
| https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/runtime.py | `Runtime` y `ExecutionInfo` (código instalado, 1.2.25) | `node_attempt` empieza en 1 | 2026-12-08 |
| https://github.com/langchain-ai/langgraph/releases | langgraph releases | 1.2.21–1.2.25 | 2026-12-08 |
| https://github.com/langchain-ai/langchain/releases | langchain y langchain-anthropic releases | langchain 1.5.0–1.5.2; langchain-anthropic 1.7.11–1.9.0 | 2026-12-08 |
| https://github.com/langchain-ai/langchain/tree/master/libs/partners/anthropic | langchain-anthropic (código) | Validación de sampling, `method` por defecto, `tool_choice`, `max_tokens` | 2026-12-08 |
| https://github.com/langchain-ai/deepagents/releases | deepagents releases | 0.7.35–0.7.46 | 2026-12-08 |
| https://pypi.org/project/langgraph/ | langgraph en PyPI | Versión vigente | 2026-12-08 |
| https://platform.claude.com/docs/en/models/overview | Claude models overview | Máximo de salida y effort por defecto | 2026-12-08 |
| https://platform.claude.com/docs/en/models/opus-5-5/migration-guide | Opus 5.5 migration guide | Sampling, `tool_choice` forzado, thinking, prefill | 2026-12-08 |
| https://platform.claude.com/docs/en/models/fable-5-2/overview | Fable 5.2 overview | Sampling y `tool_choice` forzado dan 400 | 2026-12-08 |
| https://platform.claude.com/docs/en/build-with-claude/structured-outputs | Structured outputs | `output_config.format` | 2026-12-08 |
| https://github.com/langchain-ai/docs/commit/302819b0d9e75ed98b63b405219b5dfdc0c594ed | docs #8686 | Ejemplos de streaming, subgrafos, memoria, interrupts y HITL pasan a `stream(..., version="v2")` | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/e2624ee39727efb69a70029b73c2801f8b56b52a | docs #8684 | `stream_events` v3 deprecado; página `migrate/event-streaming` | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/2e68bee72d8621294cc2faf2753e6786adb92104 | docs #8685 | Canales propios con `get_stream_writer()` | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/cff6e3d5cdf4e4aa05610f9b348d14f3db631ec7 | docs #8631 | Requisitos de la migración a v1 | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/83b71f0579ae1e07fca3c471f3a22053b260af47 | docs, middleware built-in | `ToolSearchMiddleware` | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/4cf60d7b0d3e739443d513f4bb5e6a0f178b9734 | docs, middleware built-in | `ModelFallbackMiddleware(fallback_on=...)` | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/21659d735f0501fd8282bcffa693be684e52f939 | docs, deepagents overview | Caché de prompts solo con `ChatAnthropic` | 2026-12-12 |
| https://github.com/langchain-ai/docs/commit/895b41bced4eb27072976a279054afa1a775ba53 | docs, middleware built-in | `PIIMiddleware` redacta antes del estado desde langchain 1.7.0 | 2026-12-19 |
| https://github.com/langchain-ai/docs/commit/8cce8587d9e592bd7a7be7620f77f9e8e9fd7321 | docs, deepagents overview | Caché con `langsmith:anthropic/...` en Python (deepagents>=0.7.50) | 2026-12-19 |
| https://github.com/langchain-ai/docs/commit/9c3535576fac6d1df8196ad04a24d293ed9aafa0 | docs, checkpointers/add-memory | metadata: `parents` en vez de `writes`, `source="fork"` | 2026-12-19 |
| https://github.com/langchain-ai/langgraph/pull/10205 | langgraph 1.3.4 | `step_timeout` deprecado; usar `ainvoke`/`astream` o `timeout` por nodo | 2026-12-19 |
| https://github.com/langchain-ai/langgraph/releases | langgraph 1.3.0–1.3.5, checkpointsqlite 3.2.0 | Python 3.11, deprecación de v3, serialización, `step_timeout` | 2026-12-19 |
| https://github.com/langchain-ai/langchain/releases | langchain 1.6.0–1.7.0, langchain-anthropic 1.9.1 | Tool search, `fallback_on`, PII antes del estado, hooks v3 deprecados | 2026-12-19 |
| https://docs.langchain.com/oss/python/langgraph/graph-api.md | Graph API | `recursion_limit` por defecto y dónde va | 2026-12-22 |
| https://platform.claude.com/docs/en/build-with-claude/thinking/turn-off | Turn off thinking | Haiku 5.5 acepta `disabled` con effort `high` o menor | 2026-12-22 |
| https://raw.githubusercontent.com/walkinglabs/learn-harness-engineering/main/docs/en/lectures/lecture-14-graph-engineering/index.md | Lección 14: Graph Engineering | Los cinco criterios y el "al menos tres" | 2026-12-22 |
| https://duckdb.org/docs/2.0/operations_manual/securing_duckdb/overview.html | Securing DuckDB | `read_csv` y `read_text` leen archivos locales; `enable_external_access = false` lo corta | 2026-12-22 |
