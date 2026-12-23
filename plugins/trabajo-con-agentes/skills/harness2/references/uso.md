# Instalar, correr y juzgar Harness²

Fuente: repo `google-research/harness2` leído el 2026-12-20. Las citas `[archivo:línea]` son rutas de ese repo.

## Requisitos

- Linux, Python 3.12 (el paquete admite `>=3.12,<3.14`) y uv [README.md:83, pyproject.toml:11]. Solo declara POSIX
  [pyproject.toml:15]; no documenta Windows.
- Para benchmarks con modelo: Node.js 20+, Google Cloud CLI, git, curl, unzip y ca-certificates. LAB necesita
  Pandoc y Poppler; WorkBuddy necesita Docker con permiso para `docker info` [docs/SETUP.md:14-25].
- Extras: `render` instala openpyxl y python-pptx; `bridge` instala litellm[proxy], fastapi y google-auth
  [pyproject.toml:23-24].

## Instalar y probar sin credenciales

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e '.[render]'
harness2-demo --output runs/demo --k 2      # editores deterministas, sin modelo
```
[README.md:86-94]. `harness2-demo` acepta `--mode parallel|sequential|both` (por defecto both)
[harness2/cli/demo.py:29-31].

## Modelos y autenticación

- Copiar `.env.example` a `.env` y completar el proyecto de Vertex AI y los IDs de modelo. Autenticarse con
  `gcloud auth application-default login`, con `GOOGLE_APPLICATION_CREDENTIALS` o suplantando una cuenta de
  servicio [README.md:100-104, docs/SETUP.md:34, 63-73]. Las variables del shell ganan sobre `.env`
  [docs/SETUP.md:37].
- Variables (solo nombres): `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `HARNESS2_SOLVER_MODEL`,
  `HARNESS2_JUDGE_MODEL`, `HARNESS2_IMPROVER_MODEL`, `HARNESS2_RUNS_DIR`, `HARNESS2_CODEX_*` y
  `HARNESS2_JUDGE_BASE_URL` / `_API_KEY` [.env.example:8-30]. Nunca se pegan sus valores en código ni en logs.
- El ejecutor y el juez son Gemini en Vertex; el improver puede ser Claude o Gemini en Vertex [docs/SETUP.md:55-56].
- Agentes y jueces no heredan los tokens de la lista SCRUB_ENV (por ejemplo `GITHUB_TOKEN`); el resto del entorno
  pasa, y los helpers locales ven el entorno completo [docs/SETUP.md:41-46]. No es aislamiento: correr con un
  entorno sin credenciales ajenas.
- Codex usa `harness2-bridge`, un proxy LiteLLM local hacia Vertex. En WorkBuddy debe correr con `--host 0.0.0.0`,
  lo que lo expone en todas las interfaces: conviene firewall [docs/SETUP.md:114-140].

## Correr un benchmark

```bash
harness2-setup lab                    # jb | lab | wb ; --substrate oc|cx ; --dry-run
harness2-check --bench lab            # dependencias y credenciales, sin llamar al modelo
harness2 --bench lab --k 1 --mode parallel --only-domains antitrust-competition --max-tasks 1
harness2-judge --bench lab --k 1 --mode parallel
harness2-report --bench lab --k 1 --mode parallel
```
[README.md:114-121, harness2/cli/setup.py:28-36]

- `--k` es el presupuesto de recursión por tarea: R=4k ejecuciones y P=3k sesiones de mejora. Por defecto vale 1
  [harness2/cli/_common.py:117-118]. `--mode` es parallel por defecto [_common.py:34, 112].
- `--substrate cx` usa Codex en vez de OpenCode [README.md:159].
- `--seed` solo baraja el orden de tareas, no el muestreo del modelo [_common.py:120-121, docs/EXPERIMENTS.md:28].
- `--max-tasks` cuenta por dominio, no en total. `--dry-run` imprime la selección sin escribir nada. También existen
  `--split`, `--split-file` y `--workers` [harness2/cli/run_sweep.py:54-71].
- `--subset office|web|code` es solo para WorkBuddy y va en todos los comandos tras el setup [README.md:135-136].
- Juez y reporte deben usar el mismo benchmark, ejecutor, subset, `--k`, `--mode` y seed que la corrida
  [README.md:125-126]. `harness2-judge --bases` puntúa las bases; `harness2-report --k 1,2,3` acepta varias escalas
  [harness2/cli/judge.py:26-30, harness2/cli/report.py:64].
- Hay scripts que encadenan todo: `scripts/run_lab.sh`, `run_jobbench.sh` y `run_workbuddy.sh`
  [docs/EXPERIMENTS.md:54-62].

| Benchmark | Tareas | Setup |
|---|---|---|
| JobBench | trabajo profesional | `harness2-setup jb` |
| LAB | trabajo legal (1.143 tareas en total) | `harness2-setup lab` |
| WorkBuddy-Bench | oficina, web y código | `harness2-setup wb` |

[README.md:129-133, docs/EXPERIMENTS.md:46-48]

## Resultados y reanudar

- Todo queda en `runs/lab/`, `runs/jb/` o `runs/wb/<subset>/`: resúmenes, entregables, harnesses adoptados, notas de
  reflexión y evaluaciones [docs/EXPERIMENTS.md:113-115].
- Para reanudar se repite el mismo comando. Una evaluación fallida queda sin puntuar; no cuenta como cero. Al
  cambiar modelos o tareas conviene un `HARNESS2_RUNS_DIR` nuevo [docs/EXPERIMENTS.md:117-119]. La configuración
  guardada impide reanudar con parámetros incompatibles [docs/EXPERIMENTS.md:68].

## Riesgos (leer antes de correr)

- **Costo**: las corridas con modelo cuestan dinero. Empezar con pocas tareas [README.md:112].
- **Red y sandbox**: la red del ejecutor no tiene restricciones y Codex corre sin sandbox [README.md:168-169]. El repo
  pide restringir a nivel de red (firewall de salida o política DNS) [docs/EXPERIMENTS.md:106-109]. Correrlo en una
  VM o un contenedor desechable es recomendación propia (inferencia).
- **Fuga de rúbricas**: JobBench publica sus `RUBRICS.json` en Hugging Face, y en una validación un rollout de Codex
  descargó la suya sin que se le pidiera [docs/EXPERIMENTS.md:95-98]. Bloquear huggingface.co, hf.co, *.hf.co,
  github.com y raw.githubusercontent.com a nivel de red, no con un ajuste de la herramienta, e informar las
  restricciones junto a los resultados [docs/EXPERIMENTS.md:100-109].
- **Reproducibilidad**: mantener fijos tareas, ejecutor, improver, juez y acceso web al comparar
  [docs/EXPERIMENTS.md:66-67]. La revisión del dataset de JobBench no está fijada: queda en
  `.harness2-download.json` y hay que informarla [docs/EXPERIMENTS.md:70-73].
- **Licencias**: Harness² es Apache 2.0. `third_party/` conserva las de origen: lab_runner y opencode son MIT, y
  wb_runner (Tencent) tiene licencia propia que excluye su uso en la Unión Europea [LICENSE, third_party/*/LICENSE].
- No es un producto con soporte oficial de Google [README.md:208].
