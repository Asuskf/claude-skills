---
name: conventional-commits
description: Especialista en Conventional Commits 1.0.0. Úsala al escribir, revisar o corregir un mensaje de commit o el título y la descripción de un PR que se fusiona con squash. Cubre tipo, ámbito, `!`, BREAKING CHANGE, cuerpo y footers, la relación con SemVer y cómo fijar tipos y ámbitos por carpeta (más el de Dependabot), con la descripción en el idioma del equipo. Se dispara con frases como "escribe el mensaje de commit", "commitea esto", "qué tipo uso", "feat o fix", "qué ámbito le pongo", "es breaking change", "cómo marco un cambio que rompe", "revisa mis commits", "título del PR", "descripción del PR para el squash", "prefijo de Dependabot", "revert de un commit", "Refs de la feature", "Co-Authored-By", "corrige el mensaje del último commit", "qué versión sube esto".
---

# Conventional Commits

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/conventional-commits.md`, léelo antes de aplicar esta skill:
ahí están cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo
genérico.

Especificación: Conventional Commits **1.0.0**. Lee [references/practicas.md](references/practicas.md) para el
detalle regla por regla (§ "La especificación"), la FAQ, SemVer y el squash de GitHub. URLs:
[references/fuentes.md](references/fuentes.md). Vecinas: `github` (squash, rulesets, Dependabot; su
`references/repos-pr.md` A4-A5) y `aws-codebuild` (dónde correría un linter de mensajes en CI).

## Convención recomendada

> No se commitea ni se hace push sin que el usuario lo pida. Esta skill redacta y revisa mensajes; el `git commit`
> lo dispara un pedido explícito. Conviene que la configuración del agente pida confirmación para `git commit` y
> `git push` y bloquee el force push.

Forma (spec, ítems 1, 5, 6, 8):

```
<tipo>[(ámbito)][!]: <descripción>

[cuerpo]

