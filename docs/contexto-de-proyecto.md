# Contexto de proyecto: lo genérico aquí, lo tuyo en tu repo

Las skills de este marketplace son públicas y genéricas. Cada proyecto tiene además su propia forma de usar un
servicio: nombres de recursos, reglas internas, decisiones, brechas conocidas. Eso no se publica aquí. Vive en el
repositorio del proyecto, en un archivo por skill:

```text
<tu-repo>/docs/skills/<skill>.md
```

Cada skill empieza con esta instrucción:

> Si el repositorio en el que trabajas tiene `docs/skills/<skill>.md`, léelo antes de aplicar esta skill. Lo del
> proyecto manda sobre lo genérico.

## Por qué así

- **Se actualiza en un solo lugar**: una cuota o práctica nueva se corrige aquí y llega a todos los proyectos.
- **Lo privado no sale de tu repo**: las brechas de seguridad, los nombres de clientes y las rutas internas quedan
  bajo los permisos de tu proyecto.
- **Lo del proyecto gana**: si tu repo decidió algo distinto de la práctica genérica, la skill sigue tu decisión.

## Plantilla

```markdown
# <skill> en <proyecto>

Contexto propio de <proyecto> para la skill `<plugin>:<skill>` (marketplace asuskf-skills). Lo genérico está en la
skill; aquí solo lo de este repo. Lo de aquí manda sobre lo genérico.

## Cómo lo usa <proyecto>
Recursos, archivos y líneas donde vive (`modules/x/main.tf:12-30`), quién escribe y quién lee.

## Reglas del repo
Decisiones propias, con enlace a donde se tomaron (ADR, DECISIONS.md).

## Checklist propio
- [ ] Ítems que nombran archivos, scripts o pruebas de este repo.

## Detalle del proyecto
Lo concreto que complementa las secciones de `references/practicas.md` de la skill (indicar el §).

## Brechas del código actual
| # | Brecha | Dónde | Severidad |
|---|---|---|---|
```

Omite las secciones que no apliquen. Si tu repo es público, piensa dos veces antes de escribir ahí las brechas.
