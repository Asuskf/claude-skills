# Conventional Commits 1.0.0: la especificación explicada

Fuente principal: https://www.conventionalcommits.org/en/v1.0.0/ (contrastada con la traducción
https://www.conventionalcommits.org/es/v1.0.0/). Las palabras DEBE/PUEDE siguen RFC 2119 (MUST/MAY), como indica la
propia spec. Lo que es convención sugerida y no de la spec va marcado **[convención]**.

## Estructura

```
<tipo>[ámbito opcional]: <descripción>

[cuerpo opcional]

[footer(s) opcional(es)]
```

## La especificación, regla por regla

1. **Prefijo de tipo.** Todo commit DEBE empezar con un tipo (un sustantivo: `feat`, `fix`, ...), seguido de un
   ámbito OPCIONAL, un `!` OPCIONAL y los dos puntos y el espacio REQUERIDOS.
   Ejemplos: `feat(api): ...`, `docs: ...`. Sin `: ` (con espacio) el parser no lo reconoce.
2. **`feat`.** DEBE usarse cuando el commit agrega funcionalidad. En infraestructura: recurso nuevo, módulo nuevo,
   interruptor de funcionalidad, ruta nueva, alarma nueva.
3. **`fix`.** DEBE usarse cuando corrige un bug. En infraestructura: permiso IAM que faltaba, filtro mal escrito,
   handler que devuelve el código equivocado.
4. **Ámbito.** PUEDE ir tras el tipo; si va, DEBE ser un sustantivo que describa una sección del código, entre
   paréntesis. **[convención]** El nombre de la carpeta en minúsculas y con `-` en vez de `_` (`public-config`),
   con excepciones solo para no chocar con un tipo, más ámbitos para lo que no es carpeta (`deps` de Dependabot).
   La tabla concreta vive en el contexto del proyecto. Si aparece una carpeta nueva, su ámbito sale de la misma
   regla.
5. **Descripción.** DEBE ir justo después de `: ` y resume el cambio. **[convención]** En el idioma del equipo,
   imperativo, sin punto final, primera línea completa ≤ 72 caracteres.
6. **Cuerpo.** PUEDE ir tras la descripción, separado por **una línea en blanco**.
7. **Cuerpo libre.** Cualquier forma, varios párrafos. **[convención]** Cuenta el porqué y el efecto en el plan
   (qué se crea, qué se reemplaza, qué problema cierra).
8. **Footers.** PUEDEN ir tras el cuerpo, separados por una línea en blanco. Cada uno es un token, luego `: ` o
   ` #`, luego un valor (inspirado en los *git trailers*). **[convención]** `Refs: <tarea>`,
   `BREAKING CHANGE: ...`, `Co-Authored-By: ...`.
9. **Token con guiones.** El token DEBE usar `-` en vez de espacios (`Reviewed-by`, `Co-Authored-By`). La única
   excepción es `BREAKING CHANGE`.
10. **Valor multilínea.** El valor PUEDE tener espacios y saltos de línea; el parseo termina en el siguiente par
    token/separador válido. Por eso cada footer va en su propia línea, sin líneas en blanco intermedias raras.
11. **Señalar la ruptura.** Los cambios que rompen DEBEN indicarse en el prefijo o como footer.
12. **Footer de ruptura.** `BREAKING CHANGE:` en mayúsculas, espacio y descripción.
13. **`!` en el prefijo.** Si va en el prefijo, DEBE ser un `!` **inmediatamente antes** de `:`. Con `!` se PUEDE
    omitir el footer y la descripción DEBE explicar la ruptura. **[convención]** Usar los dos: `!` para el log,
    footer para el procedimiento (qué recurso se reemplaza, qué output cambia).
    - **Ojo con la traducción**: la versión `/es/` dice "inmediatamente después de `:`"; el original inglés dice
      *immediately before the `:`* y todos los ejemplos ponen `feat(api)!:`. Vale el inglés.
