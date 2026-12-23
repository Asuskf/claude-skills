# Método Harness²

Fuente: repo `google-research/harness2` leído el 2026-12-20. Las citas `[archivo:línea]` son rutas del repo en esa
fecha; las líneas pueden moverse en versiones posteriores. Lo marcado **inferencia** es traducción propia a Claude
Code y no está en el repo.

## Qué es

- Un **harness** es el sistema alrededor del modelo que le permite actuar como agente: prompts, tools, memoria,
  skills, orquestación. **Harnessing** es optimizar ese sistema [README.md:19-21].
- Harness² hace *recursive agent harnessing* en un mundo abierto, es decir, con tareas que no se vieron al diseñar
  el harness, y siempre con los pesos del modelo fijos [README.md:23-25].
- **Recursión por tarea**: Propose–Probe–Compose sobre la tarea actual, sin feedback de ground truth
  [README.md:27-30].
- **Recursión entre tareas**: se actualiza un *improvement harness* persistente con los harnesses adoptados y las
  lecciones respaldadas por evidencia [README.md:31-33].
- Resultado reportado: un solo paso mejora GLM-5 y Gemini 3.5 Flash frente a sus harnesses base. Las ganancias
  llegan a +11.5 puntos en WorkBuddy-Bench, +4.5 en JobBench y +11.8 pp en la tasa de aprobación parcial de LAB
  [README.md:41-45]. El paper es arXiv 2610.14224 [README.md:7]; no se leyó, y las cifras por modelo están
  **POR VERIFICAR**.

## Los 8 componentes

| # | Componente | Archivo en el harness |
|---|---|---|
| c1 | System prompt | `systemprompt.md` |
| c2 | Política de contexto | No se puede inyectar: la decide el ejecutor [harness.yaml:18] |
| c3 | Memoria | `LongTermMEMORY.md`: hechos generales del dominio, nunca respuestas de una tarea |
| c4 | Guía de tools | `tool_descriptions/tool_guidance.md` |
| c5 | Subagentes | `sub_agents/<n>/AGENT.md` |
| c6 | Guardrails y skills | `guardrails.md` y `skills/<n>/SKILL.md` |
| c7 | Scripts | `scripts/<n>.py` |
| c8 | Plugins (middleware) | `plugin/<n>.ts` |

Fuentes: [core/prompts.py:422-431], [third_party/jb_runner/harness_baseline_oc/harness.yaml:5-29]. El README los
agrupa así: prompt, guardrails, memoria y skills construyen contexto; guía de tools y scripts definen la interfaz;
los subagentes delegan; los plugins son middleware [README.md:70-73].

- `harness.yaml` declara `name`, `components` (mapa de componente a ruta), `agent_config_values` (vacío a propósito,
  sin temperature ni steps) y `compose_order: [system_prompt, guardrails, long_term_memory, skills]`
  [harness.yaml:5-29].
- Lo compuesto se agrega a `AGENTS.md`, encima del prompt de serie [harness.yaml:20-21]. El baseline v0 tiene casi
  todos los componentes vacíos [systemprompt.md:1-4, guardrails.md:1].
- En Codex: `AGENTS.md`, `.agents/skills` (con `description:` obligatorio) y `.codex/hooks.json`, que usa el esquema
  de hooks de Claude Code (PreToolUse, PostToolUse, Stop, SubagentStart…) [core/prompts.py:473-480,
  substrate/codex.py:47-94].
- Tope de texto siempre activo: 24.000 caracteres en OpenCode y 8.000 en Codex. Codex además trunca `AGENTS.md` a
  32.768 bytes sin avisar [substrate/opencode.py:42-51, substrate/codex.py:41-45].
- Orden de preferencia al ubicar un cambio: skill, script, subagente, plugin o hook y, en último lugar, texto
  siempre activo [core/prompts.py:134-146].

## Propose–Probe–Compose

- **Presupuesto**: por tarea se hacen 4k ejecuciones (k con la base, 2k candidatos y k finales) y 3k sesiones de
  mejora (k INV, k DOM y k composiciones). Si no cuadra, salta un error [core/ledger.py:15-32,
  core/recursion.py:459].
- **Propose**: una sesión agéntica edita `context/harness/` en un espacio aislado [core/proposer.py:15,
  core/prompts.py:179-184].
  - **INV** cambia cómo trabaja el agente: procedimiento, uso de tools, scripts, subagentes, hooks y reglas cortas
    siempre activas [core/prompts.py:347-370].
  - **DOM** cambia lo que sabe un profesional: hechos y skills con disparador; tiene prohibido tocar procedimiento
    [core/prompts.py:372-407].
  - Prueba para separarlas: si deja de tener sentido al cambiar el tema, es DOM [core/prompts.py:523-525].
  - Quien propone copia componentes de la biblioteca, pero vuelve a verificar sus hechos, que trata como hipótesis
    [core/prompts.py:320-326].
- **Validación previa**: cada skill necesita un disparador, no se admiten llaves Jinja, todo script mencionado
  debe existir, hay tope de caracteres y se rechazan rutas fuera del harness [core/prompts.py:148-167,
  core/tree.py:86, core/tree.py:350]. Una propuesta inválida tiene un reintento con el error; si vuelve a fallar,
  se hereda el harness actual [core/recursion.py:187-262].
