# LangGraph · conceptos y API (Python)

Fuente: docs.langchain.com y el repo `langchain-ai/docs`, revisados el 2026-12-08 (primera lectura 2026-11-09).
Versión verificada: `langgraph` 1.2.25. Lo marcado ✔ se ejecutó en `ejemplos/`; lo marcado ✔ᶜ se comprobó con el
código instalado de langgraph 1.2.25 y con pruebas de un proyecto real (2026-12-08); lo demás sale de la doc y no se
corrió.

Base de URL: `https://docs.langchain.com/oss/python/langgraph/<página>` (añadir `.md` da el markdown crudo).

## 1. Qué es

Runtime y framework de orquestación de bajo nivel para agentes **de larga duración y con estado**. Defines un grafo
de estado compartido, nodos y aristas, y mezclas pasos deterministas con pasos del LLM. No prescribe prompts ni
arquitectura. No requiere LangChain, aunque los ejemplos lo usan para modelos y tools (`overview`).

- LangChain 1.x `create_agent` corre **sobre** LangGraph. `create_react_agent` de LangGraph está **deprecado** en
  favor de `create_agent` (`migrate/langgraph-v1`).
- v1 fue una versión de estabilidad: los primitivos (estado, nodos, aristas) y el modelo de ejecución no cambiaron.
- Python: desde langgraph 1.3.0 y checkpoint-sqlite 3.2.0 el mínimo es **3.11** (se quitó 3.10; `Requires-Python`
  de langgraph 1.3.3 ✔; releases del 2026-12-08 y 2026-12-10). La guía `migrate/langgraph-v1` aún dice 3.10: manda
  `Requires-Python`. La migración a v1 pide `langchain-core>=1.0` y `langchain` para
  `create_agent`; `create_supervisor` de `langgraph-supervisor` se migra aparte (`migrate/langgraph-v1`, commit
  cff6e3d5cd, 2026-12-10).

## 2. Graph API

| Pieza | API | Notas |
|---|---|---|
| Estado | `TypedDict` (también dataclass o Pydantic) | Cada clave es un *channel* |
| Reducer | `Annotated[list[X], operator.add]` | Sin reducer, la actualización **reemplaza**; con reducer, **acumula**. Necesario cuando nodos paralelos escriben la misma clave ✔. Un `Overwrite` descarta las escrituras normales de otros nodos a esa clave en el mismo super-step; dos `Overwrite` a la misma clave en un super-step dan `InvalidUpdateError` (`graph-api-state`) |
| Duración de un campo | `Annotated[T, UntrackedValue]` / `Annotated[T, EphemeralValue]` (`langgraph.channels`) | Untracked: vive en la ejecución y nunca va al checkpoint. Ephemeral: se borra si el paso siguiente no lo escribe (`graph-api-state`, 2026-12-01) |
| Mensajes | `MessagesState` o `messages: Annotated[list[AnyMessage], operator.add]` | `add_messages` asigna id a los mensajes antes de guardarlos (langgraph 1.2.25) |
| Nodo | `builder.add_node("nombre", fn)` o `add_node(fn)` | `fn(state) -> dict` con **solo las claves que cambian**. Puede recibir `config: RunnableConfig` ✔ o `runtime: Runtime[Ctx]` |
| Arista fija | `add_edge(START, "a")`, `add_edge("a", END)` | `from langgraph.graph import StateGraph, START, END` |
| Arista condicional | `add_conditional_edges("a", ruta, ["b", END])` | `ruta(state)` devuelve el nombre del nodo. La lista de destinos sirve para dibujar el grafo ✔ |
| `Send` | `return [Send("worker", {"item": x}) ...]` desde una arista condicional | Map-reduce: un worker por ítem, en paralelo, con su propia entrada ✔ |
| `Command` | `return Command(update={...}, goto="b")` y tipo `Command[Literal["b","c"]]` | Actualiza y enruta en un solo return. Para enrutar sin actualizar, mejor arista condicional ✔ |
| Compilar | `builder.compile(checkpointer=..., store=...)` | Solo valida que haya arista desde `START` y que las aristas unan nodos existentes: **un nodo sin arista de entrada compila sin aviso** y corre solo si un `Send` o un `Command(goto)` lo invoca; si nadie lo hace, es código muerto (`graph-api`, 2026-12-07) |
| Ejecutar | `invoke`, `stream`, `ainvoke`… | `config={"configurable": {"thread_id": "..."}}` |
| Límite | `recursion_limit` en el config | El límite por defecto es 10.007 super-steps (desde 1.1.4): un ciclo con LLM puede hacer miles de llamadas antes de cortarse con `GRAPH_RECURSION_LIMIT`. Fijarlo siempre, en el nivel superior del config, no dentro de `configurable` (`graph-api`, 2026-12-22) |
| Dibujar | `graph.get_graph().draw_mermaid()` | `draw_mermaid_png()` necesita red o dependencias extra; `NodeStyles` recibe CSS completo (`"fill:#ffdfba"`) |

