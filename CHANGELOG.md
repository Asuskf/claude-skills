# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Los plugins no fijan versión: cada
commit en `main` se publica. Aquí se anotan los cambios que alguien que usa las skills debería conocer.

## [Sin publicar]

### Agregado
- `trabajo-con-agentes:harness2`: aplica Harness² (google-research/harness2), que mejora el harness de un agente
  sin tocar el modelo con Propose–Probe–Compose: ediciones de procedimiento (INV) y de dominio (DOM), contraste
  entre réplicas sin ground truth, selección ciega y biblioteca de lecciones con evidencia. Incluye cómo llevarlo a
  CLAUDE.md, skills y subagentes, y cómo instalar, correr, juzgar y reanudar sus benchmarks con sus riesgos (red,
  sandbox de Codex, fuga de rúbricas). Escrita con colmena de 3 lectores y juez Opus. Se mantiene al día sola.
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
- Las cuatro skills que se actualizan solas (`langgraph`, `buenas-practicas-claude-code`, `harness-prompting` y
  `harness2`) responden primero y ofrecen refinar después. Antes, si había novedades, una pregunta corta esperaba a los
  lectores y al juez. Con `actualizar` refinan de inmediato, como antes.
- Auditoría de las 36 skills con Opus 5.6 (2026-12-22): en vez de comprobar que cada frase tuviera fuente, los revisores
  intentaron refutar las afirmaciones más caras y buscaron contradicciones entre skills. Lo que cambia un diseño:
  - `aws-bedrock-agentcore`: un fallo controlado responde HTTP 200 con `estado` y `reintentable`; todo 4xx/5xx llega como
    424. `aws-bedrock-kb`: los permisos de rerank van en el rol de la KB; entran Opus 5.6 y Sonnet 5.6.
  - `aws-deteccion`: los eventos nuevos de S3 en CloudTrail pasan al 18-01-2027, con el selector para excluirlos.
    `aws-observabilidad-costos`: la política de clave de `events.amazonaws.com` no admite `aws:SourceAccount`.
  - `aws-secrets-manager`, `aws-aurora-serverless`, `aws-sqs-pipes`, `aws-api-gateway-http`, `aws-codebuild` y
    `aws-cloudfront-waf`: rotación con `AWSPENDING`, `pg.Pool` y congelado del entorno, qué lleva la DLQ, cabecera
    secreta, login a ECR y precios de WAF desde 2027.
  - `power-query`: los dataflows con lago propio dejan de refrescarse el 10 de abril de 2027, y fechas nuevas de ADBC.
    `azure-synapse-spark`: el destino en Fabric es Runtime 2.0. `azure-synapse`: el cambio de trusted services pasa al
    1 de junio de 2027. `msft-fabric`: F0 (preview).
  - `github`: patrones `**/` en el ruleset de push y planes exactos. `guardrails`: qué organización de PyPI publica los
    validadores. `docker`: seis dudas resueltas.
  - `graph-engineering` y `langgraph` ya no se contradicen: las señales orientan y deciden 3 de 5 criterios.
  - `langgraph`, ejemplo `analista_tpch.py`: el SQL que escribe el modelo ya no puede leer archivos del equipo.
- Cinco descripciones tenían YAML inválido (`: ` sin comillas): `dax`, `azure-synapse`, `aws-codebuild`,
  `aws-secrets-manager` y `crear-subagentes`. `scripts/validar.py` ahora lo detecta y lee las descripciones multilínea.
  `scripts/gen_docs.py` cuenta todas las fuentes y ya no toma una fecha futura del texto como "Última lectura". Los dos
  tienen pruebas (doctest) en CI.
- Las cuatro skills que se actualizan solas ya no marcan como revisado lo que no se leyó ni una revisión que falló: cada
  archivo se anota con su SHA.
  `buenas-practicas-claude-code` vuelve a detectar los digests "What's new".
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
