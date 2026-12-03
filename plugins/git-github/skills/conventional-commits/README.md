<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `git-github:conventional-commits`

**Conventional Commits**

Especialista en Conventional Commits 1.0.0. Úsala al escribir, revisar o corregir un mensaje de commit o el título y la descripción de un PR que se fusiona con squash. Cubre tipo, ámbito, `!`, BREAKING CHANGE, cuerpo y footers, la relación con SemVer y cómo fijar tipos y ámbitos por carpeta (más el de Dependabot), con la descripción en el idioma del equipo.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`git-github`](../../README.md) | 4 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install git-github@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "escribe el mensaje de commit"
- "commitea esto"
- "qué tipo uso"
- "feat o fix"
- "qué ámbito le pongo"
- "es breaking change"
- "cómo marco un cambio que rompe"
- "revisa mis commits"
- "título del PR"
- "descripción del PR para el squash"
- "prefijo de Dependabot"
- "revert de un commit"
- "Refs de la feature"
- "Co-Authored-By"
- "corrige el mensaje del último commit"
- "qué versión sube esto"

Para forzarla:

```text
/git-github:conventional-commits escribe el mensaje de commit
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Convención recomendada, Buenas prácticas, Cuotas, límites y costos que importan aquí, Antipatrones y errores frecuentes, Checklist de revisión, Ejemplos |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Conventional Commits 1.0.0: la especificación explicada |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/conventional-commits.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
