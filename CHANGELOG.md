# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Los plugins no fijan versión: cada
commit en `main` se publica. Aquí se anotan los cambios que alguien que usa las skills debería conocer.

## [Sin publicar]

### Agregado
- `agentes-llm:langsmith`: especialista en LangSmith. Cubre tracing y regiones, privacidad (ocultar y anonimizar),
  sampling, serverless y flush, OpenTelemetry, Studio, evaluación offline y online, dashboards y reglas, claves,
  retención, precios y Prompt Hub.
- `agentes-llm:guardrails`: guardrails para agentes LLM en código propio. Cubre capas de control, deterministas o
  basados en modelo, el middleware de LangChain (PII, aprobación humana, límites, middleware propio) y Guardrails AI
  (`on_fail`, telemetría y la versión maliciosa 0.10.1). También explica por qué un GUARDRAILS.md es instrucción y
  no imposición.
- `agentes-llm:graph-engineering`: método para diseñar los grafos con que trabajan los agentes, sin atarse a un
  framework. Cubre cuándo un grafo y cuándo un loop, nodos, aristas y topologías, estado con dueño o reducer, topes,
  puertas humanas, observabilidad y grafo de conocimiento como memoria. Escrita con colmena de 5 lectores y jueces
  Opus, a partir de docs de LangChain, posts de Anthropic y fuentes secundarias marcadas como tales.
- Plugin `agentes-llm` con la skill `agentes-llm:langgraph`, que antes era skill de proyecto: grafos, estado y
  reducers, checkpointer, `interrupt`, timeouts por nodo, streaming v2, LangSmith Agent Server, trampas con Claude y
  cuándo elegir LangGraph frente a otros harnesses. Revisada contra langgraph 1.2.25 y langchain 1.5.2 con colmena de
  lectores y juez Opus; ejemplos verificados sin red. Se mantiene al día sola.
- Plugin `contenedores` con la skill `contenedores:docker`: Dockerfile, build checks, caché y secretos de build,
  multi-plataforma, SBOM y provenance, Bake, `docker run`, limpieza, Compose (servicios, secretos, merge, watch,
  jobs), daemon, firewall y logs, a partir de 69 páginas de docs.docker.com, con colmena de lectores y jueces Opus.
- `datos-microsoft:dax`: especialista en el lenguaje DAX (contextos, CALCULATE, relaciones, funciones de tabla y de
  ventana, inteligencia de tiempo clásica y por calendario, consultas, UDF, INFO y restricciones con DirectQuery y
  RLS), a partir de 93 páginas de la referencia oficial, con colmena de lectores y jueces Opus.
- `datos-microsoft:power-query`: especialista en Power Query y M (conectar, plegado y cómo comprobarlo, rendimiento,
  tipos y errores, combinar, privacidad y firewall, seguridad, dataflows, límites de Online), a partir de 72 páginas
  de la documentación oficial, con colmena de lectores y jueces Opus.

### Cambiado
- `power-bi`: el lenguaje DAX pasa a `dax` y Power Query en general a `power-query`; `power-bi` conserva el modelo,
  calculation groups, DAX query view y su guía de Power Query para Power BI.
- `trabajo-con-agentes:buenas-practicas-claude-code`: al día con Claude Code v2.1.346 (sandbox: qué no aísla y
  cómo probarlo; credenciales; terminal de VS Code; `/eval-builder`; hooks en auto mode; códigos de salida de `-p`;
  Claude Tag). Corrige: `disableRemoteControl` no es obsoleta, mantiene Remote Control apagado.
- `agentes-llm:langgraph`: al día con langgraph 1.3.3 y langchain 1.6.0 (Python ≥3.11, `stream_events` v3
  deprecado, `IncompleteStreamError`, middleware nuevo); ejemplos verificados de nuevo sin red.
- `crear-subagentes` y `CONTRIBUTING.md`: el juez que valida una skill o un agente es Opus con esfuerzo alto, y un
  segundo juez Opus revisa lo corregido si hubo un hallazgo alto.
- `buenas-practicas-claude-code`: refinada con Claude Code v2.1.331–v2.1.335. Se agregaron Claude Approvals, `/ship`,
  `/steward` y PR Steward, compartir sesiones, auto-compact cerca de 400K y endurecimiento de hooks, permisos,
  sandbox y managed settings. Claude Code in Slack pasa a Obsoletas.
- `harness-prompting`: protocolo A/B y prueba de continuidad del proyecto 02. El handoff (T6) queda alineado con la
  plantilla oficial.
- Las dos skills auto-actualizables refinan ahora con una bitácora reanudable (`references/BITACORA.md`), una
  colmena de lectores `web-fetch` en paralelo (un mensaje, máx. 5, brief completo con reglas de seguridad) y un
  juez independiente Opus con esfuerzo alto que solo ve el diff y las fuentes.

## 2026-12-02: primera publicación

### Agregado
- Marketplace `asuskf-skills` con 5 plugins y 28 skills:
  - `aws` (17)
  - `terraform` (2)
  - `datos-microsoft` (4)
  - `trabajo-con-agentes` (3)
  - `git-github` (2)
- Patrón de contexto de proyecto: cada skill lee `docs/skills/<skill>.md` del repo en el que se usa.
- Documentación por plugin y por skill (`README.md` generado), plantillas y guía de contribución.
- CI: `scripts/validar.py`, `claude plugin validate` y gitleaks.
