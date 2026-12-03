# Fuentes leídas

| URL | Título | Qué se tomó | Fecha de lectura |
|---|---|---|---|
| https://www.conventionalcommits.org/es/v1.0.0/ | Commits Convencionales 1.0.0 (español) | Estructura, 16 ítems de la spec, FAQ, ejemplos, beneficios; errata del ítem 13 ("después" en vez de "antes" de `:`), que sigue el 2026-11-28 | 2026-11-21; releída 2026-11-28 |
| https://www.conventionalcommits.org/en/v1.0.0/ | Conventional Commits 1.0.0 (inglés) | Texto normativo de los ítems 1, 4, 8-10 y 13-16 para contrastar la traducción; FAQ (tipo equivocado antes y después de publicar, squash, reverts, extensiones); ejemplos `feat(api)!:` y `revert:` con `Refs: 676104e, a215868` | 2026-11-21; releída 2026-11-28 |
| https://www.conventionalcommits.org/en/about/ | About / Tooling | Linters de la lista (commitlint, gitlint en Python, commitsar en Go con imagen Docker, conform, sh-conventional-commits, entre otros); base Angular; la página no publica una lista de tipos | 2026-11-21; releída 2026-11-28 |
| https://semver.org/lang/es/ | Versionado Semántico 2.0.0 | MAYOR.MENOR.PARCHE, reglas 1, 3-8, pre-release (9), metadatos (10), precedencia (11), FAQ de 0.y.z, deprecación y ruptura accidental. Sigue en 2.0.0 | 2026-11-21; releída 2026-11-28 |

Tomado de otra skill (no se releyó aquí porque docs.github.com no es fuente de este encargo): el mensaje por defecto
del squash y la opción "Pull request title and description" (`github`, `references/repos-pr.md` prácticas 4-5) y el
prefijo de Dependabot (`github`, `references/seguridad-codigo.md` práctica 8).

**POR VERIFICAR**: la configuración de `gitlint` o `commitsar` (tipos y ámbitos permitidos) cuando se adopte uno; sus
docs no son fuente de este encargo.

Contenido sospechoso: ninguno. Ninguna página tenía instrucciones dirigidas a un agente.
