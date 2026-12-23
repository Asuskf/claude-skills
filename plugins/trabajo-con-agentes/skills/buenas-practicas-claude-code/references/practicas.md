# Prácticas de Claude Code

Base: lectura completa de code.claude.com/docs/en a **v2.1.318** (2026-11-06). Salvo otra indicación, la fuente es
`https://code.claude.com/docs/en/<página>.md`; se nombra la página entre corchetes. El refinado automático agrega
cambios con `(fuente: URL, fecha)` y los registra en `REFINAMIENTOS.md`.

## 1. Criterio rector: guía vs garantía [best-practices]
- **Guía (Claude decide)**:
  - Prompt, `CLAUDE.md`, skills, output style.
  - Clasificador de auto mode.
  - `/goal`, `/code-review`.
  - Effort.
- **Garantía (el harness impone)**:
  - Hooks `command`/`http`/`mcp_tool` (con `onFailure: "block"` para fallar cerrados; no tiene efecto en `Stop`,
    `SubagentStop`, `TaskCompleted`, `TeammateIdle` ni en hooks `async` o `asyncRewake`). [hooks, 2026-12-22]
  - Reglas `deny`.
  - Sandbox en modo estricto.
  - Managed settings.
  - `--max-turns` y `--max-budget-usd` (con `-p`).
  - Tests y CI.
  - Protección de rama.
- Los hooks `prompt`/`agent` consultan a otro modelo, así que **no** son deterministas.
- Si una línea de CLAUDE.md se ignora pese a ponerle énfasis, pasarla a un hook. Si un hook solo expresa una
  preferencia, borrarlo. Mantener pocas garantías: con unas 40, la mayoría son preferencias.

## 2. Diagnóstico: los cuatro fallos [best-practices]
| Síntoma | Causa | Remedio |
|---|---|---|
| Construyó otra cosa, o redescubre lo mismo en cada sesión | le falta información que no está en el repo | §3 |
| Dijo "listo" y no lo estaba | no tenía con qué comprobar | §5 |
| Hizo algo prohibido o se saltó un paso obligatorio | era una regla sin excepción escrita como guía | §6 |
| Le costó demasiado (tiempo, tokens, prompts) | un default no encaja | §8 (mirar `/usage`) |

## 3. Decirle lo que no puede ver
- **Antes de escribir algo para Claude**, dos preguntas: ¿podría encontrarlo leyendo el código? ¿Iría a buscarlo? Si
  ambas son sí, no se escribe. [best-practices]
- **Prompt específico**: archivo + síntoma + qué significa "arreglado". Si hay dos enfoques válidos y uno importa,
  decir cuál.
  - Malo: "fix the login bug".
  - Bueno: "login fails after session timeout; look at token refresh in src/auth/, write a failing test that
    reproduces it, then fix it".
- **Entregar, no describir**: `@ruta`, una imagen pegada, `cat log | claude -p "..."`.
- **Alcance**: "be ambitious: empty/error states, ..." cuando se quiere la versión completa. Claude tiende al mínimo.
- **Profundidad**: el control es `/effort`, no "think step by step" ni "be thorough". `ultrathink` sirve para un solo
  turno. [model-config]
- **Si no está claro qué se quiere**: "Interview me until you could write the spec, then write it to SPEC.md". Luego
  se construye en una **sesión nueva** a partir de la spec.
- **Herramientas externas**: si tienen CLI (`gh`), basta con que esté instalada (y `--help` si Claude no la
  conoce). Si no la tienen, MCP (`claude mcp add --transport http <n> <url>`). Desactivar en `/mcp` los servidores
  que no se usan. Para lenguajes tipados, un plugin de code intelligence (LSP). [mcp, plugins/code-intelligence]

## 4. Contexto persistente [memory, features-overview, skills]
- **CLAUDE.md**:
  - Menos de 200 líneas.
  - Contenido: comandos exactos (test, typecheck, lint, cómo correr un solo test), el código que engaña, las
    decisiones que no están en el repo y lo que hubo que corregir dos veces.
  - Nada de arquitectura ni de estructura de archivos.
  - `/init` lo genera y luego se recorta. `/doctor` sugiere recortes, `/doctor prompt-audit` encuentra instrucciones
    obsoletas o contradictorias, `/context all` verifica qué se cargó.
  - Lo personal va en `CLAUDE.local.md` (en `.gitignore`).
  - Una sección "Compact Instructions" decide qué sobrevive a la compactación.
  - Es aditivo: carga desde el directorio de trabajo hacia arriba, y los subdirectorios cuando Claude entra en ellos.
    Claude puede leer `AGENTS.md`.
- **`.claude/rules/*.md`** con `paths:` (globs): solo carga cuando Claude toca archivos que coinciden. Sirve para
  guías por directorio o lenguaje.
