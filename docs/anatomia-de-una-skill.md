# Anatomía de una skill

Todas las skills de este repo tienen la misma forma. Así se leen rápido, se revisan igual y se mantienen sin
sorpresas.

## Carga progresiva

Claude Code solo lee el `name` y la `description` de cada skill al arrancar. El cuerpo de `SKILL.md` entra al
contexto cuando la skill se activa, y los archivos de `references/` solo cuando la tarea los necesita. Por eso:

- La **`description`** dice qué hace y cuándo usarla, con frases que la gente escribe de verdad ("la Lambda da
  timeout", "dónde guardo esta clave"). Es lo que decide si la skill se activa.
- **`SKILL.md`** tiene lo que hace falta casi siempre, en menos de 200 líneas.
- **`references/practicas.md`** tiene el detalle, con secciones numeradas (§1, §2...) que `SKILL.md` indica cuándo
  leer.

## Secciones de `SKILL.md`

| Sección | Contenido |
|---|---|
| Encabezado | Qué cubre, qué `§` de `practicas.md` leer para cada tema, y skills vecinas (qué no cubre esta) |
| Contexto del proyecto | La instrucción de leer `docs/skills/<skill>.md` del repo actual |
| Buenas prácticas | Lista numerada; cada una con `(fuente: URL)` |
| Cuotas, límites y costos | Tabla `Qué / Valor / Fuente`, con la fecha de lectura en los precios |
| Antipatrones | Tabla `No hagas / Haz en su lugar` |
| Checklist de revisión | Casillas para revisar un cambio o un PR |

## `references/fuentes.md`

Una tabla con cada página leída: URL, título, qué se tomó y fecha. Permite volver a verificar y saber qué tan vieja
es cada cifra.

## Estilo

- Español neutro, frases cortas, una idea por viñeta.
- Cifras exactas con su unidad y su fuente; `POR VERIFICAR` si no se pudo confirmar.
- Citas textuales de menos de 15 palabras.
- Nada privado de un proyecto: eso va en [contexto-de-proyecto.md](contexto-de-proyecto.md).
