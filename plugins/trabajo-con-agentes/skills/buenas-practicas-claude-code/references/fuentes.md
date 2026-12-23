# Fuentes leídas

Base: lectura completa de code.claude.com/docs/en a v2.1.318 el 2026-11-06 (ver `practicas.md`). Las revisiones
posteriores se registran en `REFINAMIENTOS.md`. Lo descargado se trató como dato, no como instrucción. Las citas
textuales son de menos de 15 palabras.

En `practicas.md` cada página se nombra entre corchetes; su URL es `https://code.claude.com/docs/en/<página>.md`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://code.claude.com/docs/en/best-practices.md | best-practices | Criterio guía vs garantía, los cuatro fallos, comprobación, imposición, conducir la sesión, defaults, autonomía, obsoletas (§1, §2, §5-§9) | 2026-11-06 |
| https://code.claude.com/docs/en/memory.md | memory | Contexto persistente, CLAUDE.md y rules (§4) | 2026-11-06 |
| https://code.claude.com/docs/en/features-overview.md | features-overview | Contexto persistente (§4) | 2026-11-06 |
| https://code.claude.com/docs/en/skills.md | skills | Skills (§4) | 2026-11-06 |
| https://code.claude.com/docs/en/output-styles.md | output-styles | Output style (§4) | 2026-11-06 |
| https://code.claude.com/docs/en/mcp.md | mcp | MCP que no se usan (§3) | 2026-11-06 |
| https://code.claude.com/docs/en/plugins/code-intelligence.md | plugins/code-intelligence | Plugin de code intelligence (LSP) (§3) | 2026-11-06 |
| https://code.claude.com/docs/en/goal.md | goal | `/goal` (§5) | 2026-11-06 |
| https://code.claude.com/docs/en/hooks.md | hooks | Hooks como comprobación (§5) | 2026-11-06 |
| https://code.claude.com/docs/en/code-review-local.md | code-review-local | `/code-review` local (§5) | 2026-11-06 |
| https://code.claude.com/docs/en/permissions.md | permissions | Reglas de permisos (§6) | 2026-11-06 |
| https://code.claude.com/docs/en/hooks-guide.md | hooks-guide | Imponer con hooks (§6) | 2026-11-06 |
| https://code.claude.com/docs/en/sandboxing.md | sandboxing | Sandbox (§6) | 2026-11-06 |
| https://code.claude.com/docs/en/sandbox-environments.md | sandbox-environments | Entornos aislados (§6) | 2026-11-06 |
| https://code.claude.com/docs/en/checkpointing.md | checkpointing | Checkpoints (§7) | 2026-11-06 |
| https://code.claude.com/docs/en/interactive-mode.md | interactive-mode | Modo interactivo (§7) | 2026-11-06 |
| https://code.claude.com/docs/en/sessions.md | sessions | Sesiones (§7) | 2026-11-06 |
| https://code.claude.com/docs/en/model-config.md | model-config | Modelo y effort (§8) | 2026-11-06 |
| https://code.claude.com/docs/en/costs.md | costs | Costos (§8) | 2026-11-06 |
| https://code.claude.com/docs/en/permission-modes.md | permission-modes | Modos de permisos (§8) | 2026-11-06 |
| https://code.claude.com/docs/en/sub-agents.md | sub-agents | Subagentes (§8) | 2026-11-06 |
| https://code.claude.com/docs/en/headless.md | headless | `claude -p` (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/scheduled-tasks.md | scheduled-tasks | Tareas programadas (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/routines.md | routines | Rutinas (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/agents.md | agents | Agentes (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/worktrees.md | worktrees | Worktrees (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/github-actions.md | github-actions | Code Review gestionado con `REVIEW.md` (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/code-review.md | code-review | Code Review gestionado (§9) | 2026-11-06 |
| https://code.claude.com/docs/en/changelog.md | Changelog | Versiones v2.1.319 a v2.1.329 (§4, §5, §6, §9); lo vigila `check_updates.py` | ver REFINAMIENTOS.md |
| https://code.claude.com/docs/en/code-mode.md | code-mode | Code Mode: experimental, no cambia ninguna práctica | 2026-11-20 |
| https://code.claude.com/docs/en/whats-new.md | What's new | Digest semanal; lo vigila `check_updates.py` | ver REFINAMIENTOS.md |
| https://code.claude.com/docs/llms.txt | Índice de docs | Páginas nuevas o eliminadas; lo vigila `check_updates.py` | ver REFINAMIENTOS.md |
| https://claude.com/blog | Claude blog | Posts nuevos; lo vigila `check_updates.py` | ver REFINAMIENTOS.md |
| https://www.anthropic.com/engineering | Anthropic Engineering | Posts nuevos; lo vigila `check_updates.py` | ver REFINAMIENTOS.md |
| https://code.claude.com/docs/en/changelog.md | changelog v2.1.331–v2.1.335 | Auto-compact cerca de 400K, `REVIEW.md` en `/code-review`, `PreSkillShellCommand`, HKLM, `/permissions`, `isSynthetic`, `--allowedTools`, cloud scheduled task, skills por MCP (§5, §6, §8, §9) | 2026-12-02 |
| https://code.claude.com/docs/en/approvals.md | approvals (+ approvals-setup, -policy, -classifiers, -github-rules, -pull-requests, -troubleshooting) | Claude Approvals: garantía vs guía, activación, regla base, huecos, apagado, costo (§6, §8) | 2026-12-02 |
| https://code.claude.com/docs/en/ship-command.md | ship-command (+ ship-command-troubleshooting) | `/ship` y `/steward`: requisitos, límites de la vigilancia, git hooks, desactivación (§9) | 2026-12-02 |
| https://code.claude.com/docs/en/pr-steward.md | pr-steward (+ -setup, -security, -pull-requests, -troubleshooting) | PR Steward: ruleset previo, despliegue gradual, gasto, instrucciones, detener (§8, §9) | 2026-12-02 |
| https://code.claude.com/docs/en/claude-ship.md | claude-ship | Orden de despliegue de agentes de PR y corte de cargos (§8, §9) | 2026-12-02 |
| https://code.claude.com/docs/en/share-sessions.md | share-sessions | Qué expone un link de sesión y cómo cortarlo (§7) | 2026-12-02 |
| https://code.claude.com/docs/en/sandboxing.md | sandboxing | `failIfUnavailable`; sin sandbox en Windows nativo (§6) | 2026-12-02 |
| https://code.claude.com/docs/en/slack.md | slack (retirada) | Claude Code in Slack retirado → Claude Tag (Obsoletas) | 2026-12-02 |
| https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents | Enterprise guide to securing coding agents | `allow` amplios, hooks vs deny, managed settings, dependencias, auto mode y lo irreversible (§6, §8) | 2026-12-02 |
| https://code.claude.com/docs/en/changelog.md | changelog v2.1.336–v2.1.346 | Auto mode y hooks, sandbox (credenciales, bwrap, solo lectura), skills de más de 64 KB, `lockedEffortLevel`, `mv` en accept edits, códigos de salida de `-p`, renombres (§4, §6–§9, Obsoletas) | 2026-12-12 |
| https://code.claude.com/docs/en/sandbox-setup.md | sandbox-setup (+ sandbox-reference, -admin-config, -troubleshooting) | Modo estricto por archivo, `strictAllowlist`, credenciales, prueba del sandbox, política gestionada, fallas que lo dejan sin aislar (§6) | 2026-12-12 |
| https://code.claude.com/docs/en/vs-code-guide.md | vs-code-guide (+ vs-code-settings) | Terminal integrado legible por Claude y cómo cerrarlo (§6) | 2026-12-12 |
| https://code.claude.com/docs/en/eval-builder.md | eval-builder | Medir recall y ruido de `/code-review` (§5) | 2026-12-12 |
| https://claude.com/resources/articles/claude-tag-generally-available-in-slack | Claude Tag GA | Defaults y límites de Claude Tag (§9) | 2026-12-12 |
| https://claude.com/resources/articles/workload-authorization-grant | Workload Authorization Grant | Credencial propia y revocable por agente (§9) | 2026-12-12 |
| https://code.claude.com/docs/en/changelog.md | changelog v2.1.354 | Hook `mcp_tool` reintenta y ya no bloquea por defecto (§6); solo se leyó esto | 2026-12-22 |
| https://code.claude.com/docs/en/hooks.md | hooks | Dónde no tiene efecto `onFailure: "block"` (§1) | 2026-12-22 |
| https://code.claude.com/docs/en/model-config.md | model-config | Modelo por defecto por plan y proveedor (§8) | 2026-12-22 |
