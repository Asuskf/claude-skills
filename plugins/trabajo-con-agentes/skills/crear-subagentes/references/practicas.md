# Subagentes: detalle de cada práctica

Cada práctica dice qué hacer, por qué y de dónde sale. Fuentes: [A] Building effective agents, [B] How we built our
multi-agent research system, [S] Claude Code sub-agents, [T] Claude Code agent teams, [SDK-O] Agent SDK overview,
[SDK-Q] quickstart, [SDK-S] SDK subagents, [D] claude-agent-sdk-demos. URLs en `fuentes.md`. Leídas el 2026-12-02;
WebFetch pasa la página por un resumidor, así que las cifras marcadas POR VERIFICAR conviene cotejarlas en el texto.

## 1. Patrones de Anthropic [A]

- **Workflow** = el LLM sigue caminos definidos en código. **Agente** = el LLM decide su proceso y sus herramientas.
  Workflow para tareas bien definidas y previsibles; agente para tareas abiertas.
- **Simplicidad primero**: la solución más simple que funcione; muchas veces basta una llamada bien hecha con
  recuperación y ejemplos. Un agente cambia latencia y costo por resultado.
- Frameworks: aceleran pero esconden prompts; entender lo que hay debajo.
- Patrones y cuándo usarlos:
  - **Prompt chaining**: subtareas fijas en secuencia con controles entre pasos. No si las subtareas no son fijas.
  - **Routing**: clasificar y mandar a un prompt o modelo especializado (fácil → barato). No si no se puede
    clasificar con precisión.
  - **Paralelización**: *sectioning* (partes independientes, una por llamada) o *voting* (la misma tarea varias
    veces y un umbral). Para velocidad o más confianza.
  - **Orchestrator-workers**: un LLM divide, delega y sintetiza cuando las subtareas no se pueden prever (cambios en
    varios archivos, búsqueda en varias fuentes). Es el patrón de "leer → revisar → concluir".
  - **Evaluator-optimizer**: uno genera, otro critica, en bucle. Cuando hay criterios claros y el feedback mejora
    de forma medible. Es maker/checker.
  - **Agente autónomo**: bucle guiado por el entorno, con condición de parada (máximo de iteraciones), sandbox y
    guardrails; los errores se acumulan.
- Tres principios: simplicidad, transparencia (mostrar el plan) e interfaz agente-computadora (ACI) cuidada.
- **Herramientas**: descripciones como para un desarrollador junior (ejemplos, casos límite, diferencia con las
  parecidas); probar muchas entradas; *poka-yoke* (argumentos que hacen difícil equivocarse; exigir rutas absolutas
  eliminó errores en SWE-bench). Evitar que el modelo cuente líneas o escape código dentro de JSON.

## 2. Multiagente: cuándo, cuánto cuesta, cuánto escalar [B]

- Líder Opus 4 + subagentes Sonnet 4 superó en **90,2 %** a Opus 4 solo en su evaluación interna de investigación.
- Costo: un agente ≈ **4×** los tokens de un chat; multiagente ≈ **15×**.
- En BrowseComp, tokens, número de llamadas a herramientas y modelo explican el **95 %** de la varianza; los tokens
  solos el **80 %**. Multiagente funciona sobre todo porque gasta más tokens en paralelo.
- **Sí**: tareas muy paralelizables, que no caben en una ventana o usan muchas herramientas, y cuyo valor paga el
  costo. **No**: todos necesitan el mismo contexto o hay muchas dependencias (la mayoría del código).
- Escalar: dato simple = 1 agente con 3-10 llamadas; comparación = 2-4 subagentes con 10-15 llamadas cada uno;
  investigación compleja = más de 10.
- El líder lanza **3-5** subagentes a la vez y cada uno usa varias herramientas en paralelo: el tiempo de consultas
  complejas bajó hasta un 90 %.
- El líder guarda el plan fuera del contexto porque el contexto se trunca en tareas largas (umbral ~200 000 tokens).
- Los subagentes escriben su salida en archivos y pasan solo referencias: evita el "game of telephone" y ahorra
  tokens.
- La ejecución síncrona (el líder espera cada lote) es cuello de botella; la asíncrona complica la coordinación.
- Producción: los errores se acumulan; reanudar desde checkpoints, trazado completo, despliegues graduales
  ("rainbow") para no cortar agentes en curso.

## 3. Cómo escribir el brief de delegación [B][S]

- Pensar como el agente: simular con el mismo prompt y herramientas para ver cómo falla.
- Cada subagente necesita **objetivo, formato de salida, herramientas y fuentes, y límites claros**. Con
  instrucciones vagas duplicaban trabajo o se iban a otra cosa.
