<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `trabajo-con-agentes:harness2`

**Harness²**

Aplica Harness² (google-research/harness2), el método de recursive agent harnessing: mejorar el harness de un agente (system prompt, guardrails, memoria, guía de tools, subagentes, skills, scripts, plugins o hooks) sin tocar el modelo, con Propose–Probe–Compose. Se proponen ediciones de procedimiento y de dominio por separado, se prueban sobre la misma tarea, se compone desde los contrastes entre ejecuciones sin ground truth, y se guardan lecciones con evidencia. Explica también cómo instalar, correr, juzgar y reanudar Harness² con sus benchmarks y qué riesgos tiene. Se mantiene al día sola revisando el repo. Úsala para mejorar un CLAUDE.md, una skill o un subagente a partir de corridas reales, para decidir si una regla es de procedimiento o de dominio, o cuando pidan "harness2", "Harness²", "recursive agent harnessing", "Propose-Probe-Compose", "mejorar el harness sin ground truth", "correr harness2 en JobBench, LAB o WorkBuddy", "harness2-judge" o "actualiza harness2".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`trabajo-con-agentes`](../../README.md) | 6 | 2026-12-20 |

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
/trabajo-con-agentes:harness2 <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Paso 0: ¿cambió el repo? (siempre, salvo que se acabe de hacer), Paso 1: refinar con lo nuevo, Paso 2: según el pedido, Criterios fijos |
| [`estado.json`](estado.json) | script / datos de la skill |
| [`references/BITACORA.md`](references/BITACORA.md) | Bitácora de la revisión en curso |
| [`references/REFINAMIENTOS.md`](references/REFINAMIENTOS.md) | Registro de refinamientos |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/metodo.md`](references/metodo.md) | Método Harness² |
| [`references/uso.md`](references/uso.md) | Instalar, correr y juzgar Harness² |
| [`scripts/check_updates.py`](scripts/check_updates.py) | script / datos de la skill |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/harness2.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
