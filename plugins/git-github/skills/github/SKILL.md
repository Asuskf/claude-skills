---
name: github
description: Especialista en GitHub para repos de infraestructura y sus repos vecinos. Úsala antes del primer push y al configurar o revisar el repo en GitHub - rama por defecto, squash, rulesets, checks obligatorios, CODEOWNERS, firma de commits, plantilla de PR, entornos con revisores, seguridad de GitHub Actions (permissions, acciones por SHA, pull_request_target), OIDC hacia AWS (trust policy, sub inmutable), Dependabot, dependency review, secret scanning, push protection, CodeQL o SARIF, SECURITY.md y plan de GitHub. Frases - "sube el repo a GitHub", "master o main", "protege main", "crea el ruleset", "exige el check de CodeBuild", "quién puede empujar al repo", "CODEOWNERS", "firma los commits", "workflow de Actions", "OIDC con AWS", "Not authorized to perform sts:AssumeRoleWithWebIdentity", "aprobación para prod en repo privado", "dependabot.yml", "push protection", "CodeQL", "SARIF de trivy", "SECURITY.md", "qué plan de GitHub". CodeBuild va en aws-codebuild.
---

# GitHub

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/github.md`, léelo antes de aplicar esta skill: ahí están cómo
lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Índice. Prácticas de docs.github.com (leídas el 2026-11-21, revalidadas el 2026-11-28). Cuándo leer cada reference:
- [repos-pr.md](references/repos-pr.md) (A): antes del primer push, al crear rulesets, CODEOWNERS, firma o entornos.
- [actions.md](references/actions.md) (B): al escribir un workflow o una trust policy de OIDC.
- [seguridad-codigo.md](references/seguridad-codigo.md) (C): Dependabot, secret scanning, code scanning, SECURITY.md
  y qué se paga.
- [fuentes.md](references/fuentes.md): todas las URLs; [practicas.md](references/practicas.md): cómo se citan (A4, B12, C17).

Skills vecinas (enlaza, no copies): `aws-codebuild` (proyectos, webhooks, buildspecs, `source_version`, CodePipeline);
`conventional-commits` (mensaje del squash y prefijo de Dependabot); `aws-iam-kms-secrets` (el rol IAM que confía en
OIDC); `terraform-aws` y `terraform-core` (plan guardado, tflint, escáneres).

## Antes de decidir

- **CI:** si el CI corre en otro servicio (p. ej. CodeBuild), GitHub aporta el código, los PR, los rulesets que exigen
  sus checks y la conexión. Si el plan por cuenta corre en CodeBuild, el rol se asume entre cuentas con
  `sts:AssumeRole` y no hace falta OIDC de GitHub; OIDC y entornos de GitHub (B, A30-A35) son entonces la alternativa.
- **Flujo:** GitHub flow con PR a `main` y squash como único método. El título del PR es el commit
  (`conventional-commits`). Una tarea = un PR.
- **Apply desde CI:** si el equipo exige que el apply contra cuentas reales lo haga una persona, un apply por CI
  necesita antes una decisión explícita.
- **Repo que alimenta un despliegue:** si otro pipeline clona este repo sin fijar `source_version`, quien empuje a la
  rama por defecto cambia lo que se despliega: ruleset y CODEOWNERS sobre esas rutas.

## Buenas prácticas (resumen; detalle y fuente en references/)

### Repositorio, ramas y PR (A)
1. **Squash como único método de merge.** El mensaje de merge es el título y la descripción del PR. (A4, A5)
2. **Rulesets antes que protección clásica en `main`:**
   - exigir PR con al menos 1 aprobación, descartar aprobaciones obsoletas y exigir aprobación del último push;
   - exigir revisión de CODEOWNERS y checks obligatorios en modo estricto, atados a la app que los publica;
   - historial lineal, y bloquear force push y borrado;
   - bypass solo "For pull requests only". (A8-A13)
3. **Un ruleset de push que bloquee** `**/*.tfstate`, `**/*.tfplan`, `**/.env` y `**/*.pem` en "Restrict file paths"
   (`*` no cruza `/`). Probarlo con un archivo en la raíz y otro en una subcarpeta. El `.gitignore` no frena un
   `git add -f`. (A15)
4. **`.github/CODEOWNERS`** sobre el código de infraestructura, el CI, los scripts, los hooks del agente, los servicios
   y `/.github/`. Gana el último patrón que coincide, y los dueños necesitan permiso de escritura. (A17-A20)
5. **Firma SSH de commits.** Exigir firma solo junto con squash o merge hechos desde la web; el rebase de GitHub no
   firma. (A21-A22)
6. **Plantilla de PR** con la definición de "hecho" del repo: la tarea, la salida de la verificación, y si registra
   una decisión. (A26)
7. **Entornos `dev`, `staging` y `prod`:** cada uno con su cuenta, ramas permitidas solo `main`, y revisores con
   "prevent self-review" en staging y prod. Crearlos antes del primer workflow: si un workflow nombra uno que no existe,
   GitHub lo crea sin reglas. (A30-A34)
8. **Repos privados y en una organización,** con forks de repos privados desactivados y borrado automático de las
   ramas fusionadas. (A36-A40)

### GitHub Actions y OIDC (B)
9. **`permissions:` explícito en cada workflow**, con `contents: read` de base, y el token por defecto del repo en
   solo lectura. `id-token: write` va solo en el job que habla con AWS. (B1-B3)
10. **Cada acción fijada por SHA completo**, con la versión en un comentario. Exigirlo en la configuración de Actions,
    mantenerlo con Dependabot `github-actions`, y poner `.github/workflows` en CODEOWNERS. (B5-B9)
11. **Nunca `${{ github.event.* }}` dentro de `run:`;** el valor pasa por `env:`. Evitar `pull_request_target`. Un PR
    desde un fork no recibe secretos. (B10-B12)
12. **Sin secretos de AWS en GitHub.** OIDC con un proveedor IAM por cuenta. La trust policy exige `aud` y `sub` con
    `StringEquals`:
    - el rol `terraform-apply` confía solo en `...:environment:<entorno>`;
    - el rol `terraform-plan` confía solo en `pull_request` y en `ref:refs/heads/main`. (B15-B21)
13. **`sub` inmutable** (`repo:ORG@<id>/REPO@<id>:...`) en los repos creados, renombrados o transferidos desde el
    2026-07-15. Un repo que se crea o se mueve a una organización ahora cae ahí. Una trust policy escrita solo con el
    nombre del repo no coincide. (B22)
14. **`concurrency` por entorno en los jobs de apply**, sin `cancel-in-progress`. (B28)
15. **Artifact attestations** para lo que se promueve (zips de funciones, imágenes de contenedor); en repos privados o
    internos, solo con Enterprise Cloud. (B30)

### Seguridad del código (C)
16. **Dependency graph, Dependabot alerts y security updates** en todos los repos (gratis en todos los planes), con
    los lock files commiteados. (C1-C3)
17. **`.github/dependabot.yml`:**
    - un bloque por ecosistema: `terraform`, `npm`, `uv`, `github-actions` y `docker`, según lo que haya;
    - `groups` y `cooldown`;
    - prefijo de commit compatible con Conventional Commits.

    Terraform tiene version updates, pero no security updates. (C4-C8)
18. **`dependency-review-action` como check obligatorio** con `fail-on-severity`; nunca `warn-only`. En repos privados
    exige Code Security. (C13-C14)
19. **Push protection a nivel de repo**, no solo la del usuario, y con los patrones genéricos (claves privadas,
    cadenas de PostgreSQL). Ante una alerta, primero se rota la credencial. (C15-C21)
20. **Code scanning:**
    - CodeQL para `python`, `javascript-typescript` y `actions`;
    - Terraform por SARIF de trivy o checkov con `upload-sarif`, un `category` por herramienta;
    - `security-events: write` solo en ese job. (C23-C28)
21. **`SECURITY.md`** con el canal para reportar, en `.github/`, la raíz o `docs/`. Uno por defecto para toda la
    organización sale de un repo público `.github` y vale también en los privados. El reporte privado de
    vulnerabilidades solo existe en repos públicos. (C29-C31)

## Cuotas, límites y costos que importan aquí

- **Entornos en repos privados** (B27, confirmado el 2026-11-28):
  - revisores obligatorios y wait timer: solo GitHub Enterprise Cloud ("deployment protection rules" en la página
    de planes); Free, Pro y Team solo en públicos;
  - ramas de despliegue: Pro y Team; secretos de entorno: Pro, Team o Enterprise.
  - Con CodeBuild como CI, la aprobación de prod es CodePipeline o el apply humano (`aws-codebuild`).
- **Rulesets de repo:** públicos en Free; públicos y privados en Pro, Team y Enterprise Cloud. Los de organización, en
  Team y Enterprise. Los de push, desde Team y solo en repos privados o internos. (A8, A15)
- **Secret scanning, code scanning y dependency review en repos privados:** se compran aparte (Secret Protection y Code Security), desde
  Team. Se cobra por committer activo; el precio no está en docs.github.com: **POR VERIFICAR**. (C)
- **Límites de Actions:**
  - secretos: 100 por repo, 100 por entorno y 1 000 por organización;
  - `GITHUB_TOKEN`: dura lo que el job, hasta 6 h en runners de GitHub. (B4, B16)
- **Revisores por entorno:** hasta 6. **Wait timer:** de 1 a 43 200 minutos. (A31, A33)
- **Dependabot:** declara Terraform `>= 0.13, <= 1.15.x` (releído el 2026-11-28): con una versión más nueva, probarlo
  antes de confiar. Para Terraform no hay security updates ni mención del `.terraform.lock.hcl`. Por defecto abre 5 PR
  por ecosistema. (C3, C5, C9)

## Antipatrones

| No hagas | En su lugar |
|---|---|
| Publicar el repo antes de crear rulesets, CODEOWNERS y push protection | Configurarlos al crear el repo vacío y empujar después |
| Renombrar `master` a `main` con el ruleset ya activo | Decidir `main` antes del primer push (`git branch -m master main`) |
| Acción fijada por tag (`@v4`): un tag se mueve | SHA completo con `# vX.Y.Z` en la misma línea; Dependabot actualiza los dos |
| Trust policy de OIDC sin `sub`, o con `StringLike repo:org/repo:*` en apply | `StringEquals` en `aud` y `sub` exacto (entorno o rama) |
| `pull_request_target` con checkout del código del PR | `pull_request` sin secretos; si hace falta privilegio, `workflow_run` tratando el artefacto como no confiable |
| Rol de plan que lee el estado y corre código de cualquier PR | Plan solo para actores de confianza y sin forks |
| CODEOWNERS sin "require review from code owners" | Activar la regla en el ruleset; sin ella solo pide revisión |
| Check de CodeBuild visible en el PR pero no exigido | Exigirlo en el ruleset atado a su app |
| Confiar en el enmascarado de secretos en los logs | No imprimir secretos; registrar derivados con `::add-mask::` |
| `wait timer` como control de aprobación | Revisor obligatorio con prevent self-review, o el apply humano |

## Checklist de revisión

- [ ] `git branch --show-current` da `main` antes del primer push (y coincide con el filtro de rama de los webhooks
      de CI).
- [ ] El ruleset de `main` cumple el punto 2; el ruleset de push cumple el punto 3; squash es el único método.
- [ ] `.github/CODEOWNERS` cubre lo que despliega o da permisos y `/.github/`, y el ruleset exige la revisión de code
      owners.
- [ ] Los checks del CI figuran como obligatorios en el ruleset de su repo, atados a su app.
- [ ] `grep -rn "github.event" .github/workflows` no da nada dentro de `run:`; cada `uses:` lleva un SHA de 40
      caracteres; cada workflow tiene `permissions:`; no hay `pull_request_target`.
- [ ] Cada rol OIDC exige `aud = sts.amazonaws.com` y `sub` exacto con el formato inmutable. No hay claves de AWS en
      los secretos.
- [ ] Si hay entornos de GitHub: ramas permitidas = `main`, revisores y prevent self-review, y el plan lo permite
      (privado = Enterprise Cloud); si no, gate externo decidido.
- [ ] `dependabot.yml` cubre los ecosistemas reales, con grupos y cooldown.
- [ ] Están activos push protection a nivel de repo, dependency review obligatorio y code scanning (CodeQL + SARIF de
      Terraform).
- [ ] Están decididos la visibilidad y el plan de GitHub, y registrados como decisión.

## Pruebas sin publicar

GitHub no tiene emulador local. Lo que se puede probar sin publicar:
- la sintaxis de los workflows, con `actionlint`;
- el `.github/dependabot.yml` contra la referencia de opciones;
- las trust policies de OIDC: se escriben en Terraform y se validan con `terraform plan`; la condición de `sub` solo
  se prueba de verdad contra una cuenta real.