- Empezar amplio y estrechar después (consultas cortas primero).
- Herramientas con un propósito distinto cada una; el agente prefiere las especializadas. Un agente que probaba
  herramientas reescribió descripciones MCP malas y bajó 40 % el tiempo de las tareas.
- El subagente no ve la conversación [S]: todo lo que necesita va en el brief. Decirle qué ya se descartó evita
  que lo repita.
- A un revisor no se le pasa la hipótesis: un agente al que le das tu conclusión tiende a confirmarla.

## 4. Frontmatter de `.claude/agents/*.md` [S]

- Obligatorios: `name` y `description`. Nombres de campo en camelCase y sensibles a mayúsculas; un campo
  desconocido se ignora sin aviso. El cuerpo es el system prompt.
- El archivo se ignora si: falta `name` o `description`, no empieza con `---`, `name` empieza por `-`, tiene `:` o
  pasa de 256 caracteres, o el YAML es inválido. Diagnóstico: `claude --debug` o
  `claude plugin validate .claude/agents`.
- Prioridad si hay nombres repetidos: managed > `--agents` (JSON, solo esa sesión) > `.claude/agents/` (el más
  cercano al directorio de trabajo) > `~/.claude/agents/` > plugin. Las carpetas se recorren recursivamente; la
  identidad es `name`.
- Recarga: `.claude/agents/` y `~/.claude/agents/` se vigilan; los cambios valen en segundos. Hay que reiniciar con
  `--add-dir` o `--disable-slash-commands`. `/agents` ya no tiene asistente: se le pide a Claude o se edita el archivo
  (POR VERIFICAR: un segundo lector no lo encontró).
- Campos:
  - `tools`: lista permitida (coma o lista YAML). Sin el campo hereda todo. `disallowedTools` se aplica antes; si
    ninguna herramienta de `tools` existe, falla con "zero tools".
  - `model`: `sonnet`, `opus`, `haiku`, `fable`, ID completo o `inherit`. Resolución: parámetro de la invocación >
    `model` del archivo > `CLAUDE_CODE_SUBAGENT_MODEL` > modelo del padre.
  - `permissionMode`: `default` (alias `manual`), `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan`. Sin el campo
    hereda. Si el padre está en `bypassPermissions`, `acceptEdits` o `auto`, manda el del padre; si está en `plan`,
    sigue en `plan`.
  - `maxTurns`: tope; la salida queda parcial y se puede reanudar.
  - `effort`: `low` a `max`; sobrescribe el de la sesión.
  - `skills`: precarga hasta 32 skills completas. No restringe: sin el campo igual descubre skills; para bloquear,
    quitar `Skill` de `tools`.
  - `mcpServers`: por nombre o inline (inline exige carpeta de confianza).
  - `hooks`: activos solo mientras corre el agente; `Stop` se vuelve `SubagentStop`. Además, `SubagentStart` y
    `SubagentStop` en settings con `matcher` = nombre del agente. Los hooks de herramientas de settings también se
    disparan dentro de los subagentes.
  - `memory`: `user` (`~/.claude/agent-memory/<agente>/`), `project` (`.claude/agent-memory/<agente>/`,
    versionable), `local` (`.claude/agent-memory-local/<agente>/`). Carga las primeras 200 líneas o 25 KB de
    `MEMORY.md` y añade Read, Write y Edit.
  - `background: true`: siempre en segundo plano. `isolation: worktree`: worktree temporal.
  - `omitClaudeMd: true`: no carga CLAUDE.md. `autoCompactWindow`: entero ≥ 100000 (`200k` se descarta).
  - `initialPrompt`: solo cuando el agente es la sesión principal (`claude --agent <nombre>`).
  - `color`; `experimental.cacheTtl` (`5m` o `1h`).
- `Agent(worker, researcher)` en `tools` limita qué tipos lanza, pero solo con `--agent`; dentro de un subagente
  se ignora el paréntesis.
- La suma de descripciones de agentes por encima de 15 000 tokens da un aviso al arrancar.

## 5. Herencia, contexto y ciclo de vida [S]

- Un subagente (no fork) arranca con: su prompt (sin el system prompt de Claude Code), la tarea que escribe Claude,
  los CLAUDE.md (salvo Explore, Plan y web-fetch), una foto de `git status` (salvo Explore y Plan) y sus `skills`.
  No recibe la conversación, el output style ni la auto memory.
- Herramientas: las del padre y las MCP, menos AskUserQuestion, EnterPlanMode/ExitPlanMode, Workflow y otras.
- Integrados: **Explore** (busca, sin Edit/Write; niveles quick, medium, very thorough), **Plan**, **general-purpose**
  (todas las herramientas) y otros (`claude-code-guide`, `web-fetch`, `statusline-setup`).
- Anidamiento hasta 3 niveles (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`); concurrencia ≥ 20
  (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`; la cifra viene de [SDK-S], POR VERIFICAR en [S]).
