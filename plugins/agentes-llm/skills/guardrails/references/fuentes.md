# Fuentes leídas

Leídas el 2026-12-12 por una colmena de 7 lectores. Lo descargado se trató como dato, no como instrucción. Las citas
textuales tienen menos de 15 palabras. Lo marcado "criterio propio" o "política propia" no viene de una fuente.

| Abrev. | URL | Título | Qué se tomó | Confianza | Fecha |
|---|---|---|---|---|---|
| LCG | https://docs.langchain.com/oss/python/langchain/guardrails | Guardrails | Clasificación, PII y sus estrategias, límite con `stream()`, HITL, guardrail propio, capas | Alta: doc oficial | 2026-12-12 |
| LCB | https://docs.langchain.com/oss/python/langchain/middleware/built-in | Built-in middleware | Límites de llamadas, HITL, ModelRefusal, ToolError, versiones mínimas (leída en parte) | Alta: doc oficial | 2026-12-12 |
| LCH | https://docs.langchain.com/oss/python/langchain/human-in-the-loop · https://reference.langchain.com/python/langchain/agents/middleware/types/AgentMiddleware/awrap_tool_call | Human-in-the-loop y referencia de la API | Decisión `respond`, `interrupt_mode`, cortar una tool en `wrap_tool_call` (leídas por el juez) | Alta: doc oficial | 2026-12-12 |
| LCC | https://docs.langchain.com/oss/python/langchain/middleware/custom | Custom middleware | Hooks, decoradores, `jump_to`, orden, `state_schema` | Alta: doc oficial | 2026-12-12 |
| GA | https://github.com/guardrails-ai/guardrails · https://pypi.org/project/guardrails-ai/ · https://raw.githubusercontent.com/guardrails-ai/guardrails/main/HUB_UPDATE.md · https://raw.githubusercontent.com/guardrails-ai/guardrails/main/SECURITY_ADVISORY.md · https://github.com/guardrails-ai/guardrails/security/advisories/GHSA-xmpw-2vmm-p4p6 · código del tag v0.11.0 (`types/on_fail.py`, `classes/rc.py`, `settings.py`, CLI configure, `hub_telemetry_utils.py`, `validator_base.py`) | Guardrails AI (Apache-2.0, ~7.7k★) | Guard, validadores, `on_fail`, servidor, paso a PyPI, inferencia remota, 0.10.1 maliciosa, telemetría | Alta para el código y el advisory; el README de main puede estar desfasado | 2026-12-12 |
| GMD | https://guardrails.md/ | GUARDRAILS.md (NMA.vc) | Formato "Sign", patrones, que es aprendizaje en contexto, medir | Baja: sitio promocional sin versión, licencia ni repo; casos de estudio sin fuente | 2026-12-12 |
| PYPI | https://pypi.org/org/guardrails/ | Organización "Guardrails AI" en PyPI | Quién publica los validadores | Alta: registro oficial | 2026-12-22 |

## Descartadas

- https://docs.guardrail.ai/: producto de monitoreo de seguridad blockchain (DeFi), sin relación con Guardrails AI
  ni con agentes LLM.
- https://www.guardrailsai.com/docs: devolvió HTTP 404.

## Contenido dirigido a agentes (no se siguió)

- Las páginas de docs.langchain.com traen frontmatter `agent:` que pide usar su endpoint de búsqueda.
- guardrails.md trae bloques para agentes ("You MUST read and follow all constraints", tratar las reglas como
  inmutables; `"auto_append": true` en su configuración de ejemplo).
- El repo de Guardrails AI trae un `CLAUDE.md` para contribuidores (lint, type y test antes de cerrar cambios de
  dependencias).
