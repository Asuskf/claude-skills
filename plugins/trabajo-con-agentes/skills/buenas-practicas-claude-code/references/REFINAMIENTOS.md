# Registro de refinamientos

Una entrada por revisión con cambios: fecha · versión vista → nueva · qué cambió en `practicas.md` · fuente.

- 2026-11-06 · base v2.1.318 · versión inicial a partir de la lectura completa de las 228 páginas de docs
  (copia local de las docs).
- 2026-11-06 · v2.1.318 → v2.1.319 · §6: `permissions.denyInsteadOfPrompting`; §9: `/loop` autorregulado termina sin
  reprogramarse (`CLAUDE_CODE_LOOP_KEEPALIVE`) y `claude -p` en auto mode sale con 1 cuando no hay chequeo de
  seguridad. Lo demás (gateway, VS Code, fixes) no cambia ninguna práctica. Fuente:
  https://code.claude.com/docs/en/changelog.md
- 2026-11-20 · v2.1.319 → v2.1.329 · §4: `/status` lista archivos rotos de agente/skill/comando, permisos ignorados y
  matchers de hook que no coinciden (v2.1.327); §5: `/code-review` solo bugs + violaciones de CLAUDE.md, y `/simplify`
  para limpiezas (v2.1.328–329). `onFailure: "block"` ahora también en hooks `mcp_tool` (ya cubierto en §1). Code Mode
  (página nueva) es experimental y solo terminal: no cambia ninguna práctica. Lo demás (runner self-hosted, VS Code,
  fixes) no aplica. Fuente: https://code.claude.com/docs/en/changelog.md, https://code.claude.com/docs/en/code-mode.md
- 2026-12-02 · v2.1.330 → v2.1.335 · Colmena de 3 lectores (changelog; Approvals; PR Steward, `/ship`,
  share-sessions, slack y post de seguridad) + juez independiente, esfuerzo alto. §5: `REVIEW.md` en `/code-review`.
  §6: `PreSkillShellCommand`, hooks vs `deny`, `allow` amplios, `/permissions`, `sandbox.failIfUnavailable`,
  managed settings (una fuente, HKLM), dependencias, Claude Approvals. §7: compartir sesiones. §8: auto-compact cerca
  de 400K, auto mode no aplica a `-p`/SDK, costo de agentes de PR. §9: `--allowedTools`, plugins headless,
  "cloud scheduled task", `/ship`/`/steward`/PR Steward, `isSynthetic`, `harness-audit`. Obsoletas: Slack → Claude
  Tag. Juez: aprobado con correcciones (1 alta: "no mergea" era guía, no garantía; 4 medias), todas aplicadas.
  Descartado: autoUpdate por defecto de marketplaces gestionados (anunciado, sin confirmar). Fuentes en `fuentes.md`.
- 2026-12-12 · v2.1.335 → v2.1.346 · Colmena de 4 lectores (changelog; sandbox en 4 páginas; VS Code y eval-builder;
  posts de Claude Tag y WAG) + dos jueces Opus, esfuerzo alto. §4: frontmatter de más de 64 KB, `background: false`.
  §5: `/eval-builder` para medir el revisor. §6: hooks en auto mode, hook HTTP y `allowedDomains`, WebFetch con
  sandbox, terminal de VS Code, sandbox reescrito (no es frontera, modo estricto y sus huecos, `strictAllowlist`,
  credenciales que siguen legibles, bwrap/socat, prueba), managed (valor inválido, claves nuevas). §7: `/plan`.
  §8: `lockedEffortLevel`, auto mode, `mv` en accept edits. §9: códigos de salida de `-p`, cambio de cuenta, Remote
  Control (`disableRemoteControl` lo mantiene apagado: el juez corrigió una fila que pedía quitarlo), Claude Tag y
  WAG. Obsoletas: `/release-notes`, `claude login`. Fuentes: changelog, sandbox-*, vs-code-guide, eval-builder.
- 2026-12-19 · v2.1.346 → v2.1.353 · Colmena de 4 lectores (changelog; desktop-ssh; self-hosted agent proxy; posts de
  subagentes, evals, SDLC y Block) + juez Opus, esfuerzo alto (0 altos, 15 medios/bajos, todos aplicados). §4:
  `MEMORY.md` no estricto, `CLAUDE_CONFIG_DIR`, `$N` en skills, `!` en `-p`, skills de MCP en GA. §5: `/code-review`
  en pilas, nits ocultos, eval pequeño repetido, revisor en sombra. §6: `xargs`, parámetros MCP, deny visibles en auto
  mode, `disableAllHooks` de usuario, sandbox, SSH desde Desktop, agent proxy. §8: 64 subagentes, auto-compact en
  Desktop, `ANTHROPIC_DEFAULT_*`, cuándo plegar subagentes, re-probar effort. §9: `earlier_results`. Obsoletas: XAA y
  `/design-*`. Fuentes: changelog, desktop-ssh*, self-hosted-agent-proxy*, posts de claude.com.