- Desde la conversación principal van en segundo plano por defecto; los permisos que piden aparecen en la sesión
  principal. Ctrl+B manda una tarea al fondo.
- **Fork**: hereda toda la conversación y comparte caché; no puede crear otro fork; se bloquea con `Agent(fork)`.
- Reanudar: `SendMessage` con el id o nombre conserva el historial. Explore y Plan pueden no dar id: para algo que se
  va a continuar, general-purpose o uno propio.
- Transcripts: `~/.claude/projects/{project}/{sessionId}/subagents/agent-{id}.jsonl`, 30 días. No leerlos a mano
  durante la corrida: desbordan el contexto.
- El informe del subagente se escanea y llega marcado como sin autoridad del usuario.
- Cuándo la conversación principal en vez de un subagente: mucho ida y vuelta, contexto compartido, cambio rápido,
  latencia. Patrones de la página: aislar salidas grandes, investigar en paralelo, encadenar subagentes.
- Ejemplo de la página: `code-reviewer` con Bash puede modificar archivos; `db-reader` con un hook `PreToolUse` que
  sale con 2 ante INSERT/UPDATE/DELETE, solo como respaldo de un usuario de BD de solo lectura.

## 6. Agent teams [T]

- Experimental, apagado: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`. Solo en sesión interactiva (no `-p` ni SDK).
- Un líder fijo, compañeros que son sesiones completas, lista de tareas compartida y buzón; se escriben entre sí.
  Un subagente solo le devuelve el resultado a quien lo lanzó.
- Con teams activo, un subagente con nombre se lanza como compañero (salvo fork o `isolation`).
- Sirven para revisión o investigación en paralelo, módulos independientes, hipótesis que compiten. No para tareas
  secuenciales, el mismo archivo o muchas dependencias.
- El compañero hereda el modo de permisos del líder (también bypass) y no se le puede fijar otro al lanzarlo. Carga
  CLAUDE.md, MCP y skills, no el historial: el prompt de lanzamiento lleva el contexto. De la definición de agente
  aplica `tools`, `model`, `disallowedTools`, `effort` y el cuerpo, no `skills`.
- Hooks: `TeammateIdle`, `TaskCreated`, `TaskCompleted` (exit 2 bloquea con feedback).
- Empezar con 3-5 compañeros y 5-6 tareas cada uno; cada uno con sus archivos.
- Límites: un equipo por sesión, sin anidar, `/resume` no restaura compañeros in-process, costo lineal con el número
  de compañeros.

## 7. Agent SDK [SDK-O][SDK-Q][SDK-S][D]

- Claude Code como librería (Python ≥ 3.10: `claude-agent-sdk`; Node ≥ 18.14: `@anthropic-ai/claude-agent-sdk`).
  Entrada principal `query()`, iterador async de mensajes.
- Autenticación por `ANTHROPIC_API_KEY` (el SDK no lee `.env`), o Bedrock/Vertex/Foundry por variables. Un producto
  de terceros no puede usar el login de claude.ai sin aprobación.
- SDK para embeber el agente en una app propia; CLI para trabajo interactivo; desde otros lenguajes,
  `claude -p --output-format json`.
- Subagentes: `agents` en `query()` (recomendado), archivos de `.claude/agents/` (vía `settingSources`) o el
  general-purpose integrado. Si coinciden nombres, gana el de código.
- `AgentDefinition`: obligatorios `description` y `prompt`; opcionales `tools`, `disallowedTools`, `model`, `skills`,
  `memory`, `mcpServers`, `initialPrompt`, `maxTurns`, `background`, `effort`, `permissionMode`.
- Hay que permitir `"Agent"` en `allowedTools`. En el stream: `tool_use` con nombre `Agent` (o `Task` en versiones
  viejas y en `system:init`); los mensajes del subagente traen `parent_tool_use_id`.
- Tope de gasto `max_budget_usd` / `maxBudgetUsd`; límites de profundidad y concurrencia por variables.
- Demo de orquestador + subagentes: **Research Agent** en `claude-agent-sdk-demos` (solo desarrollo local).

## 8. Evaluar un agente [B]

- Empezar pronto con ~20 casos reales: los efectos son grandes y una muestra chica alcanza.
- LLM-as-judge con una rúbrica (exactitud, citas, completitud, calidad de fuentes, eficiencia de herramientas) y nota
  0,0-1,0 más aprobado/suspenso.
- Revisión humana: detecta lo que el juez no ve (preferir fuentes SEO a autorizadas).
- Agentes que cambian estado: evaluar el estado final, no el camino.
- La evaluación mínima es la del paso 5 de la metodología: un pedido que debe dispararlo, uno que no,
  y leer el resultado.