[footers]
```

**Tipos** (convención sugerida para un repo de infraestructura; la spec solo define `feat` y `fix` y admite otros,
ítem 14):

| Tipo | Cuándo | SemVer |
|---|---|---|
| `feat` | Recurso, módulo, ruta, interruptor de funcionalidad o capacidad nueva | MINOR |
| `fix` | Corrige un comportamiento mal (permiso que falta, filtro, handler) | PATCH |
| `docs` | Solo documentación, `*.md`, skills | — |
| `refactor` | Cambia el código sin cambiar el comportamiento (`moved`, renombres, extraer `locals`) | — |
| `test` | Pruebas de humo, `terraform test`, pruebas de hooks | — |
| `ci` | Definición del pipeline de CI | — |
| `build` | Empaquetado, versiones de proveedor, lock file, PR de Dependabot | — |
| `chore` | Mantenimiento sin efecto en la infra (`.gitignore`, listas de tareas) | — |
| `perf` | Mejora de latencia o costo sin cambiar el contrato (memoria de una función, capacidad) | — |
| `style` | Solo formato (`terraform fmt`), espacios, orden; cero cambio de semántica | — |
| `revert` | Deshace un commit anterior (sugerencia de la FAQ, no regla) | — |

**Ámbitos** (la spec pide un sustantivo que nombre una sección del código, ítem 4). Regla sugerida: el nombre de la
carpeta, en minúsculas y con `-` en vez de `_`; excepciones solo para no chocar con un tipo (una carpeta `ci` de
módulo → `ci-infra`). Mantén la tabla de ámbitos en el contexto del proyecto.

- Carpeta nueva = ámbito nuevo con la misma regla. Antes de usar uno, compáralo con las carpetas reales (`ls`): una
  lista a mano envejece.
- `deps` para Dependabot con `prefix: build` e `include: scope` (skill `github`, seguridad-codigo.md práctica 8); su
  descripción llega en inglés y se acepta.
- Sin ámbito cuando el cambio cruza varias secciones; mejor aún, partirlo (FAQ).

**Redacción** (convención sugerida, salvo lo marcado):
- Tipo y ámbito en **minúsculas** y en inglés (son tokens); la descripción en el idioma del equipo, en
  **imperativo** ("agrega", "corrige", "quita"), sin punto final y sin mayúscula inicial.
- Primera línea de **≤ 72 caracteres**. La spec no fija largo.
- Cuerpo: el **porqué** y lo que no se ve en el diff (efecto en el plan, recurso que se reemplaza, problema que
  cierra). Envolver a ~72 columnas.
- Footers al final (formato git trailer, ítem 8), en este orden: `BREAKING CHANGE: ...` si aplica; `Refs: <tarea>`
  con el id de la tarea o issue; y, si un agente escribió el cambio, el trailer de coautoría, p. ej.
  `Co-Authored-By: Claude <noreply@anthropic.com>` con el modelo de la sesión.

**Squash en GitHub** (skill `github`, A4-A5): si squash es el único método y el repo usa "Pull request title and
description", el **título del PR** es la primera línea del commit en `main` y la **descripción** es el cuerpo. Sin
esa opción, un PR de un solo commit toma el mensaje de ese commit: los commits de la rama también siguen esta forma.
La descripción del PR termina en el bloque de footers; cualquier texto después (una firma, "Generated with ...") va
antes de ese bloque. Detalle en practicas.md, § "Squash merge en GitHub".

**Qué cuenta como "rompe"** en una infra sin API pública versionada (SemVer regla 1 exige declarar la API pública):
un `output` o `variable` de módulo que se quita o renombra; un recurso con estado que el plan **reemplaza** (tabla,
bucket, user pool, base); un contrato que cambia para quien lo consume (claims del JWT, forma de un mensaje en cola,
rutas de la API, nombres de secretos o parámetros que otro repo lee).

## Buenas prácticas

1. Tipo obligatorio, luego ámbito opcional, `!` opcional y `: ` obligatorio. (fuente: https://www.conventionalcommits.org/en/v1.0.0/, ítem 1)
2. `feat` = funcionalidad nueva; `fix` = corrección de un bug. Lo demás, con otro tipo. (fuente: misma, ítems 2-3, 14)
3. Breaking change: `!` justo **antes** de `:` o footer `BREAKING CHANGE:` en mayúsculas; con `!` el footer es
   opcional y la descripción explica la ruptura. Recomendado usar **los dos**: el `!` para verlo en el log y el
   footer para decir qué hacer. (fuente: misma, ítems 11-13, 15)
4. La traducción `/es/` del ítem 13 dice "después de `:`"; el original dice *before* y todos los ejemplos ponen
   `feat(api)!:`. Vale el inglés. Releído el 2026-11-28: la errata sigue. (fuente: https://www.conventionalcommits.org/es/v1.0.0/ contra /en/)
5. `BREAKING-CHANGE` es sinónimo válido en el footer; los demás tokens usan guiones en vez de espacios
   (`Reviewed-by`). (fuente: misma, ítems 9, 16)
6. Si un commit encaja en dos tipos, se parte en dos commits. (fuente: misma, FAQ)
7. Escribe como si el proyecto ya estuviera publicado, aunque esté en desarrollo inicial. (fuente: misma, FAQ)
8. Mayúsculas o minúsculas da igual para la spec, pero sé consistente: recomendado, minúsculas. (fuente: misma, FAQ, ítem 15)
9. Tipo equivocado antes de fusionar: `git rebase -i` (lo hace una persona si el agente no tiene comandos
   interactivos). Ya empujado: no se reescribe; se corrige con otro commit. Tipo fuera de la spec: las herramientas
   lo ignoran. (fuente: misma, FAQ)
10. `revert:` con footer `Refs:` y los SHA revertidos. (fuente: misma, FAQ)
11. Con squash, quien fusiona deja limpio el mensaje final. Con "Pull request title and description", el título y la
    descripción del PR **son** ese mensaje. (fuente: misma, FAQ; comportamiento de GitHub en la skill `github`,
    repos-pr.md práctica 5)
12. `fix` → PATCH, `feat` → MINOR, cualquier BREAKING CHANGE → MAJOR. (fuente: https://semver.org/lang/es/ y FAQ de la spec)

## Cuotas, límites y costos que importan aquí

- La spec no impone largo de línea ni idioma: los 72 caracteres y el idioma son convención del equipo.
  (fuente: https://www.conventionalcommits.org/en/v1.0.0/)
- Linters: la lista del sitio trae dos que no piden Node: `gitlint` (Python) y `commitsar` (Go, con imagen Docker
  para CI). (fuente: https://www.conventionalcommits.org/en/about/). Su configuración exacta (tipos y ámbitos
  permitidos): **POR VERIFICAR** en la doc de cada herramienta al adoptarla.

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| `Feat: Agregué la tabla.` (mayúscula, pasado, punto final) | `feat(data): agrega la tabla de partidas` |
| `fix: cambios varios` o `chore: wip` | Di qué cambia; si un `chore` esconde un `feat`, usa `feat` |
| `feat(identity): ...` que reemplaza el user pool, sin aviso | `feat(identity)!: ...` + footer `BREAKING CHANGE:` con qué hacer |
| `feat(identity):! ...` o `feat!(identity): ...` | `feat(identity)!: ...` (el `!` justo antes de `:`) |
| `breaking change: ...` en minúsculas | `BREAKING CHANGE:` o `BREAKING-CHANGE:` |
| Un commit que mezcla dos carpetas con dos propósitos | Dos commits, uno por tipo y ámbito |
| `style` o `refactor` cuando el plan muestra destroy/create | `feat!` o `fix!` con `BREAKING CHANGE:` |
| Ámbito inventado (`lambda`, `infra`) o con `_` | El de la tabla del proyecto (con `-`) o ninguno |
| Texto después de los footers en la descripción del PR | Footers como último párrafo |
| Secreto, contraseña, ARN de cuenta real o dato personal en el mensaje | Identificadores: tarea, módulo, recurso lógico |
| Commitear por iniciativa propia | Proponer el mensaje y esperar el pedido del usuario |

## Checklist de revisión

- [ ] El usuario pidió el commit (o solo pidió el mensaje y no se ejecuta `git commit`).
- [ ] La primera línea cumple `^(feat|fix|docs|refactor|test|ci|build|chore|perf|style|revert)(\([a-z0-9-]+\))?!?: \S`.
- [ ] El ámbito está en la tabla del proyecto y su carpeta existe, o no hay ámbito.
- [ ] Primera línea ≤ 72 caracteres (`git log -1 --format=%s`), idioma del equipo, imperativo, sin punto final.
- [ ] Si rompe (output/variable quitada, recurso con estado reemplazado, contrato cambiado): `!` **y** footer
      `BREAKING CHANGE:` con qué hacer.
- [ ] Una línea en blanco entre descripción, cuerpo y footers; los footers son el último párrafo.
- [ ] Footer `Refs:` si hay tarea; `Co-Authored-By` del agente al final si lo escribió un agente.
- [ ] Nada sensible en el mensaje (secretos, cuentas, datos personales).
- [ ] En squash: el título del PR cumple lo mismo y la descripción termina en los footers.

## Ejemplos

```
feat(identity)!: impide que el usuario cambie custom:tenant_id

El atributo pasa a solo lectura para el cliente web. Cambiar
write_attributes reemplaza el cliente del user pool.

BREAKING CHANGE: el frontend debe volver a leer el output
web_client_id tras el apply.
Refs: TAREA-12
Co-Authored-By: Claude <noreply@anthropic.com>
```

```
feat(public-config): publica el dominio de auth en Parameter Store
fix(api): rechaza con 403 lo que no llega por CloudFront
docs(skills): refina la skill conventional-commits
test(scripts): cubre el filtro de la cola en la prueba de humo
ci(buildspec): fija la imagen de CodeBuild del frontend
build(local): sube el proveedor aws y regenera el lock
build(deps): bump hashicorp/aws from 6.73.0 to 6.74.0
```

```
refactor(data): migra los GSI de hash_key a key_schema

Con bloques moved; el plan no muestra destroy/create.

Refs: TAREA-9
```

```
revert: deshace "feat(edge): activa Bot Control en el WAF"

Refs: 1a2b3c4
```

Validación local sin linter: la expresión del checklist sobre `git log --format=%s` (o sobre el rango del PR).
