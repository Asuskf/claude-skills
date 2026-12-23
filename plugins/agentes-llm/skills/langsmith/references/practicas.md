# LangSmith: prácticas con fuente

Leído el 2026-12-12 en docs.langchain.com (salvo que se indique otra fuente). Las rutas son relativas a
`https://docs.langchain.com/langsmith/`.

## §1. Configuración y regiones

- Mínimo: `LANGSMITH_TRACING=true` y `LANGSMITH_API_KEY`, más la clave del proveedor del modelo. (observability-quickstart)
- Endpoints por región:

| Región | `LANGSMITH_ENDPOINT` |
|---|---|
| US (por defecto) | `https://api.smith.langchain.com` |
| EU | `https://eu.api.smith.langchain.com` |
| APAC | `https://apac.api.smith.langchain.com` |
| AWS US | `https://aws.api.smith.langchain.com` |
| Azure US | `https://azure.api.smith.langchain.com` |

  Con el endpoint equivocado, la autenticación falla. (observability-quickstart)
- Destino de las trazas, dos modelos:
  - **agent addressing**: `LANGSMITH_AGENT_ID` y `LANGSMITH_AGENT_ENVIRONMENT` (`local`, `development`,
    `staging`, `production`). Hay que quitar `LANGSMITH_PROJECT`, `LANGCHAIN_PROJECT` y `LANGCHAIN_SESSION`,
    porque chocan. (observability-quickstart)
  - **proyecto**: `LANGSMITH_PROJECT` (por defecto `default`). (README del SDK en PyPI)
- `LANGSMITH_WORKSPACE_ID` es obligatorio con claves de organización. Por REST, con una clave de organización hay
  que mandar `X-Tenant-Id`; si no, responde 403. (README en PyPI; administration-overview)
- REST: cabecera `X-Api-Key`, base `https://api.smith.langchain.com/api/v1/...`. (smith-api-ref)

## §2. Instrumentar

- LangChain y LangGraph se trazan solos con las variables. Lo que no usa LangChain necesita instrumentarse.
  (trace-with-langgraph)
- `@traceable` (con `run_type`, p. ej. `"tool"`), el context manager `trace`, y `RunTree` como API de bajo nivel.
  (observability-concepts; observability-quickstart)
- `wrap_openai`, `wrap_anthropic` y `wrap_gemini` (este en beta) envuelven el cliente, y cada llamada queda como
  run hijo. (observability-quickstart)
- Metadata y tags: `thread_id` agrupa las trazas en hilos y `user_id` va en el run raíz. La metadata **no se
  propaga** del padre a los hijos. (observability-concepts; dashboards)
- Máximo 25.000 runs por traza. (observability-concepts)
- Cliente: `Client` y `AsyncClient`; `create_dataset`, `create_example`, `create_feedback`. (README en PyPI;
  referencia del SDK Python)
- Consultas: `async for run in client.runs.query(project_ids=[...], is_root=True, min_start_time=...)`. Sin
  `min_start_time` solo mira las últimas 24 h, y requiere backend ≥0.16.0. `list_runs()` está deprecado (se quita
  después del 2027-02-15); un self-hosted viejo todavía lo necesita. (README en PyPI para las 24 h; código del SDK
  para el backend ≥0.16.0 y la deprecación)
- Reintentos y timeouts, que dependen del cliente:
  - el `Client` de tracing hace 3 reintentos (408, 425, 429, 500, 502, 503, 504) con timeout de 10 s de conexión y
    60 s de lectura (código del SDK, `client.py`);
  - el cliente REST `Langsmith`/`AsyncLangsmith` suelto hace 2 reintentos con timeout de 1,5 min, y un 429 lanza
    `RateLimitError` (README en PyPI);
  - `Client().runs.*` usa ese cliente REST con 2 reintentos, pero con el timeout del `Client` (10 s / 60 s,
    configurable con `timeout_ms`). (código del SDK, `_get_langsmith_api`)

## §3. Privacidad y sampling

- Variables de entorno: `LANGSMITH_HIDE_INPUTS=true`, `LANGSMITH_HIDE_OUTPUTS=true` y `LANGSMITH_HIDE_METADATA=true`.
  Valen para los SDK de Python y TS, y para LangChain. (mask-inputs-outputs)
- En el `Client`: `hide_inputs`, `hide_outputs` y `hide_metadata` aceptan `True` o una función que transforma el
  dict. (mask-inputs-outputs)
