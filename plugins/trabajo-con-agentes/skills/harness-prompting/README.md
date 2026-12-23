<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `trabajo-con-agentes:harness-prompting`

**Harness prompting**

Mejora prompts y la forma de trabajar con Claude Code aplicando Harness Engineering: diagnóstico por capas, definición de "hecho" verificable, alcance WIP=1, feature lists, handoff entre sesiones, maker/checker, /goal y loops, grafos. Se mantiene al día sola, revisando cambios en el sitio Learn Harness Engineering (walkinglabs) y refinando sus referencias. Úsala al escribir o revisar un prompt o un encargo a un agente, al planear una sesión o una tarea larga o multisesión, al preparar trabajo autónomo (/goal, /loop, subagentes, workflows), al cerrar una sesión o pedir un handoff, cuando el agente "dice que terminó y no", se dispersa o pierde el hilo entre sesiones, o cuando pidan "mejora este prompt", "¿cómo le pido esto a Claude?", "arma el goal", "prompt de revisor", "handoff" o "actualiza harness-prompting".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`trabajo-con-agentes`](../../README.md) | 5 | 2026-12-02 |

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
/trabajo-con-agentes:harness-prompting <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Paso 0: ¿cambió el curso? (siempre, salvo que se acabe de hacer), Paso 1: refinar con lo nuevo, Paso 2: según el pedido, Criterios fijos (se aplican siempre) |
| [`estado.json`](estado.json) | script / datos de la skill |
| [`references/BITACORA.md`](references/BITACORA.md) | Bitácora de la revisión en curso |
| [`references/REFINAMIENTOS.md`](references/REFINAMIENTOS.md) | Registro de refinamientos |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/plantillas.md`](references/plantillas.md) | Plantillas para prompts y archivos de harness |
| [`references/principios.md`](references/principios.md) | Principios de Harness Engineering aplicados a prompts e interacción |
| [`scripts/check_updates.py`](scripts/check_updates.py) | script / datos de la skill |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/harness-prompting.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