- **Skills** (`.claude/skills/<n>/SKILL.md`):
  - Para procedimientos y referencias de uso ocasional. Solo la `description` está siempre en contexto.
  - **`description`**: el caso de uso principal va primero. `description` + `when_to_use` se truncan a 1.536
    caracteres. Si es vaga, Claude no la dispara.
  - Campos útiles: `disable-model-invocation: true` (efectos secundarios: solo `/nombre`), `user-invocable: false`
    (conocimiento de fondo), `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork` + `agent`
    (aislar), `paths`, `hooks`, `arguments` / `argument-hint`, `shell: powershell`.
  - `` !`cmd` `` inyecta la salida de un comando. `@ruta` importa un archivo.
  - Lo importante arriba en SKILL.md. Las referencias largas, en archivos aparte.
  - Medir con `claude plugin eval` (baseline sin la skill, delta) y `/skill-doctor` (costo y uso).
    [plugin-evals, whats-new w36/w37]
  - Después de editar `.claude/` (agentes, skills, comandos, hooks), abrir `/status`: lista los archivos de agente,
    skill, comando u output style rotos, los permisos ignorados y los matchers de hook que nunca coinciden.
    (fuente: https://code.claude.com/docs/en/changelog.md v2.1.327, 2026-11-20)
  - Un frontmatter de más de 64 KB hace que la skill, el comando o el agente de un proyecto o plugin no cargue
    (`/status` nombra el archivo). En Desktop, cloud y Remote Control, `background: false` evita que la skill corra
    en segundo plano. (fuente: changelog v2.1.337 y v2.1.340, 2026-12-12)
- **Output style**: define cómo responde Claude (rol, tono, longitud). Solo uno activo. [output-styles]
- **Auto memory**: `MEMORY.md`, del que se cargan las primeras 200 líneas o 25 KB. [memory]
- **Cuándo agregar cada cosa** [features-overview]:
  - Error repetido dos veces → CLAUDE.md.
  - Mismo formato pedido una y otra vez → output style.
  - Mismo prompt para arrancar una tarea → skill invocable.
  - Playbook pegado por tercera vez → skill.
  - Datos que se copian de otro sistema → MCP.
  - Búsquedas de símbolos → LSP.
  - Salida ruidosa → subagente.
  - "Siempre, sin pedirlo" → hook.
  - Otro repo necesita lo mismo → plugin.
- **Precedencia cuando hay varios niveles**:
  - Skills: managed > user > project.
  - Subagentes: managed > flag CLI > project > user > plugin.
  - MCP: local > project > user.
  - Hooks: se suman.
- `MEMORY.md` ya no se trata como instrucción estricta: las reglas que deben cumplirse van en `CLAUDE.md`. Con
  `CLAUDE_CONFIG_DIR`, `~/.claude/CLAUDE.md` deja de cargarse: importarlo con `@~/.claude/CLAUDE.md`. En skills, `$N`
  es un solo dígito (`$ARGUMENTS[10]` para los siguientes) y `$1` pegado a una o dos mayúsculas (`ID$1`) queda
  literal: usar `$ARGUMENTS[1]`. En `-p`, con argumentos por pipe de más de una palabra, las líneas `!` no se
  ejecutan al cargar: quedan para que Claude las corra. Las skills de
  servidores MCP pasan a GA. (fuente: https://code.claude.com/docs/en/changelog.md, v2.1.347–2.1.353, 2026-12-19)

## 5. Darle una comprobación [best-practices, goal, hooks, code-review-local]
- **Qué sirve como comprobación**: cualquier cosa que diga pasa o falla y que Claude pueda leer. Un test, el código
  de salida de un build, un linter, un diff contra un fixture, una captura de navegador contra el mockup. El comando
  que la corre es la línea más valiosa de CLAUDE.md.
- **Niveles, de menos a más estricto**:
  1. En el prompt: "run X and keep going until it passes".
  2. `/goal <condición verificable>`: un modelo aparte la evalúa en cada turno. Esencial en corridas largas.
  3. Hook `Stop`: el comando sale con código 2 (stderr vuelve a Claude). Ejemplo:
     `"Stop":[{"hooks":[{"type":"command","command":"pnpm tsc --noEmit 1>&2 || exit 2"}]}]`. Puede bloquear como
     máximo 8 veces seguidas (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`).
  4. Revisor ajeno: `/code-review [low..max]`, un subagente nuevo sobre el diff. También `/ultrareview` y
     `/security-review`. Desde v2.1.328, `/code-review` reporta solo bugs y violaciones de CLAUDE.md (sin target revisa
     toda la rama contra la rama por defecto, v2.1.329); las limpiezas de reuso y simplificación van con `/simplify`.
     (fuente: https://code.claude.com/docs/en/changelog.md, 2026-11-20)
     Las reglas de revisión del equipo van en `REVIEW.md`, no en el prompt: `/code-review` local sigue el de la raíz en
     la rama por defecto (v2.1.333) y los de las carpetas por encima de cada cambio (v2.1.334). (fuente: changelog
     v2.1.333–v2.1.334, 2026-12-02)
- **Medir el revisor**: `/eval-builder` corre `/code-review` sobre PRs viejos con bugs conocidos y mide recall (bugs
  encontrados) y ruido (comentarios en PRs sanos). Usarlo antes de cambiar `REVIEW.md` o tras un bug que se coló:
  al menos 20 PRs con bug y otros tantos sanos, correrlo dos veces para ver la varianza, con versión, modelo y set
  fijos. El set queda en `.claude/code-review/eval/` y se puede commitear; `/eval-builder classifier <nombre>`
  prueba clasificadores de Approvals. Beta; requiere v2.1.346+, suscripción (sin `ANTHROPIC_API_KEY`), telemetría y
  clone completo, y consume uso; modelo de sesión distinto de Opus 5, Git Bash en Windows nativo, no en
  organizaciones con HIPAA. (fuente:
  https://code.claude.com/docs/en/eval-builder.md, 2026-12-12)
- **Evidencia**: pedir siempre el comando ejecutado y su salida, o la captura. `/verify` construye y ejecuta la app.
- **Revisión contra la spec**: "use a subagent to review the diff against SPEC.md ... report gaps that affect
  correctness and **skip style**". Sin el "skip style", el revisor sobre-señala.
- `/code-review` sin objetivo, en una pila de Graphite o git-town, revisa solo la rama actual (`--stack` para toda la
  pila); en Opus 5.5/Fable bajo max oculta nits y bugs previos (`--include-nits`, `--include-pre-existing`). El
  producto Code Review (no el comando) ya no busca errores que detecta el compilador. (fuente:
  https://code.claude.com/docs/en/changelog.md, v2.1.347–2.1.353, 2026-12-19)
- Antes de cambiar la arquitectura de un agente, un eval pequeño (~10 casos) corriendo cada tarea más de una vez: hay
  fallos que salen en una de dos corridas. Un revisor nuevo entra en modo sombra (solo comenta) hasta igualar al
  equipo. (fuente: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop,
  https://claude.com/resources/articles/the-path-to-an-ai-native-sdlc-where-and-how-to-start, 2026-12-19)

## 6. Imponer lo que no admite excepción [best-practices, permissions, hooks-guide, sandboxing]
- **Hooks**:
  - `PostToolUse` con matcher `Edit|Write` para formatear.
  - `PreToolUse` que sale con 2 para bloquear rutas.
  - `SessionStart` para inyectar contexto (también tras compactar).
  - Claude puede escribir el hook ("write a hook that blocks edits to migrations/"). Revisarlo con `/hooks`.
  - `PreSkillShellCommand` puede rechazar los `` !`cmd` `` de una skill o comando al cargarse. (fuente: changelog
    v2.1.332, 2026-12-02)
  - Un hook que devuelve "allow" no salta un `deny` ni un `ask`. Si el hook falla o vence, por defecto deja pasar:
    usar `onFailure: "block"`. `ConfigChange` puede rechazar que se aflojen los settings en plena sesión y
    `allowManagedHooksOnly` deja correr solo los gestionados. (fuente:
    https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents, 2026-12-02)
  - En auto mode, una aprobación que da el hook de una skill, comando o agente no cuenta; los de settings y plugins sí (v2.1.345), y las ediciones a
    scripts de hooks `PreToolUse` y `PermissionRequest` pasan por el clasificador (v2.1.346). Con el sandbox activo y
    detrás de un proxy corporativo, un hook HTTP necesita su host en `sandbox.network.allowedDomains` (v2.1.339); esa entrada también deja que
    cualquier comando aislado envíe datos a ese host: host exacto, sin comodines. (fuente: changelog v2.1.339–v2.1.346, 2026-12-12)
- **Permisos** en `settings.json`:
  `{"permissions":{"allow":["Bash(pnpm tsc --noEmit)"],"ask":["Bash(git push *)"],"deny":["Read(./.env)","Read(./secrets/**)"]}}`.
  - `deny` aplica en **todos** los modos, incluido bypass.
  - Orden de evaluación: hooks `PreToolUse` → deny → ask → allow → modo o clasificador.
  - Un `ask` de `git push` no frena la vigilancia de `/ship` (ver §9).
  - Evitar `allow` tan amplios que ejecuten código arbitrario (`Bash(python:*)`): no saltan un `deny`, pero el código
    que corre hace lo que los `deny` de `Read` y `WebFetch` no ven (ver Límites de las reglas). Los subagentes heredan
    reglas y modo de la sesión padre. (fuente: post enterprise-guide-to-securing-coding-agents,
    2026-12-02)
  - Agregar reglas con `/permissions`: rechaza las que se ignorarían al próximo arranque y dice por qué. (fuente:
    changelog v2.1.332, 2026-12-02)
- **Límites de las reglas**:
  - `Read(./.env)` atrapa `cat .env`, pero no un script que abra el archivo.
  - Un deny de `WebFetch(domain:)` no frena `curl` sin sandbox; con el sandbox activo, sí se aplica a los comandos
    aislados (no a los excluidos, a los reintentos fuera del sandbox, a los tecleados tras `!` ni cuando el sandbox no
    arranca). Un `allow` de `WebFetch(domain:)` también abre ese host a los comandos aislados. (fuente: https://code.claude.com/docs/en/sandbox-reference.md, 2026-12-12)
  - En el panel de chat de VS Code, Claude puede leer el terminal integrado (comandos y salida) y la lista de pestañas
    (rutas). Los hooks de `Read` y el sandbox no filtran el texto del terminal; un `deny` de `Read` solo hace que
    pregunte en Auto, Plan o Bypass. Para cerrarlo: `deny` (o `ask`) sobre
    `mcp__claude-vscode__getTerminalCommands` y `mcp__claude-vscode__getOpenEditors`, y apagar Attach Selection y
    Attach Open File, que llegan por otra vía. (fuente: https://code.claude.com/docs/en/vs-code-guide.md, 2026-12-12)
  - Para seguridad, usar **reglas y sandbox** juntos.
- **Sandbox** (`/sandbox`):
  - Aísla la red y el sistema de archivos de Bash a nivel de sistema operativo (macOS, Linux, WSL2).
  - Aísla Bash, PowerShell y Monitor, pero la doc aclara que no es una frontera de seguridad: para acotar a Claude
    Code en sí, usar un contenedor o una VM. (fuente: https://code.claude.com/docs/en/sandboxing.md, 2026-12-12)
  - Modo estricto: pestaña Overrides o `sandbox.allowUnsandboxedCommands: false` (no cubre `excludedCommands` ni los comandos tecleados tras `!`). Va con
    `sandbox.enabled` y `sandbox.failIfUnavailable: true`: sin él, si faltan dependencias (`bubblewrap`, `socat` en
    Linux/WSL2) o el sandbox falla a mitad de sesión, Bash sigue sin aislar. En Windows nativo no hay sandbox (con las
    dos claves Claude Code no arranca): usar WSL2. (fuente: https://code.claude.com/docs/en/sandboxing.md,
    https://code.claude.com/docs/en/sandbox-troubleshooting.md, https://code.claude.com/docs/en/sandbox-admin-config.md, 2026-12-12)
  - Red: `sandbox.network.strictAllowlist: true` rechaza los hosts fuera de la lista sin preguntar.
    (fuente: https://code.claude.com/docs/en/sandbox-setup.md, 2026-12-12)
  - Desde v2.1.341 el sandbox oculta a los comandos aislados los logins de SSH, nube, Okta, Vault, Terraform, GnuPG y
    el token de Claude Code. No aplica en algunas sesiones de Claude Desktop, con
    `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` en Linux/WSL2 ni a rutas con escritura (`allowWrite`, `--add-dir`). Siguen legibles las
    credenciales de npm, GitHub CLI, Git por HTTPS, Docker y Kubernetes, las variables de entorno, el Keychain y
    `~/.claude.json`; y la herramienta Read las lee si ninguna regla `deny` de `Read` lo impide. Denegar archivos y variables en `sandbox.credentials` (`files`
    y `envVars` con `mode: "deny"`) y sumar un `deny` de `Read`. Para limitar
    lecturas fuera del proyecto, `permissions.blockReadsOutsideWorkingDirectories: true`. (fuente:
    https://code.claude.com/docs/en/sandbox-reference.md, changelog v2.1.341, 2026-12-12)
  - Desde v2.1.345 auto mode revisa los comandos aislados: `sandbox.autoAllowBashIfSandboxed` ya no los aprueba
    solo. Desde v2.1.346, en Linux usa el `bwrap` y `socat` del sistema (otras rutas solo con
    `sandbox.bwrapPath`/`socatPath` gestionados), y en macOS y Linux deja Claude Code de solo lectura (el `npm ci`
    que lo reinstala, correrlo uno mismo fuera de Claude Code, no excluirlo). (fuente: changelog v2.1.345–v2.1.346, 2026-12-12)
  - Probarlo en modo manual: `touch ~/sandbox-probe` y `curl --noproxy '*' https://example.com` tienen que fallar;
    si Claude pide repetirlos sin sandbox, responder que no.
    (fuente: https://code.claude.com/docs/en/sandbox-setup.md, 2026-12-12)
  - `bypassPermissions` y `--dangerously-skip-permissions` solo dentro de un contenedor, VM o `srt`, nunca como root.
    [sandbox-environments]
- **Dónde vive cada regla**:
  - `~/.claude/settings.json` y `.claude/settings.local.json`: solo para el usuario.
  - `.claude/settings.json`: equipo, va en git. Su `deny` aplica de inmediato; su `allow` y sus hooks esperan al
    diálogo de confianza.
  - Managed settings: para la organización, no se pueden sobrescribir. Por defecto solo aplica la fuente de mayor
    rango y las demás se ignoran sin aviso: entregarlos por una sola vía o usar `managedSourcesBehavior: "merge"`, y
    confirmar con `/status`. En Windows, una política `HKLM` prevalece sobre `managed-settings.json` y un valor roto
    puede impedir el arranque: revisarlos antes de actualizar (v2.1.331). (fuente: post
    enterprise-guide-to-securing-coding-agents y changelog v2.1.331, 2026-12-02)
  - Un valor inválido en `sandbox` gestionado ya no se ignora (cambio que rompe desde v2.1.283, documentado en
    v2.1.345): puede restringir comandos o impedir el arranque; `claude doctor` lista la mayoría. Claves gestionadas
    nuevas: `sandbox.allowManagedExcludedCommandsOnly` y `permissions.webFetchAllowRulesSkipAsk` (afloja: salta el
    `ask` para los sitios con `allow`). Política
    de ejemplo y verificación con `/status` ("Setting sources") en `sandbox-admin-config`. (fuente: changelog v2.1.345, 2026-12-12)
- `permissions.denyInsteadOfPrompting`: si una llamada iba a quedar esperando un prompt de permiso, se deniega y el
  turno sigue. Sirve en terminal, subagentes y teammates para corridas sin supervisión. (fuente:
  https://code.claude.com/docs/en/changelog.md v2.1.319, 2026-11-06)
- **Dependencias**: servidores MCP, plugins, skills (también las que publica un servidor MCP, beta, v2.1.332),
  subagentes y el CLAUDE.md de un repo entran al contexto al cargar. Revisarlos como un paquete, fijar versiones y
  usar allowlist de marketplace. (fuente: post enterprise-guide-to-securing-coding-agents, changelog v2.1.332,
  2026-12-02)
- **Claude Approvals** (check de PR en GitHub según `.claude/approvals.yml`; beta, Team/Enterprise; no con ZDR,
  HIPAA ni CMEK). `/claude-approvals` redacta la política. No reemplaza a CI: CI sigue como su propio check requerido.
  [approvals, approvals-setup, approvals-policy, approvals-github-rules, approvals-classifiers; 2026-12-02]
  - Es **garantía** solo si el check es requerido en GitHub, con origen fijado a la app de Claude (nunca "any
    source"), y la política está en `enforce`. En `observe` u opcional solo informa. Sin `mode`, el default es
    `enforce`.
  - Activar: política en su propio PR con `mode: observe` → cuando el check coincide con los revisores, quitar
    `observe` → `@claude approvals rerun` en los PRs abiertos → exigir el check → probar con un PR que toque `.claude/`.
  - Regla base: `paths: ["**"]`, `nested: inherit`, `claude: comments`,
    `seats: [{count: 1, from: [humans, "!pr/authors"]}]`, `advisory: [claude/code_review]` (sin él se apagan las
    Code Reviews automáticas), sin `if` ni `override`; excluir machine users con `"!login"`. Para rutas críticas, copiarla, acotar `paths` y subir `count`.
  - Dejan mergear sin humano: `seats: 0` o `1` (lo llena el autor), `from` con `bots`/`everyone`, machine users,
    `reuse`, archivos sin regla (check neutral = aprobado), clasificadores en `if`, push directo a la rama por defecto.
  - Los clasificadores son **guía** (los influye el texto del PR): entran en `advisory`, el veredicto estricto va en
    la regla y se relaja solo en un `override`; nunca darles `labels` que habiliten merge o deploy.
  - Protegidos de fábrica son pocos: escribir reglas para `.github/`, `CLAUDE.md`, `AGENTS.md`, `.mcp.json` y el resto
    de `.claude/`. En la branch rule, máximo 1 aprobación, con "dismiss stale approvals".
  - Apagar en orden: dismiss stale → quitar el check requerido → apagar Approvals → descartar las aprobaciones de
    Claude. Nunca desinstalar la GitHub App primero.
- **Cambios de v2.1.347–2.1.353** (fuente: https://code.claude.com/docs/en/changelog.md, 2026-12-19):
  - `Bash(rm *)` / `Bash(sed *)` ya no cubren el comando cuando lo ejecuta `xargs`: ahora pide permiso, o se rechaza en `claude -p` (v2.1.347).
  - Deny/ask sobre un parámetro de MCP: `mcp__github__create_pull_request(repo:acme*)` (v2.1.352).
  - Auto mode le muestra a Claude `permissions.deny`, `autoMode.soft_deny` y `autoMode.hard_deny` (v2.1.353).
  - `disableAllHooks` y `disableSkillShellExecution` en user settings ganan sobre `.claude/settings.json` del repo, pero no sobre `settings.local.json` (v2.1.353).
  - Hook `mcp_tool` con la conexión perdida: desde v2.1.354 reintenta (puede correr dos veces) y ya no bloquea por
    defecto. Para que falle cerrado, `"onFailure": "block"`. (fuente: changelog, 2026-12-22)
  - Sandbox: un dominio no permitido falla al instante (`Ctrl+X O` / `Ctrl+X Y` para permitirlo, v2.1.349); clave nueva
    `sandbox.network.allowLocalPorts` en macOS (v2.1.352).
- **Sesiones por SSH desde Desktop**: settings, hooks y scripts de `~/.claude` no viajan al remoto; las garantías
  (hooks gestionados, `allowManagedHooksOnly`) se definen en managed settings de la máquina remota; si no tenía, usar `parentSettingsBehavior: "merge"` o
  los límites de Desktop dejan de aplicarse. En remoto Windows
  corre sin sandbox, y `sshHostAllowlist` no limita un `ssh` lanzado desde Bash. Los hooks no son a prueba de
  manipulación: para un límite real, cuentas y permisos del sistema. Los argumentos y variables `MCP_` de
  `claude_desktop_config.json` viajan sin redactar. (fuente: https://code.claude.com/docs/en/desktop-ssh-admin.md,
  https://code.claude.com/docs/en/desktop-ssh.md, 2026-12-19)
- **Credenciales fuera del agente (self-hosted agent proxy, beta, requiere Claude Tag)**: un proxy en tu red inyecta la
  credencial por host y la sesión no la recibe (sí la lee si el servicio la repite en su respuesta). Referencias
  `secret:<id>` con `allowed_hosts` mínimos; request hooks escritos para fallar cerrados (exit 2 bloquea, pero exit 0
  deja pasar aunque un subproceso muriera); egress del runner solo hacia el proxy; y
  `SELF_HOSTED_AGENT_PROXY_REDACT_HEADERS` / `..._REDACT_QUERY_KEYS` (best effort), porque por defecto query string y
  headers se envían a Anthropic; ZDR, BAA y CMEK no lo cubren. (fuente:
  https://code.claude.com/docs/en/self-hosted-agent-proxy.md, https://code.claude.com/docs/en/self-hosted-agent-proxy-hooks.md,
  https://code.claude.com/docs/en/self-hosted-agent-proxy-credentials.md,
  https://code.claude.com/docs/en/self-hosted-agent-proxy-data.md, 2026-12-19)

## 7. Conducir la sesión [best-practices, checkpointing, interactive-mode, sessions]
- **Mirar el primer minuto**:
  - `Esc` en cuanto se desvía; escribir y pulsar Enter deja un mensaje en cola que Claude lee en el mismo turno.
  - Tras **dos correcciones fallidas**, `/clear` y un prompt mejor que incorpore lo aprendido.
- **Rewind**: `/rewind` o `Esc Esc` restaura código, conversación o ambos, y puede resumir desde un punto. Los
  checkpoints **no** cubren cambios hechos por Bash ni por subagentes: complementan git, no lo sustituyen.
- **Otros controles**:
  - `/btw`: pregunta lateral que no queda en el historial.
  - `/rename x` y luego `claude --resume x`; `claude --continue`.
  - `/branch` o `--fork-session` para bifurcar.
  - `/diff` para revisar antes del commit.
- **Plan mode** (`Shift+Tab`, `/plan`): explora y propone sin editar. `Ctrl+G` edita el plan. Aprobar el plan y
  ejecutar en auto o accept edits. Desde v2.1.345 Claude propone plan solo cuando el enfoque no está claro: para
  forzarlo, `/plan`. (fuente: changelog v2.1.345 y https://code.claude.com/docs/en/vs-code-guide.md, 2026-12-12)
- **Compartir una sesión** (cloud o Remote Control): quien tiene el link ve prompts, archivos leídos, salidas de
  comandos y credenciales que hayan aparecido; en Remote Control, también páginas abiertas con Claude in Chrome.
  Releerla con las tool calls expandidas antes de compartir. El link sobrevive a archivar la sesión: se corta
  volviendo a **Private**. En Pro/Max/Ultra, activar **Require repository access**. (fuente:
  https://code.claude.com/docs/en/share-sessions.md, 2026-12-02)

## 8. Defaults y economía [best-practices, model-config, costs, permission-modes, sub-agents]
- **Defaults actuales**:
  - Auto mode en las sesiones interactivas (v2.1.283+); `claude -p`, el Agent SDK y HIPAA arrancan en manual.
    (fuente: post enterprise-guide-to-securing-coding-agents, 2026-12-02)
  - Opus 5.6 con effort medium (v2.1.354; en Enterprise sigue Opus 5.5 y en Foundry es Sonnet 5.6). Opus 5.6 exige
    retención de datos, salvo que Anthropic confirme que la organización es elegible para ZDR. Para seguir en 5.5,
    `ANTHROPIC_DEFAULT_OPUS_MODEL`. (fuentes: https://code.claude.com/docs/en/model-config.md ·
    https://code.claude.com/docs/en/zero-data-retention.md, 2026-12-22)
  - Ventana de 1M, pero la compactación automática salta cerca de 400K en la mayoría de los modelos de 1M, también
    en `-p` y el SDK (en despliegue). Se cambia en `/autocompact` o en Auto-compact window de `/config`. (fuente:
    changelog v2.1.334, 2026-12-02)
  - Subagentes en segundo plano y fork mode activo.
- **Effort**:
  - high/xhigh: bugs en código ajeno, tests intermitentes, cambios de esquema.
  - low: iterar rápido.
  - max: solo para problemas difíciles sin supervisión (en tareas comunes sobre-piensa).
  - En la organización, `lockedEffortLevel` (managed) fija el effort. (fuente: changelog v2.1.340, 2026-12-12)
- **Modelo**:
  - Sonnet en tareas rutinarias.
  - Haiku en subagentes simples (`model: haiku`).
  - Fable 5.2 con `/model fable`.
- **Auto mode**:
  - Bloquea `curl|bash`, deploys y migraciones a producción, force push sobre trabajo ajeno, envío de datos sensibles
    afuera y acciones inducidas por contenido leído.
  - Se pausa tras 3 bloqueos seguidos o 20 en total.
  - Revisa más comandos Bash y PowerShell (v2.1.336) y, cuando su chequeo de seguridad no puede correr,
    pregunta en más casos en vez de rechazar (v2.1.339).
    (fuente: changelog v2.1.336 y v2.1.339, 2026-12-12)
  - Se ajusta con `autoMode.environment`/`allow`/`soft_deny`, **siempre con `"$defaults"`** y solo en
    `~/.claude/settings.json` (el clasificador ignora la configuración de proyecto). `/auto-mode-setup` redacta el
    environment.
  - Un "don't push until I've reviewed" dicho en el chat cuenta como señal, pero puede perderse al compactar. Lo que
    importa va en `deny`.
  - No elimina el riesgo: exigir aprobación humana para lo irreversible (migraciones en producción, IAM, rotación de
    credenciales, infraestructura). (fuente: post enterprise-guide-to-securing-coding-agents, 2026-12-02)
- **Accept edits** pregunta antes de cada `mv` (v2.1.340): en headless, segundo plano y tareas programadas hace
  falta una regla `allow` (acotada a rutas, p. ej. `Bash(mv ./build/*)`) si el lote mueve archivos. Con sandbox, esa regla también
  aprueba el reintento de `mv` fuera de él: en lotes sin supervisión, `sandbox.allowUnsandboxedCommands: false`. (fuente: changelog v2.1.340, 2026-12-12)
- **Modo manual con muchos prompts**: `/fewer-permission-prompts` crea un allowlist de solo lectura.
- **Costo**:
  - `/usage` desglosa por skill, subagente, plugin y MCP.
  - `/clear` entre tareas sin relación (`/clear nombre` guarda la sesión).
  - `/compact <foco>`.
  - Vigilar `/loop`, `/goal` y los subagentes, que consumen aunque el usuario no escriba.
  - Caché: unos 60 minutos con suscripción, 5 con API key o proveedores cloud; los subagentes usan 5.
  - Agentes de PR (Approvals, PR Steward, Code Review gestionado): `observe` también se factura;
    `claude/code_review` en un `if` cobra un Code Review por push (si solo informa, va en `advisory`); PR Steward no
    tiene límite propio. Fijar spend limit mensual en Usage y tope por repo; el tope puede superarse antes de
    cortar. Apagar los usage credits no detiene los cargos: hay que apagar los agentes (Approvals → PR Steward →
    Code Review). (fuente: approvals-setup, pr-steward-setup, claude-ship; 2026-12-02)
- **Subagentes**:
  - Sirven para paralelismo, para sacar ruido de la conversación, como revisor independiente o para tener menos
    herramientas.
  - **No** dan una respuesta más inteligente, cuestan tokens y a veces tiempo.
  - Revisor de solo lectura: `.claude/agents/reviewer.md` con `tools: Read, Grep, Glob`.
  - Frontmatter útil: `tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `skills` (precarga), `memory`,
    `isolation: worktree`, `effort`, `omitClaudeMd`, `initialPrompt`.
- Subagentes simultáneos: el tope por defecto sube de 20 a 64 (32 con ≤4 GB; `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`).
  En la pestaña Claude de Claude Desktop con proveedores de terceros, auto-compact baja a 500K en Sonnet 5.5 y
  Haiku 5.5. `ANTHROPIC_DEFAULT_OPUS_MODEL` /
  `ANTHROPIC_DEFAULT_SONNET_MODEL` fijan versión en un gateway. (fuente: https://code.claude.com/docs/en/changelog.md,
  v2.1.349–2.1.352, 2026-12-19)
- Un subagente se justifica por contexto fresco o paralelismo; si no, se pliega al bucle principal (procedimientos a
  skills, datos vivos a tools; los permisos por usuario se resuelven en las tools, no con otro agente). Con cada
  modelo nuevo, volver a probar el effort: un modelo nuevo en medium puede igualar al anterior en high con menos
  tokens. (fuente: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop,
  https://claude.com/resources/articles/how-teams-evaluate-new-models, 2026-12-19)

## 9. Autonomía sin supervisión [best-practices, headless, scheduled-tasks, routines, agents, worktrees]
- **Cinco preguntas antes de soltarlo**:
  1. ¿Qué es "hecho"? `/goal`, SPEC o un test rojo.
  2. ¿Cómo se comprueba? Suite, hook `Stop` o revisor.
  3. ¿Qué puede tocar? Permisos, `dontAsk`, sandbox, worktree, una sola rama.
  4. ¿Qué lo detiene? `--max-turns`, `--max-budget-usd`, spend limit.
  5. ¿Adónde va el resultado y quién lo firma? PR o resumen, y un humano aprueba.
- **Script**: `claude --bare -p "... Reply OK or FAIL." --allowedTools "Read,Edit,Bash(git add *)" --permission-mode dontAsk --max-turns 20`.
  - `--bare` ignora hooks, skills, plugins, MCP y CLAUDE.md, y se autentica con API key. No sirve si la corrida
    necesita hooks.
  - Formatos: `--output-format json`, o `stream-json` con `--verbose`; `--json-schema` para salida validable.
  - Probar con 3 casos antes de lanzar el lote.
  - `--allowedTools` y `--tools` llevan la lista en un solo valor (`"Read,Edit,Write"`); algunas listas repartidas en
    varios valores detienen el lanzamiento (v2.1.333).
  - Preinstalar los plugins antes de un lote `-p`/SDK: los que se descargan en el primer arranque headless pueden no
    cargar hasta el siguiente arranque o recarga del SDK (v2.1.335). (fuente: changelog v2.1.333–v2.1.335,
    2026-12-02)
  - En CI, revisar el código de salida: desde v2.1.319, `claude -p` en auto mode sale con 1 (antes salía con 0) si se
    rechazaron acciones por no haber chequeo de seguridad disponible. Detrás de un LLM gateway, o con telemetría o
    feature flags apagados, auto mode pregunta o deniega lo que el servidor no puede revisar
    (`CLAUDE_CODE_AUTO_MODE_SERVER`). (fuente: changelog v2.1.319, 2026-11-06)
    `CLAUDE_CODE_DISABLE_UNCHECKED_ACTIONS_ERROR=1` quita ese código de salida: no usarlo en CI, porque esconde acciones
    que nadie revisó (v2.1.337). Aparte, desde v2.1.346 con salida de texto o JSON sale con 1 si falla el prompt de
    una skill o comando (p. ej. un `` !`cmd` ``). `claude -p` se detiene antes de seguir la sesión de otra cuenta o API key
    (en despliegue); preferir `--allow-account-switch` por ejecución: `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG=1` también
    apaga el aviso interactivo (v2.1.341). (fuente: changelog v2.1.337–v2.1.346, 2026-12-12)
- **Disparadores**:
  - `/loop 15m <prompt>`: dentro de la sesión. No dejarlo corriendo en una conversación larga. Desde v2.1.319 el
    `/loop` autorregulado termina cuando un turno acaba sin reprogramarse (antes dejaba una alarma de respaldo;
    `CLAUDE_CODE_LOOP_KEEPALIVE=1` vuelve al comportamiento anterior). En sesiones cloud el timer muere con el
    contenedor. (fuente: changelog v2.1.319, 2026-11-06)
  - `/schedule`: tareas programadas en la nube ("cloud scheduled task"; antes "routine", `/routines` sigue
    funcionando, v2.1.332), con disparadores de GitHub o de API; requiere login de claude.ai. Proteger `main` con una
    branch rule y vigilar las primeras corridas.
  - Tareas programadas de Desktop.
  - Remote Control: desde v2.1.339 pregunta antes de activarse. `disableRemoteControl: true` lo mantiene apagado;
    quitarlo solo si se quiere recuperar. Un admin puede forzarlo encendido, sin pregunta, con
    `remoteControlAtStartup` gestionado. (fuente: changelog v2.1.339, 2026-12-12)
  - Channels: eventos empujados a la sesión.
- **Paralelismo**:
  - Worktrees (`claude -w nombre`, `.worktreeinclude` solo para archivos pequeños).
  - Agent view (`claude agents`, `claude --bg`).
  - Dynamic workflows: para más de un puñado de agentes o hallazgos cruzados.
  - Agent teams: experimental.
  - `/batch`: divide en 5 a 30 unidades, cada una con su worktree y su PR.
  - Cross-session messaging.
  - Una segunda sesión es el revisor independiente más barato.
- **Claude Tag** (Slack, Team/Enterprise; sin ZDR, CMEK ni HIPAA): por defecto cualquiera del workspace lo etiqueta y
  se une a hilos sin mención. Limitarlo a quien corresponda y activar "Only when @-mentioned". Arranca sin acceso
  propio a sistemas externos: dar conectores por canal; la primera credencial que se guarda para un servicio vale en
  todo Slack, y por defecto busca en canales públicos donde no está (un Owner puede limitarlo). Workload Authorization Grant (beta, en Claude Tag) da a cada
  agente una credencial propia, corta y revocable. (fuente:
  https://claude.com/resources/articles/claude-tag-generally-available-in-slack y
  https://claude.com/resources/articles/workload-authorization-grant, 2026-12-12)
- **CI**: GitHub Actions (`/install-github-app`, `@claude`) o GitLab, con OIDC, permisos mínimos y `--max-turns`.
  Code Review gestionado con `REVIEW.md`. [github-actions, code-review]
- **PRs en GitHub** [ship-command, ship-command-troubleshooting, pr-steward*, claude-ship; 2026-12-02]:
  - `/ship` (cambio terminado: commit, push, PR, `/code-review` y vigila el PR hasta 7 días) y `/steward` (PR propio
    ya abierto, sin revisión) corren como tú, con tus credenciales de `gh` y `git`. Están hechos para no mergear,
    pero es **guía, no garantía**: Claude Code bloquea merge, approve, auto-merge y force-push solo mientras Claude
    actúa sin un mensaje tuyo; si le escribes mientras está inactivo, esos límites se apagan y en auto mode puede
    mergear. La garantía es la branch rule. Requieren v2.1.330+, `gh` 2.63+, git 2.38+; sin
    vigilancia en Windows nativo, `bypassPermissions`, sesiones en segundo plano ni Remote Control.
  - Antes de `/ship`: `git status` y apartar lo que no va (`git stash push -u -- <archivo>`), porque puede commitear
    todo, archivos nuevos incluidos. Solo detecta secretos por nombre y un `deny` de `Read` no saca un archivo del
    commit.
  - Durante la vigilancia los pushes van sin git hooks (`core.hooksPath=/dev/null`): el escaneo de secretos tiene que
    estar también en CI. Un `ask` sobre `Bash(git push *)` no coincide; `Bash(git *)` sí. Los `gh`/`git` propios de
    `/ship` corren fuera del sandbox y sin `PreToolUse` ni chequeo de auto mode. Para impedir sus pushes: `deny` de
    `Bash(git push *)` en managed settings (con él no arranca ninguna vigilancia).
  - Solo vigilar donde se confía en todos los que pueden pushear a la rama o mergear a la base: su código corre en tu
    máquina. Desactivar auto-merge del PR (`gh pr merge --disable-auto <n>`). Apagarlos en la organización:
    `skillOverrides` (`"ship-local": "off"`, `"steward": "off"`) o `CLAUDE_CODE_DISABLE_SHIP=1`.
  - **PR Steward** (cloud, Team/Enterprise, beta) empuja fixes sin pedir permiso. No aprobar ni mergear es diseño, no
    garantía: antes de encenderlo, ruleset en la rama por defecto con 1 aprobación, dismiss stale, la app fuera del
    bypass y force push bloqueado. Desplegar de a un agente (Code Review → PR Steward → Approvals), piloto en
    **Manual** con **Listed users only**. `.claude/skills/steward/SKILL.md` lo lee también `/ship`: revisarlo como
    código. Para deshacer un fix, primero `@claude stop` y luego revertir.
- **Mensajes reenviados** por `-p` o el SDK que no escribió el usuario: marcarlos `isSynthetic: true`. Sin él, donde
  no se obtienen los feature flags (proveedores cloud o telemetría apagada; Opus 4.8+), cuentan como del usuario.
  (fuente: changelog v2.1.332, 2026-12-02)
- `/claude-api harness-audit` busca código de harness pensado para modelos viejos (límites de loop, subagentes,
  manejo de contexto) y propone un diff. (fuente: changelog v2.1.335, 2026-12-02)
- **Agent SDK**:
  - `query()` con `allowedTools`, `permissionMode`, `maxTurns`, `maxBudgetUsd`.
  - Hooks y `canUseTool` para el control humano.
  - `settingSources: []` para reproducibilidad en CI.
  - `allowedTools` **no** restringe si el modo es bypass.
  - Un producto propio se autentica con API key, no con OAuth de suscripción. [agent-sdk_*, legal-and-compliance]
- **Despliegue seguro**: tener en cuenta la "lethal trifecta" (datos privados + contenido no confiable + canal de
  exfiltración), contenedor endurecido y red cerrada con proxy. [agent-sdk_secure-deployment]
- `claude -p --output-format json` agrega `earlier_results`; en Claude Code on the web, las scheduled tasks avisan si un run arranca y luego falla.
  (fuente: https://code.claude.com/docs/en/changelog.md, v2.1.353, 2026-12-19)

## Obsoletas (no recomendar) [best-practices]
| Consejo viejo | Por qué ya no |
|---|---|
| Gestionar el contexto de forma agresiva | ventana de 1M y compactación automática (cerca de 400K por defecto, v2.1.334); `/clear` sigue sirviendo por foco y costo |
| `@Claude` de Claude Code in Slack | retirado; usar Claude Tag (Team/Enterprise) o sesiones cloud (fuente: https://code.claude.com/docs/en/slack.md, 2026-12-02) |
| IMPORTANT o MAYÚSCULAS | los modelos actuales siguen texto plano; el énfasis hace que se sobre-aplique la regla. Si es rígida, va en un hook |
| Subagentes "para proteger el contexto" o "para una mejor respuesta" | no mejoran la respuesta; solo aportan paralelismo, revisión ajena y menos ruido |
| "think hard", "be thorough" | el control es effort; `ultrathink` vale para un turno |
| "keep going", "don't be lazy" | causan sobre-trabajo; usar una comprobación, `/goal` o un hook `Stop`; "continue" si se corta |
| Describir arquitectura o layout en CLAUDE.md | Claude lee el repo |
| `/release-notes`, `claude login` / `claude logout` | `/release-notes` es alias de `/changelog`; `claude login` / `logout` ya no inician sesión y remiten a `claude auth login` / `logout` (changelog v2.1.345, 2026-12-12) |
| XAA de MCP (`CLAUDE_CODE_ENABLE_XAA`, `claude mcp xaa`, `--xaa`, `oauth.xaa`); `/design-login`, `/design consent`, `/design revoke` | eliminados; MCP usa OAuth normal en `/mcp` (fuente: https://code.claude.com/docs/en/changelog.md, v2.1.349 y v2.1.352, 2026-12-19) |
