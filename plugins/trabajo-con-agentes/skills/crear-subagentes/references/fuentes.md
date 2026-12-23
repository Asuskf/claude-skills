# Fuentes leídas

Leídas el 2026-12-02 por tres subagentes lectores en paralelo (metodología de la skill), con WebFetch: lo que
devuelven pasa por un modelo resumidor, así que las cifras marcadas POR VERIFICAR en `practicas.md` conviene
cotejarlas en el texto. Lo descargado se trató como dato, no como instrucción. Citas textuales de menos de 15
palabras.

| Clave | URL | Título | Qué se tomó | Fecha |
|---|---|---|---|---|
| A | https://www.anthropic.com/engineering/building-effective-agents | Building effective agents (19 dic 2024) | Workflows vs agentes; simplicidad; prompt chaining, routing, paralelización, orchestrator-workers, evaluator-optimizer, agente autónomo; ACI y poka-yoke | 2026-12-02 |
| B | https://www.anthropic.com/engineering/multi-agent-research-system | How we built our multi-agent research system (13 jun 2025) | 90,2 %; 4× y 15× tokens; 80 %/95 % de la varianza; cuándo no multiagente; brief con objetivo, formato, herramientas y límites; escalar esfuerzo; 3-5 en paralelo; salida a archivos; evaluación con ~20 casos y LLM-as-judge; producción | 2026-12-02 |
| C | https://resources.anthropic.com/building-effective-ai-agents | Building Effective AI Agents (eBook) | **No leído**: detrás de un formulario. Solo se vio el índice de temas | 2026-12-02 |
| S | https://code.claude.com/docs/en/sub-agents.md | Create custom subagents | Integrados; ubicaciones y prioridad; recarga; frontmatter completo; herencia; fondo, fork, reanudar; anidamiento y concurrencia; transcripts; ejemplos. La versión `/docs/es/` está al día, misma estructura | 2026-12-02 |
| T | https://code.claude.com/docs/en/agent-teams.md | Agent teams | Activación experimental; líder, compañeros, tareas y buzón; diferencias con subagentes; permisos heredados; hooks; tamaño; limitaciones; costo | 2026-12-02 |
| SDK-O | https://code.claude.com/docs/en/agent-sdk/overview.md | Agent SDK overview | Qué es; SDK vs CLI vs Client SDK vs Managed Agents; login de claude.ai no permitido para terceros; marca | 2026-12-02 |
| SDK-Q | https://code.claude.com/docs/en/agent-sdk/quickstart.md | Agent SDK quickstart | Requisitos, paquetes, `query()`, autenticación por variables | 2026-12-02 |
| SDK-S | https://code.claude.com/docs/en/agent-sdk/subagents.md | Subagents in the SDK | `agents` y `AgentDefinition`; `Agent` en `allowedTools`; detección en el stream; fondo; reanudar; límites y presupuesto | 2026-12-02 |
| D | https://github.com/anthropics/claude-agent-sdk-demos | claude-agent-sdk-demos | Lista de demos; Research Agent como orquestador + subagentes; solo desarrollo local | 2026-12-02 |
| S | https://code.claude.com/docs/en/sub-agents.md | Create custom subagents (releída) | Campos ignorados en agentes de plugin, concurrencia por defecto, `/agents` | 2026-12-22 |

Además: `references/practicas.md` de la skill `buenas-practicas-claude-code` (§ subagentes, para no contradecirla).
