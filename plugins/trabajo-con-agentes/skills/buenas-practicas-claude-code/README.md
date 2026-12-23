<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `trabajo-con-agentes:buenas-practicas-claude-code`

**Buenas prácticas de Claude Code**

Buenas prácticas oficiales de Claude Code, que se mantienen al día solas. Revisa el changelog, el "What's new", el índice de docs y los blogs de Claude/Anthropic, y refina sus propias referencias con lo nuevo. Úsala al diseñar o revisar un CLAUDE.md, rules, skills, subagentes, hooks, permisos, sandbox o MCP; al preparar una sesión o una corrida autónoma (headless, /loop, tareas programadas, CI, Agent SDK); al decidir modelo, effort o costo; al escribir material formativo sobre Claude Code; o cuando pidan "buenas prácticas", "¿estoy usando bien Claude Code?", "revisa mi setup", "¿qué hay de nuevo en Claude Code?" o "actualiza las buenas prácticas".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`trabajo-con-agentes`](../../README.md) | 52 | 2026-12-22 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install trabajo-con-agentes@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- (ver la `description` en `SKILL.md`)

Para forzarla:

```text
/trabajo-con-agentes:buenas-practicas-claude-code <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Paso 0: ¿hay novedades? (siempre, salvo que se acabe de hacer), Paso 1: refinar con lo nuevo, Paso 2: aplicar las prácticas |
| [`estado.json`](estado.json) | script / datos de la skill |
| [`references/BITACORA.md`](references/BITACORA.md) | Bitácora de la revisión en curso |
| [`references/REFINAMIENTOS.md`](references/REFINAMIENTOS.md) | Registro de refinamientos |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de Claude Code |
| [`scripts/check_updates.py`](scripts/check_updates.py) | script / datos de la skill |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/buenas-practicas-claude-code.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
