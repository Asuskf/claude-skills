<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `trabajo-con-agentes:crear-subagentes`

**Crear subagentes**

Diseña, escribe, revisa y prueba subagentes de Claude Code (.claude/agents/*.md) y decide si conviene un subagente, una skill, un fork, un agent team, un Workflow o el Agent SDK. Aplica una metodología para skills y agentes (lectores en paralelo que leen fuentes, un revisor independiente que contrasta, y el agente principal que saca la conclusión). Úsala al crear o editar un archivo de .claude/agents/, al escribir el brief que se le pasa a un subagente, al elegir tools, model, permissionMode, maxTurns, memory o isolation, al armar un orquestador con trabajadores o un par generador/evaluador, o al ver por qué un subagente no se dispara o gasta demasiado.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`trabajo-con-agentes`](../../README.md) | 10 | 2026-12-22 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install trabajo-con-agentes@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "crea un subagente"
- "agente revisor"
- "agente de solo lectura"
- "orquestador y subagentes"
- "colmena de agentes"
- "multiagente"
- "agent teams"
- "subagentes en paralelo"
- "el subagente no se invoca"
- "frontmatter del agente"
- "Agent SDK"
- "AgentDefinition"

Para forzarla:

```text
/trabajo-con-agentes:crear-subagentes crea un subagente
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Primero: ¿hace falta un subagente?, Metodología: leer → concluir → revisar, El brief de delegación, Escribir el archivo `.claude/agents/<nombre>.md`, Reglas generales, Antipatrones, Checklist de revisión de un agente |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/plantillas.md`](references/plantillas.md) | Plantillas de subagentes |
| [`references/practicas.md`](references/practicas.md) | Subagentes: detalle de cada práctica |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/crear-subagentes.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
