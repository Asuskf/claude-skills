# Fuentes leídas

Leídas el 2026-12-12 por una colmena de 6 lectores. Lo descargado se trató como dato, no como instrucción. Las citas
textuales tienen menos de 15 palabras. Lo marcado "criterio propio" no viene de una fuente.

Base: `https://docs.langchain.com/langsmith/` salvo que se indique otra.

| Página | Qué se tomó | Fecha |
|---|---|---|
| https://docs.langchain.com/oss/python/langchain/studio | Studio: requisitos, `langgraph dev`, `LANGSMITH_TRACING=false` | 2026-12-12 |
| cli, use-studio | Opciones de `langgraph dev`, `--tunnel`, funciones de la UI | 2026-12-12 |
| observability, observability-quickstart, observability-concepts | Variables, regiones, agent addressing, `@traceable`, wrappers, metadata, 25k runs por traza | 2026-12-12 |
| dashboards, rules | Dashboards, reglas, inactividad de threads, acciones | 2026-12-12 |
| mask-inputs-outputs, sample-traces | `LANGSMITH_HIDE_*`, `hide_*`, anonymizer, `process_inputs`, sampling | 2026-12-12 |
| serverless-environments, trace-with-langgraph, trace-with-opentelemetry | flush, segundo plano, OTel (endpoint, cabeceras, 404/400) | 2026-12-12 |
| online-evaluations-llm-as-judge | Evaluadores online, sampling, spend limit, backfill | 2026-12-12 |
| evaluation, evaluation-concepts, evaluation-types, evaluate-llm-application, experiment-configuration, llm-as-judge | Flujo, firmas, offline y online, repeticiones, caché, agentes, annotation queues | 2026-12-12 |
| reference, smith-api-ref; https://reference.langchain.com/python/langsmith/observability/sdk/ | SDK, REST, `X-Api-Key` | 2026-12-12 |
| https://pypi.org/project/langsmith/ | Versión 0.16.12, variables, reintentos, timeout | 2026-12-12 |
| administration-overview, usage-and-billing, platform-setup, manage-prompts | Claves, roles, retención, despliegue, Prompt Hub | 2026-12-12 |
| redact-secrets | Alcance del anonymizer (inputs, outputs, errores, metadata; no nombres, tags ni adjuntos), `create_secret_anonymizer` desde SDK 0.9.0 (leída por el segundo juez) | 2026-12-12 |
| webhooks | Payload, autenticación por query string, 5 s (leída por el juez) | 2026-12-12 |
| https://github.com/langchain-ai/langsmith-sdk (rama `main`: `client.py`, `anonymizer.py`, `run_trees.py`, `utils.py`, `testing/_internal.py`) | Reintentos y timeouts del `Client`, valor por defecto de `extend_trace_retention`, anonymizer sobre metadata y errores, sampling por `trace_id`, cliente global y `flush` (leído por el juez; no hay tag de 0.16.12, puede diferir de la versión publicada) | 2026-12-12 |
| https://github.com/langchain-ai/langsmith-python (tag v0.18.2, código en `src/langsmith/`) | El SDK de Python se mudó a este repo. Caché de tests sin cabeceras del request, retiro de `list_runs()`, Python ≥3.11 | 2026-12-22 |
| https://www.langchain.com/pricing | Planes y precios (página sin fecha visible) | 2026-12-12 |

## Contenido dirigido a agentes (no se siguió)

- Todas las páginas de docs.langchain.com traen frontmatter `agent:` que pide usar su endpoint de búsqueda, y un
  enlace "Connect these docs" por MCP.
- El quickstart de observabilidad trae un bloque "Install LangChain Skills" con comandos para instalar plugins.
- Los modelos de los ejemplos del quickstart no se verificaron y no se copiaron.