**Functional API** (`functional-api`): `@entrypoint` y `@task` dan persistencia, `interrupt` y reintentos sin un grafo
explícito. La doc la reserva para envolver código existente u otro framework (Claude Agent SDK, CrewAI...) y
desplegarlo en LangSmith Agent Server; para agentes nuevos recomienda la Graph API. Guarda el resultado de cada task
en el checkpoint del entrypoint y no tiene dibujo estático del grafo. **POR VERIFICAR**: no se corrió.

## 3. Persistencia: checkpointer y store

- **Checkpointer**: guarda el estado del *thread* en cada super-step. Habilita memoria de conversación, HITL,
  time travel y tolerancia a fallos. Clave: `thread_id` (reusarlo continúa; uno nuevo empieza vacío).
- **Volver a correr un thread ya terminado conserva su estado** ✔ᶜ: `invoke(entrada, cfg)` con el mismo `thread_id`
  arranca otra vez desde `START`, pero las claves que la entrada no escribe guardan el valor de la corrida anterior y
  las listas con `operator.add` siguen sumando. Si cada corrida debe empezar de cero (un `thread_id` derivado del
  nombre del proyecto, por ejemplo), el primer nodo limpia todo lo de la corrida: `None` en las claves sin reducer y,
  en las que tienen reducer, un reducer que acepte `None` (`[] if nuevos is None else (actuales or []) + nuevos`) o
  `Overwrite([])` desde ese nodo.
- **Store**: memoria de largo plazo **entre threads** (preferencias, hechos), por namespaces (`add-memory`).
- Implementaciones (`checkpointers`): `InMemorySaver` (incluido; se pierde al reiniciar), `SqliteSaver` /
  `AsyncSqliteSaver` (`pip install langgraph-checkpoint-sqlite`, desarrollo local ✔), `PostgresSaver` /
  `AsyncPostgresSaver` (producción; llamar `.setup()` una vez), MongoDB y Cosmos DB.
- `SqliteSaver.from_conn_string("archivo.sqlite")` es un context manager ✔.
- `durability=` en cada ejecución: `"exit"` (solo al terminar; no recupera caídas a mitad), `"async"` (riesgo
  pequeño de perder el último paso si el proceso cae), `"sync"` (escribe antes del paso siguiente) ✔.
- Inspección: `get_state(config)`, `get_state_history(config)` (del más reciente al más antiguo),
  `get_state(config, subgraphs=True)`, `checkpointer.list(None)` para todos los threads.