- **Probe**: cada candidato válido se ejecuta una vez; si la ejecución muere, se registra sin abortar
  [core/recursion.py:282-311].
- **Compose**: el agregador ve las ejecuciones base, los candidatos con su ejecución y sus entregables. Puede
  fusionar, adoptar uno o responder KEEP_BASE [core/recursion.py:415-437, core/prompts.py:932-937].

## Señales sin ground truth

- La señal son las diferencias entre réplicas: donde divergen, el harness deja la decisión al azar
  [core/prompts.py:592-595]. Prioridad: divergencia, fallo repetido, riesgo [core/prompts.py:863-866].
- Un fallo en 1 de k es ruido; que coincidan apoya, pero no es prueba independiente [core/prompts.py:913-921].
- Una edición cuya ejecución no entregó nada es INSEGURA [core/prompts.py:928-931].
- Ningún prompt menciona rúbrica, puntuación ni juez, y hay comprobaciones contra fugas del calificador
  [core/prompts.py:19-44, core/recursion.py:135, core/selection.py:330].
- **Selección ciega** entre los k finales (la base queda fuera, salvo como respaldo si el selector falla
  [core/selection.py:238-241]): salidas anonimizadas con un barajado con semilla y
  juzgadas solo por el artefacto. Criterios: entrega, conformidad, fidelidad a la fuente, consistencia, aptitud
  operativa y acabado [core/selection.py:71-121, core/prompts.py:1064-1091]. Con k=1 no hay selector
  [core/selection.py:360].
- El juez del benchmark solo mide la ejecución elegida, después de seleccionarla [core/judge.py:15].

## Parallel frente a sequential

- **Parallel** (anchura): 2k candidatos independientes y k composiciones; mide la diversidad con Jaccard
  [core/recursion.py:368-379, core/tree.py:408].
- **Sequential** (profundidad): k rondas que componen un checkpoint sobre el anterior con todo el historial. Puede
  recuperar una edición rechazada o volver a un checkpoint previo [core/recursion.py:477-575,
  core/prompts.py:992-998].
- "Parallel explora más ancho; sequential refina más hondo" [README.md:152].

## Biblioteca y reflector (recursión entre tareas)

- Hay una biblioteca por dominio: `INDEX.md` y, por tarea, el árbol completo del harness adoptado (nunca un
  resumen) más `EXPERIENCE.md` [core/library.py:15-24].
- `EXPERIENCE.md` guarda el porqué de la elección, el efecto de cada edición y la lección
  (cue/lesson/evidence y, opcional, confidence). Sin cue, lesson y evidence no se guarda
  [core/library.py:43-47, 120-150].
- Por defecto, cada corrida empieza con la biblioteca vacía; compartirla exige un tag explícito
  [core/library.py:23, 215-222]. Las bibliotecas se separan por benchmark, ejecutor, modo, presupuesto y seed
  [docs/EXPERIMENTS.md:16-19].
- El reflector lee las trayectorias, no el veredicto. Califica cada componente como helped, hurt, no observed
  effect o confounded, prefiriendo confounded ante la duda. Escribe como mucho una lección: si solo hay filas
  confounded, la lección es conjetura y se acota a lo que el registro muestra; sin un contraste concreto y
  reutilizable, NO_ENTRY [core/prompts.py:1116-1147].

## Salvaguardas de ejecución

- Cada ejecución copia el harness a un directorio temporal nuevo [substrate/opencode.py:196-198,
  substrate/codex.py:131].
- OpenCode niega todo permiso salvo el workspace; Codex usa un `CODEX_HOME` propio y `--ephemeral`. En ambos el
  entorno se limpia [substrate/opencode.py:280-286, substrate/codex.py:176-185].
- Codex se lanza con `--dangerously-bypass-approvals-and-sandbox` [substrate/codex.py:157-174].
- La evidencia se trata como dato, no como instrucción [core/prompts.py:56-63].

## Traducción a Claude Code (inferencia)

| Harness² | Claude Code |
|---|---|
| system prompt, guardrails y memoria compuestos en AGENTS.md | `CLAUDE.md` y `.claude/rules/` |
| `skills/<n>/SKILL.md` con disparador | skills con `description` que incluye frases de disparo |
| `sub_agents/<n>/AGENT.md` | `.claude/agents/<n>.md` |
| plugins (`tool.execute.after`) y `.codex/hooks.json` | hooks (PostToolUse, PreToolUse, Stop) |
| scripts | `scripts/` de la skill o comandos permitidos |

- Proponer INV y DOM con dos subagentes separados y componer con un tercero que no propuso.
- Correr la misma tarea k veces (por ejemplo, `claude -p` en worktrees) y tratar cada divergencia como lo que hay
  que fijar.
- Exigir que cada cambio a `CLAUDE.md` cite el momento de la transcripción que lo motivó, y aceptar "sin cambios"
  como resultado.
- Llevar un registro de lecciones `cue / lesson / evidence / confidence` que descarte las confundidas.
- Juzgar a ciegas: un revisor compara artefactos anonimizados contra la fuente, sin ver el proceso.