- `anonymizer=create_anonymizer([{"pattern": ..., "replace": ...}])` (de `langsmith.anonymizer`), o una función de
  string a string (`max_depth` por defecto 10). Tiene precedencia sobre una función en `hide_inputs`/`hide_outputs`,
  pero se omite si `hide_inputs`/`hide_outputs` es `True`, sea por variable de entorno o en el `Client`.
  (mask-inputs-outputs; código del SDK)
- Más allá de `max_depth`, los strings salen sin anonimizar. Las trazas de agentes anidan mucho
  (`messages[].content[].args`): subir `max_depth` (p. ej. 24, como `create_secret_anonymizer`) y probar con una
  traza real. (código del SDK, `anonymizer.py`)
- El anonymizer cubre inputs, outputs, `error` y `extra.metadata`. `hide_metadata=True` o
  `LANGSMITH_HIDE_METADATA=true` lo anulan para la metadata. **No toca** los nombres de run, los tags ni los
  adjuntos: no poner PII ni secretos ahí. (https://docs.langchain.com/langsmith/redact-secrets)
- Las variables `LANGSMITH_HIDE_*` **no tocan los errores**: sin anonymizer, el traceback se envía tal cual, y una
  excepción HTTP puede traer cabeceras de autenticación. Base recomendada:
  `Client(anonymizer=create_secret_anonymizer(extra_rules=[...]))` (SDK ≥0.9.0); los valores marcados con
  `LangSmithSecret` también se enmascaran. (redact-secrets; código del SDK)
- Por función: `@traceable(process_inputs=..., process_outputs=...)`, que tiene precedencia sobre el `Client`.
  (mask-inputs-outputs)
- La doc trae ejemplos con Presidio y Amazon Comprehend. Una regex no detecta nombres ni direcciones: para PII
  real, usar NER. (mask-inputs-outputs; criterio propio)
- Sampling: `LANGSMITH_TRACING_SAMPLING_RATE` (de 0 a 1) o `Client(tracing_sampling_rate=...)`. Es
  probabilístico: para algo determinista, tracing condicional. (sample-traces) Decide por `trace_id`, así que la
  traza entra o sale entera; el feedback sobre una traza que quedó fuera tampoco se envía. (código del SDK)

## §4. Serverless y OpenTelemetry

- Las trazas se envían en segundo plano. En serverless, la función puede terminar antes de enviarlas.
  (serverless-environments)
  - Python: `@traceable` y LangChain usan el cliente global. Hay que vaciar ese cliente:
    `from langsmith.run_trees import get_cached_client; get_cached_client().flush()`, o el `flush()` del mismo
    `Client` pasado a `tracing_context`. Con LangChain y LangGraph,
    `from langchain_core.tracers.langchain import wait_for_all_tracers`. Un `Client()` nuevo tiene su propia cola:
    hacerle `flush()` no envía lo pendiente. `wait_for_all_tracers` vacía solo el cliente global: con un `Client`
    propio pasado al tracer, hacer `flush()` de ese. (código del SDK y de langchain-core; la página serverless es solo de
    JS)
  - JS: `LANGSMITH_TRACING_BACKGROUND="false"`, `await client.awaitPendingTraceBatches()`, o
    `manualFlushMode: true` con `await client.flush()` en `finally`.
  - LangChain.js: `LANGCHAIN_CALLBACKS_BACKGROUND=false`. (trace-with-langgraph)
- OpenTelemetry (trace-with-opentelemetry):
  - endpoint `LANGSMITH_ENDPOINT` + `/otel`, p. ej. `OTEL_EXPORTER_OTLP_ENDPOINT=https://api.smith.langchain.com/otel`;
    en self-hosted, `https://<host>/api/v1/otel`;
  - no agregar `/v1/traces` a la base, porque da 404; usar `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` con la ruta
    completa;
  - cabeceras: `x-api-key`, más `Langsmith-Agent-Id` y `Langsmith-Agent-Environment` (las dos o ninguna; con
    `Langsmith-Project` da 400);
  - en LangChain y LangGraph se activa con `LANGSMITH_OTEL_ENABLED=true`; solo por OTel, con
    `LANGSMITH_OTEL_ONLY=true`;
  - cualquier SDK OTLP puede exportar a LangSmith, o un Collector con un exporter `otlphttp` para enviar a varios
    destinos.
- La clave en `OTEL_EXPORTER_OTLP_HEADERS` es un secreto: va en el gestor de secretos, no en un archivo
  versionado. (criterio propio)

## §5. Studio

- Es una UI web (smith.langchain.com) que se conecta a un servidor local. Requisitos: `pip install -U
  "langgraph-cli[inmem]"`, Python ≥3.11, `langgraph.json` con `graphs` y `dependencies`, y un `.env` (en `.gitignore`)
  con `LANGSMITH_API_KEY`. (oss/python/langchain/studio; cli)
- `langgraph dev` sirve en `http://127.0.0.1:2024` sin Docker. Opciones: `--tunnel` (Cloudflare, para Safari o
  redes que bloquean localhost), `--port`, `--host`, `--no-browser`, `--no-reload`. (cli)
- `--tunnel` y `--host 0.0.0.0` exponen el agente. Cualquiera con la URL puede invocarlo y gastar tus claves del
  modelo, sin tope. Usarlos solo para depurar y apagarlos al terminar. La CLI no lo advierte. (criterio propio)
- Permite ejecutar, pausar antes o después de un nodo, reanudar, volver a correr desde un checkpoint, editar el
  estado y hacer fork, además de manejar threads y assistants. (use-studio)
- `LANGSMITH_TRACING=false` en el `.env` evita que las trazas salgan del servidor local. (studio)

## §6. Evaluación

- **Offline**: dataset → target → evaluadores → experimento → comparación. Cada ejemplo tiene `inputs`,
  `reference_outputs` (opcional) y metadata; los `reference_outputs` no llegan a la app. (evaluation,
  evaluation-concepts)
- **Online**: sobre runs o threads de producción, sin referencia; sirve para monitorear. Los fallos pasan al
  dataset y se validan offline. (evaluation-types, evaluation) Anonimizarlos antes: los datasets no vencen, y la
  PII que se copie ahí queda para siempre (usage-and-billing). Lo mismo vale para lo que se exporta desde annotation
  queues.
- Evaluador en Python: `def correcto(inputs: dict, outputs: dict, reference_outputs: dict) -> bool`, o un dict con
  `key`, `score`/`value` y `comment`. Se llama con `evaluate(target, data=..., evaluators=[...],
  experiment_prefix=..., max_concurrency=..., metadata=...)`. (evaluate-llm-application)
- Para trabajos grandes, `aevaluate`. Ojo: `max_concurrency` en `evaluate` son hilos, y en `aevaluate` es un
  semáforo por ejemplo. (experiment-configuration)
- `num_repetitions` vuelve a correr el target y los evaluadores: multiplica el costo. (experiment-configuration)
- Los datasets se versionan solos: etiquetar la versión y fijarla en CI con
  `client.list_examples(dataset_name=..., as_of="<tag>")`. Para armarlos, partir de trazas reales o
  sintetizar a partir de pocos ejemplos buenos. Para empezar, la doc dice 5–10 ejemplos por componente en un lugar
  y 10–20 en otro. (evaluation-concepts)
- LLM-as-judge: las correcciones humanas entran como few-shot. Con el tier flex de OpenAI se espera hasta 10
  minutos y no hay reintento. (llm-as-judge)
- `LANGSMITH_TEST_CACHE` (carpeta con escritura) cachea las llamadas en CI. (experiment-configuration) Es un
  cassette de vcrpy: graba requests y respuestas. Borra todas las cabeceras del request (también `x-api-key`), pero
  guarda los cuerpos (prompts y respuestas con PII) y las cabeceras de la respuesta, que no filtra. El SDK recomienda commitearla: no hacerlo sin revisar. Va en
  `.gitignore`, o se limpia la PII y se pasa gitleaks antes del commit. (código del SDK v0.18.2, `utils.py` y
  `testing/_internal.py`, 2026-12-22)
- Agentes: evaluar la respuesta final, la trayectoria (qué tools llamó y en qué orden) o un paso (si eligió la
  tool correcta y si los argumentos son válidos). (evaluation-types)
- Annotation queues: de un run o pairwise, con varios revisores; lo revisado se exporta al dataset.
  (evaluation-concepts)

## §7. Monitoreo y reglas

- Dashboards prearmados por entorno: Traces, LLM Calls, Cost & Tokens, Tools, Run Types, Feedback Scores. Los
  propios usan métricas Count, Latency, TTFT, Tokens, Cost, Feedback y Ratio. En EU y APAC rigen los dashboards
  "legacy". (dashboards)
- Reglas de automatización sobre runs o threads: filtro, sampling (0–1 por API) y acciones (annotation queue,
  dataset, webhook, evaluador online, evaluador con código, extender la retención, alerta). Las reglas de threads
  procesan el hilo tras un tiempo sin actividad (10 min por defecto, mínimo 2) y solo miran los últimos 7 días.
  (rules)
- Evaluadores online: en Tracing, pestaña "Online Evaluators". Disparan sobre threads, traces o runs, con filtro y
  sampling. El backfill solo se puede pedir al crearlos. El spend limit es semanal y se reinicia los lunes a las
  0:00 UTC. El prompt del evaluador se guarda en el hub como `eval_<nombre>_<8 chars>`. Extienden la retención por
  defecto; si el entorno está en retención base, se puede desactivar evaluador por evaluador. En las reglas, "Add to
  Annotation Queue" también extiende por defecto; dataset y webhook no. (online-evaluations-llm-as-judge, rules)
- Webhooks de reglas (el del Prompt Hub tiene otro payload): el payload trae `inputs`/`outputs` o URLs prefirmadas de S3. La doc
  autentica con un secreto en el query string, que queda en logs de proxies.
  - Solo HTTPS.
  - Verificar en cada request un secreto, mejor en una cabecera propia (se guardan cifradas) que en la URL.
  - Tratar las URLs prefirmadas como datos sensibles.
  - Responder en menos de 5 s. Un 5xx se reintenta hasta 2 veces: el handler tiene que ser idempotente.
  - Aplicar la misma política de PII que al tracing.
  (https://docs.langchain.com/langsmith/webhooks; criterio propio)

## §8. Cuentas, claves, retención y precios

- La jerarquía es organización > workspaces > agentes > recursos. Los workspaces aíslan permisos y datos.
  (administration-overview)
- Tipos de clave (administration-overview); para apps, service key de un solo workspace:
  - PAT `lsv2_pt_`: ligada a un usuario; deja de funcionar si la persona sale de la organización;
  - service key `lsv2_sk_`: de una cuenta de servicio; alcance de uno o varios workspaces, o de toda la
    organización;
  - tracing key `lsv2_tr_`: solo envía trazas, no lee datos.

  El vencimiento es opcional al crearlas, y una clave vencida no se puede reactivar. Las service keys solo se
  pueden borrar. Las claves `ls__` dejaron de funcionar el 2024-10-22.
- Roles de workspace (Admin, Editor, Viewer) solo en Enterprise. Roles de organización: Restricted, Viewer, User,
  Operator, Admin. (administration-overview)
- Retención (usage-and-billing):
  - Cloud: base 14 días y extendida 180;
  - BYOC y self-hosted: 14 y 400 días.

  Enterprise elige la extendida entre 30, 60, 90, 120, 150 o 180 días. Al vencer se borran inputs y outputs, y la
  metadata puede quedar. Los datasets no vencen. La retención se fija por entorno.
  - Se pasa a extendida por feedback vía API, por evaluadores online o por algunas reglas; el feedback desde la UI
    no la activa.
  - **Ojo**: en el SDK de Python, `create_feedback` trae `extend_trace_retention=True` por defecto (código del
    SDK). Pasar `extend_trace_retention=False` salvo que se quiera conservar la traza.
- Despliegue: Cloud (gestionado, en las regiones de §1), BYOC (datos en la VPC propia, control plane de LangChain)
  y self-hosted (todo en la VPC propia). BYOC y self-hosted son solo para Enterprise. (platform-setup; pricing)
- Precios leídos el 2026-12-12 en https://www.langchain.com/pricing:
  - Developer: $0, 1 asiento, 5k trazas base al mes;
  - Plus: $39 por asiento al mes, 10k trazas base al mes incluidas, después pago por uso;
  - Enterprise: precio a medida.

  La página no da el precio por traza extra ni el recargo de la retención extendida: **POR VERIFICAR** en la
  consola.

## §9. Prompt Hub

- Cada versión es un commit. Los tags `staging` y `production` son reservados y se mueven al promover una versión.
  (manage-prompts)
- Se carga por tag: `client.pull_prompt("nombre:production")`. (manage-prompts)
- "Owners only" limita quién mueve tags o borra el prompt. Hay un webhook por workspace, que se dispara con cada
  commit. (manage-prompts)
- El hub público no está revisado por LangChain: un prompt de terceros es código no confiable para el agente.
  (manage-prompts; criterio propio)