- Con **LangSmith Agent Server** la persistencia la pone el servidor: no se configura checkpointer.
- `metadata` de cada checkpoint: ya no trae `writes`; trae `parents` (ids de los checkpoints padre por namespace) y
  `source` admite `"fork"` para las ramas de time travel (https://github.com/langchain-ai/docs/commit/9c3535576f, 2026-12-19).
- `step_timeout` en `invoke()`/`stream()`: **deprecado** desde langgraph 1.3.4 (#10205); el PR remite a
  `ainvoke()`/`astream()` y al `timeout` por nodo (`add_node(..., timeout=)`, nodos async; ver §6)
  (https://github.com/langchain-ai/langgraph/pull/10205; (https://github.com/langchain-ai/langgraph/releases, 2026-12-19).
- `DeltaChannel` (beta, `langgraph>=1.2`) guarda solo deltas en canales que crecen mucho (`checkpointers`).

## 4. Human-in-the-loop: `interrupt`

```python
from langgraph.types import interrupt, Command
decision = interrupt({"pregunta": "¿Apruebas?", "sql": state["sql"]}, response_schema=Decision)  # ✔
...
graph.invoke(Command(resume={"aprobado": True}), config)   # mismo thread_id ✔
```

Requisitos: checkpointer, `thread_id` y un payload serializable a JSON. Dónde sale el payload (`interrupts`):
- `invoke` (formato v1, el por defecto): en `result["__interrupt__"]` ✔.
- `invoke(..., version="v2")`: devuelve un `GraphOutput` con `.value` (el estado) e `.interrupts`. Es lo que la doc
  muestra ahora para reanudar (commit e8236f8db8, 2026-11-23).

Reglas (sección *Rules of interrupts*), que son las que más rompen grafos:
1. Al reanudar, **el nodo se vuelve a ejecutar desde el principio**. Lo que esté antes de `interrupt()` debe ser
   idempotente, o ir en otro nodo.
2. No envolver `interrupt()` en un `try/except` desnudo: pausa lanzando una excepción especial.
3. No reordenar ni saltar condicionalmente `interrupt()` dentro de un nodo: se emparejan por orden. Para validar la
   respuesta en bucle, usar una arista condicional, no `while True`.
4. `Command(resume=...)` es el **único** `Command` que se pasa como entrada. `update` y `goto` son para devolverlos
   desde nodos.
5. Varias interrupciones en paralelo se reanudan con `Command(resume={interrupt.id: valor, ...})`.
6. `response_schema` (Pydantic, TypedDict o dataclass; `langgraph>=1.2.12`) valida la respuesta y la devuelve
   tipada ✔. Si se pasa un dict de JSON Schema, se expone pero no se valida.
7. **`Command(resume={})` no reanuda** ✔ᶜ. Un dict cuyas claves son todas ids de interrupt (32 caracteres hex) se lee
   como mapa `{id: valor}`, y uno vacío cumple esa condición sin nombrar a nadie: no hay error, el `invoke` devuelve
   el estado y `get_state(cfg).next` sigue en el nodo pausado (`pregel/_loop.py`, langgraph 1.2.25). Un dict con
   otras claves (`{"cancelar": True}`) sí llega como valor. Una CLI o API que reenvía la respuesta del usuario nunca
   debe mandar `{}` por defecto: usar `True` o un valor explícito.

Pautas nuevas (`interrupts`, 2026-11):
- Tras una pausa larga, releer el estado externo y los permisos antes del efecto lateral.
- Si la aprobación vive fuera del grafo: crear el job, guardar su id en el estado, interrumpir; al reanudar,
  consultar el job y, si sigue pendiente, volver a interrumpir. Si la solicitud cambia, job nuevo.
- Los breakpoints estáticos pasados en `invoke` (`interrupt_before` / `interrupt_after`) no persisten: al reanudar
  con `None` hay que volver a pasarlos (commit 3e008525df).

Alternativas de más alto nivel: el middleware `HumanInTheLoopMiddleware` de LangChain (con `reject` y `respond`
marca el ToolMessage con metadata de notificación, `langchain>=1.5.2`) y el parámetro `interrupt_on` de Deep Agents.
Ambos necesitan checkpointer.

## 5. Time travel

- **Replay**: `graph.invoke(None, snapshot.config)` re-ejecuta los nodos posteriores a ese checkpoint.
- **Fork**: `cfg = graph.update_state(snapshot.config, {...})` y luego `graph.invoke(None, cfg)` ✔.
  `update_state` **no** hace rollback: crea una rama nueva y la historia original queda intacta. Los valores pasan por
  los reducers igual que si los escribiera un nodo.

## 6. Tolerancia a fallos (`fault-tolerance`)

- `add_node(..., retry_policy=RetryPolicy(max_attempts=3))` ✔. `retry_on` permite elegir qué excepciones reintentar.
- **Qué reintenta por defecto** ✔ᶜ: `default_retry_on` (`from langgraph.types import default_retry_on`) es una lista
  negra. Reintenta cualquier excepción salvo `ValueError`, `TypeError`, `ArithmeticError`, `ImportError`,
  `LookupError`, `NameError`, `SyntaxError`, `RuntimeError`, `ReferenceError`, `StopIteration`,
  `StopAsyncIteration` y `OSError`, con sus subclases (`fault-tolerance`; `langgraph/_internal/_retry.py`).
  Consecuencias:
  - El `ConnectionError` builtin (y `ConnectionResetError`, `ConnectionRefusedError`...) se reintenta como excepción
    explícita, aunque es `OSError`. `TimeoutError` también es `OSError` y **no** se reintenta.
  - `requests.ConnectionError`, `requests.Timeout` y toda `requests.RequestException` heredan de `OSError`: **no** se
    reintentan. Los `HTTPError` de `requests` y `httpx` solo con 5xx. `httpx.ConnectError` y `httpx.ReadTimeout` sí se
    reintentan porque no son `OSError`. La doc resume esto como "solo 5xx" para ambas librerías: no es exacto.
  - Por eso el adaptador que habla con la red traduce sus fallas a `ConnectionError` (`raise ConnectionError(...)
    from e`), o el nodo pasa un `retry_on` propio que extienda `default_retry_on`.
- **Idempotencia con `node_attempt`** ✔ᶜ: un nodo con `RetryPolicy` y efectos externos debe ser idempotente: el
  intento que falló pudo haber escrito antes de perder la respuesta. Con `runtime: Runtime` como segundo argumento
  del nodo, `runtime.execution_info.node_attempt` vale 1 en el primer intento y 2 en el primer reintento
  (`fault-tolerance`, `graph-api-nodes`). Sirve para cambiar el comportamiento desde el segundo intento: por ejemplo,
  si el primero ya comprobó que el destino estaba libre, el reintento escribe con permiso de sobrescribir en vez de
  responder "ya existe".
- **Timeouts por nodo** (`langgraph>=1.2`): `add_node(..., timeout=60 | timedelta | TimeoutPolicy(run_timeout=...,
  idle_timeout=...))`. Solo en nodos **async**: un nodo sync con `timeout` se rechaza al compilar. Al vencer lanza
  `NodeTimeoutError`, reintentable por defecto, y descarta las escrituras del intento. `idle_timeout` se reinicia con
  progreso; con `refresh_on="heartbeat"`, solo con `runtime.heartbeat()`. Hay `error_handler` por nodo para cuando se
  agotan los reintentos. **POR VERIFICAR**: no se corrió.
- Si un nodo falla después de un efecto lateral, el reintento lo repite: usar claves de idempotencia.
- Si el proceso cae antes del primer checkpoint durable, el thread es indistinguible de uno que nunca existió. Para
  distinguirlos, registrar la admisión fuera del checkpointer (patrón outbox).
- **Las salidas cierran lo que abrió el inicio** ✔ᶜ: si el primer nodo abre un efecto externo que sigue vivo (una
  grabación de pantalla, un lock, un contenedor, un job), toda ruta que termine el grafo antes de tiempo (detener por
  presupuesto, falla, rechazo o cancelación desde un `interrupt`) pasa por un nodo de cierre que lo apaga. Cancelar
  no va directo a `END`: va a ese nodo, que también decide el motivo final. El cierre comprueba que el efecto sea
  de esta corrida (no apagar lo que ya estaba andando por otra) y es idempotente. Patrón:

  ```python
  def detener(estado):            # todas las salidas tempranas llegan aquí
      if estado.get("grabando"):  # lo abrió el nodo inicial de esta corrida
          grabadora.detener(estado["carpeta"])
      return {"final": "cancelado" if estado.get("cancelado") else "sin_aprobar"}

  g.add_conditional_edges("aprobar", ruta, ["publicar", "detener"])  # no [..., END]
  g.add_edge("detener", END)
  ```

## 7. Subgrafos y multiagente (`use-subgraphs`)

Un subgrafo es un grafo compilado usado como nodo.
- **Con claves compartidas**: `add_node("sub", subgrafo_compilado)` ✔.
- **Con esquemas distintos**: invocarlo dentro de una función nodo que traduce el estado de ida y de vuelta. Es el
  patrón para darle a cada agente su propio historial privado.
- Persistencia del subgrafo según `compile(checkpointer=...)`; el padre debe tener checkpointer para interrupts,
  inspección y memoria:
  - `None` (por defecto): *per-invocation*, hereda el checkpointer del padre; admite interrupts. Es el adecuado para
    la mayoría de los multiagentes.
  - `True`: *per-thread*; acumula memoria entre llamadas; sin tool calls paralelas. No llamar el mismo subgrafo dos
    veces en un nodo.
  - `False`: sin checkpoints, como una función; sin interrupts ni recuperación.
- Streaming de subgrafos: `graph.stream(..., subgraphs=True, stream_mode="updates", version="v2")`; `ns` dice de qué
  subgrafo viene cada parte ✔.
- Patrones multiagente (supervisor, handoffs, router, subagentes como tools) en `langchain/multi-agent`. **POR
  VERIFICAR**: estado actual de `langgraph-supervisor` (`migrate/langgraph-supervisor`).

## 8. Streaming (`streaming`, `event-streaming`)

- **Vía principal**: `stream(..., stream_mode=[...], version="v2")` (LangGraph ≥ 1.1): cada parte es
  `{"type", "ns", "data"}` ✔. v1 sigue siendo el formato por defecto. Modos: `values`, `updates`, `messages` (tokens del
  LLM y metadata), `custom` (`get_stream_writer()`), `checkpoints`, `tasks`, `tools` (en el tipo público `StreamMode` desde 1.2.25; la tabla de la doc aún no lo lista), `debug`.
- `stream_events` / `astream_events` con `version="v3"`: **deprecados** desde langgraph 1.3.3; una versión futura los
  quita y el código emite "`stream_events(version="v3")` is deprecated. Use `stream()`" ✔. Migrar a `stream()` o
  `invoke(version="v2")` según `migrate/event-streaming` (commit e2624ee397, 2026-12-11). Los ejemplos de la doc
  (subgrafos, memoria, interrupts, HITL) ya usan `stream(..., version="v2")`: subgrafos con `subgraphs=True` y
  `chunk["ns"]` como tupla (en Deep Agents, el segmento `tools:<id>` es el id de la tarea; el del tool call va en
  `lc_subagent_tool_call_id`). Interrupts: con `invoke(..., version="v2")`, `result.interrupts`; en
  `stream(version="v2")`, `chunk["interrupts"]` en chunks `values` o `chunk["data"]["__interrupt__"]` en chunks
  `updates` (commit 302819b0d9). Canales propios: `get_stream_writer()` con `stream_mode="custom"` y `part["data"]`
  (commit e2624ee397). En langchain 1.7.0 también quedan deprecados los hooks de streaming de eventos v3 del agente
  (#42405, https://github.com/langchain-ai/langchain/releases, 2026-12-19).

## 9. Despliegue

- Local: `pip install -U "langgraph-cli[inmem]"` (Python ≥ 3.11), `langgraph.json` con
  `{"dependencies": ["."], "graphs": {"agente": "./agente.py:graph"}, "env": ".env"}` y `langgraph dev` (API en
  `http://127.0.0.1:2024`, Studio en smith.langchain.com, `--tunnel` opcional). Es modo en memoria, solo para
  desarrollo (`local-server`, `application-structure`).
- Producción: **LangSmith Agent Server** (antes "LangSmith Deployment", renombrado el 2026-11-12): Cloud, híbrido,
  standalone o self-hosted con control plane (`deploy`; en la doc de LangSmith, `deploy-overview`). Cliente:
  `langgraph_sdk.get_client` / `get_sync_client`. **POR VERIFICAR**: no se desplegó nada.
- Alternativa propia: el grafo compilado es una librería; se puede servir con tu propia API y un checkpointer de
  Postgres. Ahí la autenticación, la cola y el streaming los pones tú.
- Trazas (`observability`): la doc crea un agente en LangSmith antes de enviar trazas y configura
  `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, `LANGSMITH_AGENT_ID` y `LANGSMITH_AGENT_ENVIRONMENT`.
- UI (`ui`): la doc recomienda `useStream` con AI Elements, CopilotKit, assistant-ui u OpenUI (2026-12-04).

## 10. Testing (`test`)

Compilar el grafo con `InMemorySaver` y probar nodos sueltos o el grafo con modelos falsos. `ejemplos/` usa
**inyección de dependencias** (puertos `Planificador` y `Verificador`) para probar sin red. En LangChain, los modelos
falsos `GenericFakeChatModel` y `FakeMessagesListChatModel` no implementan `bind_tools`, por eso `calculadora.py`
define `ModeloFalso` ✔.

## 11. Claude como modelo (langchain-anthropic 1.9.1)

- `ChatAnthropic(model="claude-opus-5-5", max_tokens=16000, timeout=120, max_retries=2)` o
  `init_chat_model("anthropic:claude-opus-5-5")`. La librería lee la key de `ANTHROPIC_API_KEY`; en el código, nunca
  la key literal.
- **No pasar `temperature`, `top_p` ni `top_k`** (el quickstart oficial usa `temperature=0`; la página de integración
  de Anthropic dice que hay que quitarlos). La librería lanza `ValueError` con Sonnet 5.5, Fable y Mythos 5.2 si el valor no es el por defecto
  (`temperature=1` y `top_p=1` pasan; `top_k` falla siempre) ✔; con
  Opus 5.5 y Haiku 5.5 no valida, y la doc de Claude manda omitirlos (platform.claude.com, guías de migración).
- **Salida estructurada**: `with_structured_output(Modelo, method="json_schema")` usa `output_config.format` ✔. El
  método por defecto, `function_calling`, en Opus 5.5, Sonnet 5.5, Fable 5.1+ y Mythos 5.2 **no fuerza** la tool
  (esos modelos rechazan `tool_choice` forzado): la librería avisa y, si el modelo no llama a la tool, lanza
  `OutputParserException` de forma intermitente (docstring de `chat_models.py`, 1.9.0). Haiku 5.5 acepta
  `tool_choice` forzado, pero `json_schema` sigue siendo lo recomendable.
- `bind_tools` no fuerza `tool_choice` (payload inspeccionado ✔). Si se pasó `thinking` adaptive o enabled al
  constructor, un `tool_choice` forzado se quita con aviso; si no, `bind_tools(..., tool_choice="any")` llega a la
  API y Opus 5.5 lo rechaza (guía de migración de Opus 5.5).
- Sin `max_tokens`, la librería pide el máximo del perfil (128000 en Opus 5.5, Sonnet 5.5, Haiku 5.5 y Fable 5.2) ✔.
  Para llamadas sin streaming conviene acotarlo.
- **Effort**: `reasoning_effort` (alias `effort`) va en `output_config["effort"]`; si se pasan ambos, gana `effort`.
- **Thinking**: Opus 5.5, Fable 5.2 y Mythos 5.2 piensan siempre (adaptativo); `thinking={"type": "disabled"}` o un
  presupuesto manual dan 400 (con Fable, Mythos y Sonnet 5.5, y en Opus 5.5 con presupuesto manual o `disabled` con effort xhigh o max, la
  librería lo frena antes con `ValueError`). Sonnet 5.5
  tampoco admite `disabled` y usa `{"type": "between_tools"}`. Haiku 5.5 acepta `disabled`. Ambos, solo con effort
  `high` o menor (https://platform.claude.com/docs/en/build-with-claude/thinking/turn-off, 2026-12-22). En Opus 5.5 y Haiku 5.5, terminar `messages` con un `AIMessage` (prefill) da 400.
- Desde 1.7.11, en `with_structured_output` (tool no forzada) un rechazo lanza `ModelRefusalError`: capturarlo en el
  nodo, no reintentarlo a ciegas. Un `invoke` normal devuelve un `AIMessage` con `stop_reason="refusal"`; en agentes,
  `ModelRefusalMiddleware`.
  1.9.0 agrega `stream_chunk_timeout`.
- Desde 1.9.1, contra la API de Anthropic (o el gateway de LangSmith) un stream que termina sin `stop_reason` lanza
  `IncompleteStreamError` de `langchain_core.exceptions`, en vez de devolver una respuesta cortada como completa ✔
  (código de `chat_models.py`). No se exige con `base_url` propio, `client`/`async_client` propio o una subclase con
  cliente propio (un `http_client` propio sí la mantiene), salvo `require_finish_signal=True`. Es reintentable
  (`is_retryable = True`): la `RetryPolicy` por defecto la reintenta ✔ y en `create_agent` lo hace
  `ModelRetryMiddleware` (release langchain-anthropic==1.9.1, 2026-12-11).
- **POR VERIFICAR**: ninguna llamada real a Claude se ejecutó (sin `ANTHROPIC_API_KEY`). Se verificó el payload que se
  enviaría y el código de `langchain-anthropic` en `master`, no la respuesta.
