---
name: langsmith
description: Especialista en LangSmith, la plataforma de LangChain para trazar, evaluar y monitorear agentes LLM. Cubre tracing (variables, regiones, @traceable, wrappers, metadata), privacidad (ocultar inputs, outputs y metadata, anonymizer, sampling), serverless y flush, OpenTelemetry, Studio con langgraph dev, evaluación offline y online (datasets, evaluadores, LLM-as-judge, experimentos), dashboards y reglas de automatización, claves de API, workspaces, retención, precios y Prompt Hub. Úsala para instrumentar una app, depurar trazas que no llegan, armar un experimento, configurar un evaluador online o revisar costos y retención. Se dispara con "LangSmith", "trazas de LangChain", "LANGSMITH_TRACING", "@traceable", "no aparecen las trazas", "Studio de LangSmith", "trazas de langgraph dev", "dataset de evaluación", "evaluate()", "LLM-as-judge", "online evaluator", "ocultar inputs en LangSmith", "retención de trazas". La API de LangGraph va en `langgraph`; guardrails, en `guardrails`.
argument-hint: "[instrumentar <app>|evaluar <app>|privacidad|depurar-trazas|costos]"
---

# LangSmith

LangSmith recibe las trazas de una app LLM (cada traza es un árbol de *runs*), las guarda por un tiempo según el plan,
y permite evaluar con datasets, monitorear con dashboards y reglas, y versionar prompts. Funciona con o sin
LangChain.

Archivos:
- `references/practicas.md`: §1 configuración y regiones; §2 instrumentar; §3 privacidad y sampling; §4 serverless
  y OpenTelemetry; §5 Studio; §6 evaluación; §7 monitoreo y reglas; §8 cuentas, claves, retención y precios;
  §9 Prompt Hub.
- `references/fuentes.md`: páginas leídas.

Skills vecinas: grafos, `interrupt` y checkpointer en **`agentes-llm:langgraph`**, igual que servir o desplegar el
grafo (`langgraph dev`, Agent Server);
controles de seguridad del agente en **`agentes-llm:guardrails`**; diseño del grafo en
**`agentes-llm:graph-engineering`**.

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/langsmith.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico,
salvo en seguridad y manejo de datos: ahí se aplica lo más estricto.

## Buenas prácticas

