# Área B: seguridad de GitHub Actions y OIDC hacia AWS

Referencia de la skill `github`. Leída el 2026-11-21 en docs.github.com (en inglés: varias páginas en `/es` aún no
tienen la versión nueva) y en github.com/aws-actions. Lo de CodeBuild (proyectos, webhooks, runner alojado en
CodeBuild) vive en `aws-codebuild`; aquí no se repite.

Patrón de referencia para Terraform: dos roles por cuenta, `terraform-plan` y `terraform-apply`, asumidos por OIDC.

## 1. Prácticas

### Token y permisos
1. **`permissions` explícito en cada workflow, con `contents: read` como base.** Al nombrar un scope, los demás quedan
   en `none`. Los permisos de escritura van en el job que los usa, no arriba. Un token filtrado hace menos daño.
   (fuente: https://docs.github.com/en/actions/reference/security/secure-use,
   https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
2. **Default del repo en "restringido" (solo lectura)** y "Allow GitHub Actions to create and approve pull requests"
   apagado. En repos de una organización se heredan de la org: revisar ahí también.
   (fuente: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
3. **`id-token: write` solo en el job que habla con AWS.** Solo permite pedir el JWT de OIDC; no da escritura en el
   repo. Sin él, `configure-aws-credentials` no obtiene token.
   (fuente: https://docs.github.com/en/actions/reference/security/oidc)
4. **`GITHUB_TOKEN` vive lo que el job** (hasta 6 h en runners de GitHub). Un push hecho con él no dispara otro
   workflow, salvo `workflow_dispatch` y `repository_dispatch`.
   (fuente: https://docs.github.com/en/actions/concepts/security/github_token)

### Cadena de suministro de las acciones
5. **Fijar cada acción por SHA completo**, con la versión en un comentario (`@<sha> # v6.3.0`). Un tag se puede mover
   si roban el repo del autor. Verificar que el SHA sea del repo original, no de un fork.
   (fuente: https://docs.github.com/en/actions/reference/security/secure-use)
6. **Exigirlo por política**: en la configuración de Actions, "require actions to be pinned to a full-length commit
   SHA" y lista de acciones permitidas (GitHub + `aws-actions/*` + las que se aprueben). Los reusable workflows aún
   se aceptan por tag con esa política: fijarlos por SHA a mano.
   (fuente: managing-github-actions-settings-for-a-repository, arriba)
7. **Alternativa nueva: lockfile de dependencias** `.github/workflows/actions.lock`, generado con `gh actions-lock`.
   Fija también las acciones transitivas y en runtime comprueba que el commit siga alcanzable desde su tag. No cubre
   reusable workflows. Estado (preview o GA) y planes: POR VERIFICAR.
   (fuente: https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)
8. **Dependabot para `github-actions`**: `.github/dependabot.yml` con `package-ecosystem: "github-actions"`,
   `directory: "/"` y `schedule`. Las alertas de vulnerabilidad **no** se generan para acciones fijadas por SHA.
   Dependabot actualiza el SHA y el comentario de versión si está en la misma línea.
   `cooldown.default-days` sí aplica a Actions; límite por defecto, 5 PR abiertos.
   (fuente: https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot,
   https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
9. **`.github/workflows` en CODEOWNERS**: cambiar un workflow exige revisión de un dueño. El workflow es el que decide
   qué rol de AWS se asume. (fuente: secure-use, arriba)

### Inyección y disparadores privilegiados
10. **Nunca `${{ github.event.* }}` dentro de `run:`.** La expresión se pega en el script antes de ejecutarse: un
    título de PR o un nombre de rama puede inyectar comandos. Pasarlo por `env:` y usar `"$VAR"` entre comillas.
    (fuente: secure-use, arriba)
11. **Evitar `pull_request_target`.** Corre en el contexto de la rama por defecto del repo base, con secretos y token de escritura, y
    comparte caché con main. Hacer checkout del head del PR ahí equivale a regalar el repo. Para separar privilegios,
    `workflow_run` es mejor, pero tratando sus artefactos como entrada no confiable (validar, extraer fuera del
    workspace). (fuente: secure-use; https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
12. **PR desde forks**: con `pull_request` no reciben secretos (salvo `GITHUB_TOKEN`, en solo lectura). En repos
    privados hay opciones para mandarles token de escritura o secretos: dejarlas apagadas. En públicos, aprobación
    para contribuidores externos; antes de aprobar, mirar cambios en `.github/workflows/`.
    (fuente: events-that-trigger-workflows; managing-github-actions-settings; https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)
13. **Si un check obligatorio sale de Actions y se usa merge queue**, el workflow necesita `merge_group` o el merge
    nunca llega. (fuente: events-that-trigger-workflows)

### Runners
14. **Runners de GitHub (efímeros) por defecto.** Un runner autoalojado no es efímero: código de un PR puede quedar
    residente y leer secretos o el metadata de la nube. Casi nunca en repos públicos. Si hace falta, JIT efímeros,
    grupos de runners restringidos y nada sensible en la máquina. La aprobación de un entorno no aísla un runner
    autoalojado. (fuente: secure-use; https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments)
    El runner alojado en CodeBuild es el caso de `aws-codebuild`.

### Secretos
15. **Con OIDC no hace falta ningún secreto de AWS en GitHub.** El ARN del rol y la región no son secretos: van en
    variables (`vars`) del entorno. (fuente: https://docs.github.com/en/actions/concepts/security/openid-connect)
16. **Niveles y precedencia**: entorno > repositorio > organización. Límites: 100 por repo, 100 por entorno, 1 000
    por org, 48 KB cada uno. Los de entorno se leen al arrancar el job que lo referencia y solo tras la aprobación.
    (fuente: https://docs.github.com/en/actions/reference/security/secrets)
17. **Un secreto se usa solo si el workflow lo nombra.** Cualquiera con escritura en el repo puede leerlos todos
    (le basta con escribir un workflow): mínimo privilegio en lo que guardan.
    (fuente: https://docs.github.com/en/actions/concepts/security/secrets; secure-use)
18. **El enmascarado no es garantía.** Solo enmascara secretos usados en ese job y por coincidencia exacta. No guardar
    JSON como un solo secreto; registrar los derivados (base64, JWT firmado) con `::add-mask::`. Si uno sale en un log:
    borrar el log y rotar. (fuente: secure-use; secrets reference)

### OIDC hacia AWS
19. **Un proveedor IAM OIDC por cuenta** (`https://token.actions.githubusercontent.com`, audiencia
    `sts.amazonaws.com`). Ya no hace falta thumbprint; si se pone, se ignora.
    (fuente: https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws,
    https://github.com/aws-actions/configure-aws-credentials)
20. **Toda trust policy exige `aud` y `sub`** con `StringEquals`. Sin condición de `sub`, cualquier repo de GitHub
    puede asumir el rol. `StringLike` con `repo:org/repo:*` deja entrar cualquier rama, PR o entorno: no para apply.
    No usar `ForAllValues:` en un `Allow`. (fuente: oidc-in-aws; configure-aws-credentials)
21. **Formatos de `sub`** (si el job declara `environment`, gana el entorno):
    - entorno: `repo:ORG/REPO:environment:prod`
    - PR: `repo:ORG/REPO:pull_request` (no dice qué rama ni qué autor)
    - rama: `repo:ORG/REPO:ref:refs/heads/main` · tag: `...:ref:refs/tags/v1`
    (fuente: https://docs.github.com/en/actions/reference/security/oidc)
22. **`sub` inmutable**: repos creados desde el 15-07-2026 emiten `repo:ORG@<org_id>/REPO@<repo_id>:...`. Una trust
    policy con solo el nombre falla. Sobrevive a renombres y evita que otro tome el nombre. (fuente: oidc reference;
    configure-aws-credentials)
23. **Plantilla de `sub` personalizable** por API (`PUT /repos/{owner}/{repo}/actions/oidc/customization/sub`,
    `include_claim_keys`), p. ej. `["repo","context","job_workflow_ref"]` para exigir además un reusable workflow
    concreto. Crear la condición en AWS **antes** de cambiar la plantilla. AWS no admite claims propios en la trust
    policy fuera de `sub`/`aud` (y `amr`, POR VERIFICAR en la doc de IAM). (fuente: oidc reference; oidc-in-aws)
24. **`aws-actions/configure-aws-credentials`** fijado por SHA (v6 al 2026-11-21) con `role-to-assume`, `aws-region`,
    `role-session-name` con el run id para trazar en CloudTrail, `role-duration-seconds` corto (900-3600; por defecto
    3600). `output-credentials` en false. (fuente: configure-aws-credentials)
25. **Dependabot y OIDC**: en jobs de Dependabot `event_name` es `dynamic`; filtrar por ese claim solo si el
    proveedor lo admite. **POR VERIFICAR** si AWS lo admite y qué `sub` emite Dependabot: la doc no lo dice. En roles
    sensibles, exigir un `environment` en el `sub`. (fuente: oidc reference; oidc-in-aws; ver 23)

### Entornos, concurrencia y reusable workflows
26. **Un entorno de GitHub por cuenta** (`dev`, `staging`, `prod`) con: ramas de despliegue = solo `main`, revisores
    obligatorios (hasta 6, basta 1), "prevent self-review", y sin bypass de admins. Sus secretos y variables solo
    llegan al job tras la aprobación. (fuente: deployments-and-environments)
27. **Plan de GitHub**: en repos **privados**, revisores obligatorios y wait timer **no** están en Free, Pro ni Team
    (la página los limita a públicos); ramas de despliegue y variables sí, desde Pro/Team. Para revisores en privado:
    Enterprise Cloud. (fuente: deployments-and-environments)
28. **`concurrency` por entorno en los jobs de apply**, sin `cancel-in-progress` (cancelar un apply a mitad deja el
    lock del estado y recursos a medias). Para PR: `group: ${{ github.workflow }}-${{ github.head_ref || github.run_id }}`
    con `cancel-in-progress: true`. Solo queda un run pendiente por grupo; `queue: max` los encola (hasta 100) y no se
    combina con `cancel-in-progress`. (fuente: https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency,
    workflow-syntax)
29. **Reusable workflows**: llamarlos por `owner/repo/.github/workflows/x.yml@<sha>`. Los permisos solo se mantienen
    o bajan en la cadena (máx. 10 niveles). Pasar secretos por nombre, no `secrets: inherit`. El `environment` lo
    declara el job del reusable, no el llamador. Un secreto no pasado vale "" salvo `required: true`.
    (fuente: https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows, workflow-syntax)
30. **Artifact attestations** para lo que se promueve (zip de una función, imagen de contenedor): `actions/attest` con
    `id-token: write`, `attestations: write`, `contents: read` (+ `packages: write` en imágenes). Se verifican con
    `gh attestation verify <archivo> -R ORG/REPO`. Solas dan SLSA Build L2; con un reusable workflow de build, L3. En
    privados usan la instancia Sigstore de GitHub, sin log público. En repos privados o internos, solo con
    Enterprise Cloud.
    (fuente: https://docs.github.com/en/actions/concepts/security/artifact-attestations,
    https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)

### Límites y costo
31. Job: 6 h máx. en runners de GitHub; run: 35 días (incluye esperas de aprobación); una aprobación pendiente expira a
    los 30 días (runs de forks). Jobs concurrentes: Free 20, Pro 40, Team 60. `GITHUB_TOKEN`: 1 000 llamadas/h por
    repo. Caché 10 GB por repo; artefactos 500 MB (Free) a 2 GB (Team). (fuente: https://docs.github.com/en/actions/reference/limits)
32. Costo en privados: crédito incluido Free 12 USD, Pro/Team 18 USD al mes. Linux 2 núcleos 0,006 USD/min, arm64
    0,005; Windows ~1,7x, macOS ~10x. Públicos con runners estándar: gratis. Autoalojados: sin cargo por minuto. Sin
    medio de pago, se corta al agotar el crédito. Un `terraform plan` de 3 cuentas por PR cabe holgado en el crédito
    (estimación, POR VERIFICAR con el uso real). (fuente: https://docs.github.com/en/billing/concepts/product-billing/github-actions)

## 2. Trampas y errores frecuentes
- Trust policy con `ref:refs/heads/main` en un job que declara `environment: prod`: el `sub` es el del entorno y STS
  responde `Not authorized to perform sts:AssumeRoleWithWebIdentity`.
- Repo nuevo (después del 15-07-2026) con trust policy por nombre: falla por el `sub` inmutable.
- `StringLike` `repo:org/*` o `repo:org/repo:*` en el rol de apply: cualquier rama o PR aplica.
- `sub = ...:pull_request` no distingue el PR de un fork del de un miembro: el rol de plan no puede tener nada que un
  extraño no deba ver. Los forks no reciben `id-token: write` (escritura no se concede a forks; POR VERIFICAR para
  `id-token` en concreto).
- `terraform plan` **ejecuta código**: proveedores, `data "external"`, módulos remotos. Un PR que cambia el HCL corre
  con el rol `terraform-plan`. Y el estado guarda valores sensibles: quien lee el estado lee esos valores.
- `permissions: write-all` o sin `permissions` en un repo de una org con default permisivo.
- Acción fijada por tag (`@v6`) o por SHA de un fork. Dependabot no avisa de vulnerabilidades en las fijadas por SHA.
- `secrets: inherit` hacia un reusable workflow: le pasa todo.
- `cancel-in-progress: true` en el job de apply.
- `echo ${{ secrets.X }}` o pasar secretos por línea de comandos (visibles en `ps` en un runner compartido).
- Confiar en que la aprobación del entorno protege si el runner es autoalojado.
- Esperar revisores obligatorios en un repo privado con plan Team: la opción no aparece.

## 3. Diseño de referencia

Proveedor OIDC por cuenta; `terraform-plan` con `sub = repo:ORG@id/REPO@id:pull_request` + `ref:refs/heads/main`
(drift), solo lectura + lectura del estado; `terraform-apply` con `sub = ...:environment:<cuenta>` y `StringEquals`;
entornos `dev`/`staging`/`prod` con rama `main` y revisores en `prod`. El rol de plan lee el estado (con secretos) y
corre código del PR: limitar quién abre PR (sin forks o sin plan para forks) y que el plan solo use proveedores del
lock file. Al crear `.github/`: `permissions` mínimos, acciones por SHA, `dependabot.yml` con `github-actions`,
CODEOWNERS de `.github/workflows`, concurrency por entorno. Un buildspec o workflow que vive en el repo de
infraestructura y no en el repo del PR sigue el mismo principio que no usar `pull_request_target` con código del PR.

## 4. Fuentes
| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.github.com/en/actions/reference/security/secure-use | Secure use reference | permisos, SHA, inyección, pull_request_target, runners, secretos, Dependabot, CODEOWNERS | 2026-11-21 |
| https://docs.github.com/en/actions/concepts/security/openid-connect | OpenID Connect | flujo OIDC, claims, sub inmutable | 2026-11-21 |
| https://docs.github.com/en/actions/reference/security/oidc | OpenID Connect reference | formatos de sub, plantilla, job_workflow_ref, id-token, Dependabot | 2026-11-21 |
| https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws | Configuring OpenID Connect in Amazon Web Services | proveedor, aud, condiciones, StringEquals/Like | 2026-11-21 |
| https://github.com/aws-actions/configure-aws-credentials | aws-actions/configure-aws-credentials (README) | entradas, duración, thumbprint, ForAllValues, v6 | 2026-11-21 |
| https://docs.github.com/en/actions/concepts/security/secrets | Secrets | niveles, uso explícito, enmascarado | 2026-11-21 |
| https://docs.github.com/en/actions/reference/security/secrets | Secrets reference | precedencia, límites, nombres | 2026-11-21 |
| https://docs.github.com/en/actions/concepts/security/github_token | GITHUB_TOKEN | vida, eventos que no disparan | 2026-11-21 |
| https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax | Workflow syntax for GitHub Actions | permissions, concurrency, workflow_call.secrets | 2026-11-21 |
| https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows | Events that trigger workflows | pull_request, pull_request_target, workflow_run, merge_group | 2026-11-21 |
| https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments | Deployments and environments | reglas de protección, planes | 2026-11-21 |
| https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency | Concurrency | semántica de grupos | 2026-11-21 |
| https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency | Control the concurrency of workflows and jobs | patrones de grupo, queue | 2026-11-21 |
| https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows | Reuse workflows | llamada por SHA, secretos, niveles | 2026-11-21 |
| https://docs.github.com/en/actions/concepts/security/artifact-attestations | Artifact attestations | SLSA, Sigstore, verificación | 2026-11-21 |
| https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations | Using artifact attestations to establish provenance for builds | actions/attest, permisos, imágenes | 2026-11-21 |
| https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles | Workflow dependency lockfiles | actions.lock | 2026-11-21 |
| https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository | Managing GitHub Actions settings for a repository | política de acciones, SHA obligatorio, forks, default del token | 2026-11-21 |
| https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks | Approving workflow runs from forks | qué revisar, 30 días | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot | Keeping your actions up to date with Dependabot | dependabot.yml | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference | Dependabot options reference | cooldown, groups, límite de PR | 2026-11-21 |
| https://docs.github.com/en/code-security/tutorials/implement-supply-chain-best-practices/securing-builds | Best practices for securing your build system | runners efímeros, firma, OIDC | 2026-11-21 |
| https://docs.github.com/en/actions/reference/limits | Actions limits | tiempos, concurrencia, caché | 2026-11-21 |
| https://docs.github.com/en/billing/concepts/product-billing/github-actions | GitHub Actions billing | crédito incluido, tarifas | 2026-11-21 |
