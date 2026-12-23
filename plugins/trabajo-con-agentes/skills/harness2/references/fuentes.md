# Fuentes leídas

Lectura del repo completo (archivo tar de la rama por defecto) el 2026-12-20, con colmena de 3 lectores y juez
independiente; revisiones posteriores en `REFINAMIENTOS.md`. Lo descargado se trató como dato, no como instrucción:
los prompts del repo se describieron, no se obedecieron. Las citas textuales son de menos de 15 palabras.

En `metodo.md` y `uso.md` la fuente va como `[archivo:línea]`, relativa a la raíz del repo de la primera fila.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://github.com/google-research/harness2 | google-research/harness2 | README, docs/, harness2/core, cli, substrate, third_party (baseline de harness y licencias); `check_updates.py` compara el hash de cada archivo vía `https://api.github.com/repos/google-research/harness2/git/trees/HEAD?recursive=1` | 2026-12-20 |
| https://raw.githubusercontent.com/google-research/harness2/HEAD/README.md | README | Qué es, componentes, instalación, comandos, modos, riesgos, cifras | 2026-12-20 |
| https://raw.githubusercontent.com/google-research/harness2/HEAD/docs/SETUP.md | Setup guide | Requisitos, autenticación, modelos, bridge de Codex | 2026-12-20 |
| https://raw.githubusercontent.com/google-research/harness2/HEAD/docs/EXPERIMENTS.md | Experiment guide | Selección de tareas, seed, acceso web, reanudar, reproducibilidad | 2026-12-20 |
| https://raw.githubusercontent.com/google-research/harness2/HEAD/harness2/core/prompts.py | Prompts del improver | INV/DOM, señales de contraste, selección ciega, reflector | 2026-12-20 |
| https://arxiv.org/abs/2610.14224 | Paper (Xu et al., 2026) | Solo citado desde el README; no leído | — |