1. Activar con `LANGSMITH_TRACING=true` y `LANGSMITH_API_KEY` leída del entorno, nunca escrita en el código. Fuera
   de US, `LANGSMITH_ENDPOINT` con la URL de la región: con el endpoint equivocado, la autenticación falla. (fuente:
   https://docs.langchain.com/langsmith/observability-quickstart)
2. LangChain y LangGraph se trazan solos con las variables. El código propio y los SDK de modelos se trazan con
   `@traceable` y `wrap_anthropic`/`wrap_openai`. (fuente: https://docs.langchain.com/langsmith/trace-with-langgraph)
3. Con PII, ocultar antes de enviar: `LANGSMITH_HIDE_INPUTS`/`LANGSMITH_HIDE_OUTPUTS`/`LANGSMITH_HIDE_METADATA`,
   o un `anonymizer` en el `Client`. Todo lo que no se oculta llega a LangSmith y queda retenido según el plan.
   Las variables `HIDE_*` no tocan el campo `error` (excepción y traceback). Solo lo limpian el anonymizer (base:
   `create_secret_anonymizer()`, SDK ≥0.9.0) o un valor marcado con `LangSmithSecret`. Ni el anonymizer ni `HIDE_*`
   tocan los nombres de run, los tags ni los adjuntos: no poner PII ni secretos ahí. (fuente:
   https://docs.langchain.com/langsmith/mask-inputs-outputs y https://docs.langchain.com/langsmith/redact-secrets)
4. En producción con mucho volumen, usar `LANGSMITH_TRACING_SAMPLING_RATE` (de 0 a 1). Es probabilístico: para
   trazar siempre ciertos casos, hace falta tracing condicional. (fuente: https://docs.langchain.com/langsmith/sample-traces)
5. En serverless y en scripts cortos, las trazas se envían en segundo plano y se pierden si el proceso termina
   antes. En Python, vaciar el cliente que realmente traza: `get_cached_client().flush()` (o el mismo `Client`
   pasado a `tracing_context`), o `wait_for_all_tracers()` de `langchain_core.tracers.langchain` con LangChain. Un
   `Client()` nuevo tiene su propia cola: hacerle `flush()` no sirve. En JS, `LANGSMITH_TRACING_BACKGROUND=false` o
   `awaitPendingTraceBatches()`. (fuente: código del SDK; https://docs.langchain.com/langsmith/serverless-environments
   para JS)
6. La metadata no pasa de padre a hijo: poner `thread_id` y `user_id` en cada run por el que se quiera filtrar.
   Usar un id, no el nombre ni el correo. (fuente: https://docs.langchain.com/langsmith/dashboards y
   https://docs.langchain.com/langsmith/observability-concepts)
7. Una clave por uso: PAT (`lsv2_pt_`) para scripts personales, service key (`lsv2_sk_`) limitada a un solo
   workspace para apps, y tracing key (`lsv2_tr_`) para lo que solo envía trazas, porque no puede leer datos (es de
   la organización, pero se limita a los workspaces que se eligen al crearla). Evitar las service keys con alcance
   de organización y ponerles vencimiento a todas las claves. (fuente:
   https://docs.langchain.com/langsmith/administration-overview)
8. Evaluar offline antes de desplegar (dataset → `evaluate` → comparar experimentos) y online en producción, con
   sampling y spend limit. Los fallos de producción pasan al dataset, anonimizados antes: los datasets no vencen, y
   la PII que se copie ahí queda para siempre. (fuente:
   https://docs.langchain.com/langsmith/evaluation)
9. Repetir los experimentos (`num_repetitions`), porque el LLM varía. Fijar en CI la versión del dataset con
   `client.list_examples(dataset_name=..., as_of="<tag>")`. `LANGSMITH_TEST_CACHE` evita pagar dos veces, pero su
   carpeta graba requests y respuestas: filtra `authorization` pero no `x-api-key` (la clave de Anthropic), y guarda
   prompts con PII. Ponerla en `.gitignore`, o limpiarla y pasar gitleaks antes de commitear. (fuente:
   https://docs.langchain.com/langsmith/experiment-configuration, evaluation-concepts; código del SDK)
10. Calibrar el LLM-as-judge con correcciones humanas (few-shot) y revisar sus fallos con annotation queues. (fuente:
    https://docs.langchain.com/langsmith/llm-as-judge)
11. Studio (`langgraph dev`) envía trazas a LangSmith. Para que nada salga de la máquina, `LANGSMITH_TRACING=false`
    en el `.env`, que va en `.gitignore`. `--tunnel` y `--host 0.0.0.0` exponen el agente, que gasta tus claves del modelo: solo para
    depurar, y apagarlo al terminar. (fuente: https://docs.langchain.com/oss/python/langchain/studio y
    https://docs.langchain.com/langsmith/cli)
12. Pasan la traza a retención extendida (180 días en Cloud, 400 por defecto en BYOC y self-hosted), con más costo
    y la PII guardada más tiempo:
    - los evaluadores online (por defecto);
    - la acción "Add to Annotation Queue" de las reglas;
    - el feedback por SDK de Python, que pasa `extend_trace_retention=True` por defecto;
    - el feedback por API con ese flag.
    Pasar `extend_trace_retention=False` salvo que se quiera conservar la traza, y filtrar y muestrear antes de
    activar evaluadores. (fuente: https://docs.langchain.com/langsmith/usage-and-billing; código del SDK)
13. Cargar los prompts del Prompt Hub por tag (`nombre:production`), no por el último commit, y marcar "Owners only"
    para controlar quién mueve los tags. El hub público no está revisado por LangChain. (fuente:
    https://docs.langchain.com/langsmith/manage-prompts)

## Cifras y versiones que importan

| Qué | Valor | Fuente |
|---|---|---|
| SDK `langsmith` | 0.16.12 (leído el 2026-12-12) | https://pypi.org/project/langsmith/ |
| `langgraph-cli` para Studio | Python ≥3.11 | https://docs.langchain.com/langsmith/cli |
| Retención Cloud | base 14 días; extendida 180 (Enterprise elige 30, 60, 90, 120, 150 o 180) | usage-and-billing |
| Retención BYOC / self-hosted | 14 / 400 días (self-hosted configurable) | usage-and-billing |
| Runs por traza | 25.000 como máximo | observability-concepts |
| `Client` de tracing | 3 reintentos (408, 425, 429, 500, 502, 503, 504); timeout de 10 s de conexión y 60 s de lectura | código del SDK |
| `Client().runs.*` | 2 reintentos, con el timeout del `Client` (configurable con `timeout_ms`) | código del SDK |
| Cliente REST `Langsmith()` suelto | 2 reintentos; timeout de 1,5 min | PyPI README |
| Plan Developer | $0, 1 asiento, 5k trazas base al mes (leído el 2026-12-12) | https://www.langchain.com/pricing |
| Plan Plus | $39 por asiento al mes, 10k trazas base al mes incluidas (leído el 2026-12-12) | https://www.langchain.com/pricing |

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| Clave de LangSmith en el código o en el repo | Variable de entorno o gestor de secretos; `.env.example` con placeholder |
| Trazar PII tal cual | `LANGSMITH_HIDE_*` o un `anonymizer` antes de enviar |
| Usar el PAT personal en una app desplegada | Service key de un solo workspace con vencimiento, o tracing key si solo envía |
| `client.create_feedback(...)` sin más | `extend_trace_retention=False` salvo que se quiera conservar la traza |
| Webhook con el secreto en la URL o por HTTP | HTTPS y secreto verificado en una cabecera |
| Lambda o script que termina sin `flush()`, o `flush()` sobre un `Client()` nuevo | `get_cached_client().flush()` o `wait_for_all_tracers()` en `finally` |
| `LANGSMITH_PROJECT` junto con `LANGSMITH_AGENT_ID` | Elegir uno: con agent addressing, quitar `LANGSMITH_PROJECT`/`LANGCHAIN_PROJECT` |
| En OTel, agregar `/v1/traces` a la URL base | Base `.../otel`, o `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` con la ruta completa |
| Evaluador online sobre el 100 % sin límite | Filtro, sampling y spend limit |
| Un solo experimento para decidir | `num_repetitions` y comparar experimentos |
| Esperar que la metadata del padre llegue a los hijos | Poner la metadata en cada run |

## Checklist de revisión

- [ ] ¿La clave sale del entorno, es del tipo correcto y vence?
- [ ] ¿El endpoint corresponde a la región de la cuenta?
- [ ] ¿La PII se oculta o anonimiza antes de enviar (inputs, outputs, metadata y errores), y no va en nombres de
  run, tags ni adjuntos?
- [ ] ¿La caché de `LANGSMITH_TEST_CACHE` está fuera del repo o limpia de claves y PII?
- [ ] ¿Hay sampling si el volumen es alto?
- [ ] ¿Los procesos cortos hacen `flush()` del cliente que realmente traza?
- [ ] ¿El feedback por SDK pasa `extend_trace_retention=False` si no hace falta conservar la traza?
- [ ] ¿Los webhooks usan HTTPS y un secreto verificado?
- [ ] ¿Cada run filtrable tiene su metadata, con ids y no datos personales?
- [ ] ¿Hay dataset versionado, evaluadores y repeticiones antes de desplegar?
- [ ] ¿Los evaluadores online tienen filtro, sampling y spend limit, y se sabe que extienden la retención?
- [ ] ¿Los prompts se cargan por tag, con "Owners only"?