14. **Otros tipos.** PUEDEN usarse tipos distintos de `feat` y `fix` (p. ej. `docs`). **[convención]** Lista
    sugerida: `feat fix docs refactor test ci build chore perf style revert`. La spec solo dice que se basa en las
    guías de commits de Angular; la página "About" no publica una lista de tipos. La lista es decisión de cada repo y
    no depende de ningún paquete (fuente: https://www.conventionalcommits.org/en/about/).
15. **Mayúsculas.** Ningún elemento distingue mayúsculas, salvo `BREAKING CHANGE`, que DEBE ir en mayúsculas.
    **[convención]** Todo en minúsculas para tipo y ámbito.
16. **Sinónimo.** `BREAKING-CHANGE` DEBE tratarse igual que `BREAKING CHANGE` como token de footer.

## Preguntas frecuentes (resumidas)

- **Desarrollo inicial**: escribe como si ya estuviera publicado; alguien más lo usa. Aplica aunque aún no exista un
  entorno real.
- **¿Mayúsculas o minúsculas?** Cualquiera, con consistencia. Recomendado: minúsculas.
- **Un commit con dos tipos**: vuelve y haz varios commits. Por ejemplo, separar un `refactor(data)` (migración sin
  cambio de plan) de un `feat(data)` posterior.
- **¿Frena el desarrollo rápido?** Frena el desorden, no la velocidad sostenida.
- **¿Limita los tipos?** Empuja hacia ciertos commits (fixes); cada equipo puede definir sus tipos.
- **Relación con SemVer**: `fix` → PATCH, `feat` → MINOR, BREAKING CHANGE de cualquier tipo → MAJOR.
- **Versionar extensiones de la spec**: con SemVer propio. Las convenciones de un repo son una extensión local; si
  cambian, se anotan en su registro de decisiones.
- **Usé el tipo equivocado**: antes de fusionar o publicar, `git rebase -i` para editar el historial. Si el tipo
  no es de la spec, las herramientas basadas en ella ignoran ese commit. (Si el agente no tiene comandos
  interactivos, el rebase lo hace una persona.) Después de publicar, la FAQ deja la limpieza a las herramientas y
  procesos de cada equipo. **[convención]** Lo empujado no se reescribe (conviene que un hook bloquee el force
  push); se corrige con un commit nuevo (o `revert`).
- **¿Todos los contribuyentes deben usarla?** No. Con flujos basados en squash, quien fusiona limpia el mensaje.
- **Reverts**: la spec no los define. Sugiere tipo `revert` con footer que referencie los SHA revertidos:

  ```
  revert: deshace "feat(edge): activa Bot Control en el WAF"

  Refs: 1a2b3c4
  ```

## Relación con SemVer 2.0.0

Fuente: https://semver.org/lang/es/

- `MAYOR.MENOR.PARCHE`: MAYOR por cambios incompatibles de la API, MENOR por funcionalidad compatible, PARCHE por
  correcciones compatibles.
- Regla 1: hay que declarar una **API pública**. **[convención]** Un repo de infraestructura que no publica
  versiones tiene como "API" los `variable`/`output` de cada módulo, los recursos con estado y los contratos que
  consumen otros (claims del JWT, rutas de la API, mensajes de cola, esquema de tablas).
- Regla 4: versión `0.y.z` = desarrollo inicial, todo puede cambiar. Regla 5: `1.0.0` fija la API pública.
- Regla 6 → PARCHE (`fix`), regla 7 → MENOR (`feat`; reinicia el parche), regla 8 → MAYOR (BREAKING CHANGE;
  reinicia menor y parche).
- Regla 3: lo publicado no se modifica; cualquier cambio es una versión nueva (igual que no reescribir commits ya
  empujados).
- FAQ de SemVer: para deprecar, documentar y sacar una MENOR que aún lo soporte, y quitarlo en la siguiente MAYOR.
  **[convención]** Por ejemplo: primero se deja de usar un argumento deprecado del proveedor, sin romper.
- FAQ de SemVer: si una MENOR rompió algo por accidente, se corrige con otra MENOR que restaure la compatibilidad;
  no se toca la publicada.
- **[convención]** Sin tags ni releases, el mapeo sirve para decidir **cuánto avisar**, no para numerar. Si algún
  día se versiona un módulo, el historial ya lo permite.

## Squash merge en GitHub

- La FAQ de la spec valida el flujo: con squash, el mensaje final lo pone quien fusiona, así que los commits
  intermedios de la rama pueden ser imperfectos.
- Comportamiento de GitHub, verificado en docs.github.com por la skill `github` (`references/repos-pr.md`,
  prácticas 4-5): por defecto, un PR de **un** commit toma el mensaje de ese commit, y uno de **varios** toma el
  título del PR más la lista de commits. Con "Pull request title and description": el **título del PR** es la
  primera línea y la **descripción** es el cuerpo.
- **[convención]** Consecuencias, si squash es el único método:
  - El **título del PR** sigue `tipo(ámbito)!: descripción`, ≤ 72 caracteres. Los commits de la rama también, por
    si el repo queda con el mensaje por defecto.
  - La **descripción del PR** es el cuerpo del commit: el porqué, y al final el bloque de footers
    (`BREAKING CHANGE:` si aplica, `Refs:`, `Co-Authored-By`). Los footers van tras el cuerpo (ítem 8), así que
    nada va después de ellos: una firma o un "Generated with ..." se pone antes del bloque.
  - La plantilla de PR que propone la skill `github` (A26) debe terminar con ese bloque.
  - Dependabot: `commit-message.prefix: build` con `include: scope` da `build(deps): ...` (skill `github`,
    seguridad-codigo.md práctica 8). Su descripción llega en inglés; se acepta.
  - Un PR = una tarea = un commit en `main` = un tipo.

## Mensajes que se revisan aquí

Plantilla para pedir un mensaje: el diff (o `git diff --staged --stat` + lo esencial), la tarea, y si el plan
reemplaza algo. Con eso:

1. ¿Agrega capacidad (`feat`), corrige (`fix`) u otra cosa? Si son dos, partir.
2. ¿Qué sección? → ámbito de la tabla del proyecto; confirma que la carpeta existe (`ls`).
3. ¿El plan muestra `-/+` en un recurso con estado, o cambia un output/variable/contrato? → `!` + footer.
4. Descripción en imperativo, idioma del equipo, ≤ 72 en total.
5. Cuerpo con el porqué; footers `BREAKING CHANGE`, `Refs`, `Co-Authored-By` en ese orden.
