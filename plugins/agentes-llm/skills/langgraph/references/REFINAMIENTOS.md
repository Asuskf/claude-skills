# Registro de refinamientos

Una entrada por revisión con cambios: fecha · qué cambió en la fuente (archivo o versión) · qué se tocó en
`conceptos.md`, `cuando-langgraph.md` o `ejemplos/` · URL.

- 2026-11-09 · versión inicial, a partir de docs.langchain.com (51 archivos de `langchain-ai/docs`). Ejemplos
  verificados offline con langgraph 1.2.20, langchain 1.4.9, langchain-anthropic 1.7.10,
  langgraph-checkpoint-sqlite 3.1.3, duckdb 2.0.0 y Python 3.14. Llamada real a Claude: **POR VERIFICAR**.
- 2026-12-08 · pasa al marketplace (plugin `agentes-llm`) sin referencias de proyecto. Revisión con colmena de 5
  lectores y juez Opus sobre 26 archivos modificados y nuevas versiones (langgraph 1.2.25, langchain 1.5.2,
  langchain-anthropic 1.9.0, deepagents 0.7.46, duckdb 2.0.1). Cambios:
  - `conceptos.md`: `compile()` no detecta nodos huérfanos; `UntrackedValue`/`EphemeralValue`; `Overwrite` en paralelo;
    Functional API para envolver otros frameworks; `invoke(..., version="v2")` con `GraphOutput`; breakpoints
    estáticos no persisten; pautas de aprobación externa; timeouts por nodo documentados; `stream_events` v3 ya no
    recomendado; "LangSmith Deployment" pasa a "LangSmith Agent Server"; variables de trazas; Python 3.11 para
    langchain 1.5; Claude: Haiku 5.5 y Mythos 5.2, effort, thinking, `ModelRefusalError`.
  - `cuando-langgraph.md`: tres capas de `concepts/products`; Deep Agents con to-dos opcionales desde v0.7; tabla
    frente al Claude Agent SDK desde `deepagents/comparison`; middleware nuevo; se quita Hermes Agent (sin fuente
    oficial).
  - `ejemplos/`: `calculadora.py` pasa de `stream_events` v3 a `stream(..., version="v2")`; los demás corren sin
    cambios con las versiones nuevas; `requirements.txt` actualizado.
  - Juez Opus (2 altos, 5 medios): con Opus/Sonnet/Fable/Mythos 5.x `function_calling` no fuerza la tool y falla con
    `OutputParserException` intermitente, no con 400; un nodo sin arista de entrada es válido si lo invoca un `Send` o
    un `Command(goto)`; matices de `tool_choice` con thinking, `ModelRefusalError` solo en salida estructurada,
    `SubAgentMiddleware` es de `deepagents`. Un segundo juez Opus revisó lo corregido: quitó la afirmación sin fuente
    sobre `disabled` en Haiku 5.5 (POR VERIFICAR) y movió `RubricMiddleware` a `deepagents`.
- 2026-12-08 (tarde) · `check_updates.py` sin novedades (52 archivos; langgraph 1.2.25 y langgraph-checkpoint-sqlite
  3.1.3 vigentes). A pedido del usuario, cuatro trampas comprobadas con el código instalado de langgraph 1.2.25
  (`_internal/_retry.py`, `pregel/_loop.py`, `runtime.py`), un script contra esa versión y las pruebas de un flujo
  real con tres grafos. Cambios:
  - `conceptos.md` (nueva marca ✔ᶜ): §3 volver a correr un thread terminado conserva el estado (reducer que acepte
    `None` u `Overwrite([])`); §4 regla 7, `Command(resume={})` no reanuda; §6 `default_retry_on` es lista negra
    (`requests.ConnectionError` y `requests.Timeout` son `OSError` y no se reintentan, `httpx.ConnectError` sí; la doc
    dice "solo 5xx" y no es exacto), idempotencia con `runtime.execution_info.node_attempt` y salidas tempranas por un
    nodo de cierre.
  - `SKILL.md`: cinco casillas nuevas en la checklist de revisión, a pedido del usuario.
  - `fuentes.md`: `fault-tolerance`, `graph-api-nodes`, `graph-api-state`, `interrupts` y tres archivos de código.
  - Sin juez Opus: lo comprobado se ejecutó; `ejemplos/` sin cambios.
- 2026-12-12 · Colmena de 5 lectores sobre 16 archivos de docs y releases (langgraph 1.3.3, checkpoint-sqlite 3.2.0,
  langchain 1.6.0, langchain-anthropic 1.9.1) + juez Opus, esfuerzo alto (0 altos, 4 medios, 7 bajos, aplicados).
  - `conceptos.md`: Python ≥3.11 desde langgraph 1.3.0; `stream_events` v3 deprecado → `stream()`/`invoke(version="v2")`
    con dónde leer interrupts según el modo; `IncompleteStreamError` de langchain-anthropic 1.9.1 (reintentable, la
    `RetryPolicy` por defecto la reintenta ✔).
  - `cuando-langgraph.md`: `ToolSearchMiddleware(loading="native")`, `ModelFallbackMiddleware(fallback_on=...)`, límite
    de `PIIMiddleware` con `stream()`, caché de Deep Agents (ChatAnthropic y Bedrock).
  - `ejemplos/`: corren sin cambios; un checkpoint de sqlite 3.1.3 se reanuda con 3.2.0; `requirements.txt` al día.
- 2026-12-19 · Colmena de 4 lectores sobre 10 archivos de docs y releases (langgraph 1.3.5, langchain 1.7.0,
  deepagents 0.7.53) + juez Opus, esfuerzo alto (0 altos, 2 medios, 7 bajos, aplicados).
  - `cuando-langgraph.md`: `PIIMiddleware` redacta antes del estado desde langchain 1.7.0 (sin streaming de tokens;
    no cubre tool calls, razonamiento, trazas ni `astream_events` v1/v2); caché de `langsmith:anthropic/...` en Python
    con deepagents>=0.7.50 y langchain-openai>=1.8.10. También se matizó la skill `guardrails`.
  - `conceptos.md`: metadata de checkpoint con `parents` y `source="fork"`; `step_timeout` deprecado en 1.3.4 (usar
    `ainvoke`/`astream` o `timeout` por nodo); hooks de eventos v3 del agente deprecados en langchain 1.7.0.
  - `ejemplos/`: corren offline sin cambios ni deprecaciones; `requirements.txt` a langgraph 1.3.5 y langchain 1.7.0.
