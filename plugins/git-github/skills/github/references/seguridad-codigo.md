# GitHub: seguridad del código (área C)

Dependabot, dependency graph y dependency review, secret scanning y push protection, code scanning (CodeQL y SARIF de
terceros), SECURITY.md, reporte privado y security advisories, y qué es gratis. Leído en docs.github.com (/en) y
github.com/actions el 2026-11-21. Lo de CodeBuild (gitleaks, `npm audit` en un buildspec) vive en
`aws-codebuild`; aquí solo se cruza. Copilot queda fuera de alcance.

**Dato que decide casi todo: la visibilidad del repo.** En repos públicos, code scanning, secret scanning, push
protection y dependency review son gratis. En repos privados de una organización hacen falta las licencias de pago.
Si no está decidida la visibilidad de cada repo: pregúntala antes de proponer nada.

## 1. Prácticas

### Dependabot y dependency graph

1. **Activar dependency graph y Dependabot alerts en todos los repos.** Son gratis en todos los planes, también en
   privados. Las alertas salen del GitHub Advisory Database y solo de avisos revisados por GitHub. Sin graph no hay
   alertas ni security updates. (fuente: https://docs.github.com/en/code-security/getting-started/github-security-features,
   https://docs.github.com/en/code-security/dependabot/dependabot-alerts/about-dependabot-alerts)
2. **Activar Dependabot security updates.** Abre un PR con la versión mínima que corrige la alerta. Requiere graph y
   alertas. Solo actúa sobre dependencias declaradas en un manifiesto o lock file. También corrige acciones de
   GitHub Actions vulnerables. Límite fijo: 10 PR abiertos de seguridad.
   (fuente: https://docs.github.com/en/code-security/dependabot/dependabot-security-updates/about-dependabot-security-updates,
   https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
3. **Commitear los lock files.** Con el lock file Dependabot ve dependencias directas e indirectas. npm usa
   `package-lock.json`; Terraform, `.terraform.lock.hcl`; Python con uv, `uv.lock`. Sin lock, las transitivas no se
   ven. (fuente: https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/dependency-graph-supported-package-ecosystems)
4. **`.github/dependabot.yml` con un bloque `updates` por ecosistema y directorio.** Claves obligatorias: `version: 2`,
   `package-ecosystem`, `directory` o `directories`, `schedule.interval`. Valores YAML: `terraform`, `npm`, `pip`,
   `uv`, `github-actions`, `docker`, `docker-compose`. Para Actions, `directory: "/"`. `directories` admite globs; dos
   bloques del mismo ecosistema no pueden solapar directorios.
   (fuente: https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference)
5. **Saber qué cubre cada ecosistema.** Terraform: version updates sí, **security updates no**; soporta módulos del
   Registry o de Git público y proveedores. Docker y docker-compose: version updates sí, security updates no. npm, pip, uv y github-actions: ambos.
   (fuente: https://docs.github.com/en/code-security/dependabot/ecosystems-supported-by-dependabot/supported-ecosystems-and-repositories)
6. **Agrupar para no ahogarse en PR.** `groups` con `patterns`, `exclude-patterns`, `dependency-type`
   (`production`/`development`, solo npm, pip y otros), `update-types` (`patch`, `minor`, `major`) y `applies-to`
   (`version-updates` por defecto, o `security-updates`). Nunca agrupa entre ecosistemas ni mezcla versión con
   seguridad. Una dependencia va al primer grupo que la cumpla. Ejemplo propuesto: grupo `aws` con `hashicorp/*` en
   Terraform; grupo `actions` con todo en github-actions.
   (fuente: dependabot-options-reference, about-dependabot-security-updates)
7. **Usar `cooldown`: esperar antes de adoptar una versión recién publicada.** Reduce el riesgo de un paquete
   comprometido publicado hace horas. Por defecto ya espera 3 días en version updates; no aplica a security updates.
   Claves: `default-days`, `semver-major-days`, `semver-minor-days`, `semver-patch-days`, `include`, `exclude`.
   Terraform, Docker y GitHub Actions solo admiten `default-days`. Propuesta: `default-days: 7`.
   (fuente: dependabot-options-reference, https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates)
8. **Prefijo de commit compatible con Conventional Commits.** `commit-message.prefix` (hasta 50 caracteres) e
   `include: scope` (agrega `deps` o `deps-dev`). El mensaje también es el título del PR. Ver la skill
   `conventional-commits`. (fuente: dependabot-options-reference)
9. **Dejar los límites por defecto salvo motivo.** `open-pull-requests-limit` = 5 por ecosistema; `0` apaga las
   version updates. Si nadie atiende los PR, Dependabot se pausa solo y avisa.
   (fuente: dependabot-options-reference, about-dependabot-version-updates)
10. **Acciones fijadas por SHA con comentario de versión en la misma línea.** Dependabot actualiza el SHA y también el
    comentario. Si el SHA no tiene tag, salta al último commit, no a la última release. Ojo: las **alertas** de
    Actions solo salen para referencias con versión semántica, no para SHA.
    (fuente: supported-ecosystems-and-repositories, about-dependabot-alerts, dependency-graph-supported-package-ecosystems)
11. **No usar `insecure-external-code-execution: allow`.** Deja que Dependabot ejecute código del manifiesto (pip,
    bundler, mix) y puede exponer credenciales. (fuente: dependabot-options-reference)
12. **Workflows disparados por Dependabot no leen los secretos de Actions.** Usan el almacén "Dependabot secrets".
    Para auto-merge, filtrar por `github.event.pull_request.user.login == 'dependabot[bot]'`, solo
    `version-update:semver-patch` y con checks obligatorios en la rama. `dependabot/fetch-metadata` es de terceros:
    fijarlo por SHA. (fuente: https://docs.github.com/en/code-security/dependabot/working-with-dependabot/automating-dependabot-with-github-actions)

### Dependency review

13. **`actions/dependency-review-action` como check obligatorio en PR.** Muestra qué dependencias entran, salen o
    cambian (también transitivas del lock) y falla si una trae una vulnerabilidad. Gratis en públicos; en privados
    exige Code Security o GHAS. Mismos ecosistemas que el graph.
    (fuente: https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/about-dependency-review)
14. **Configurarla así:** `on: pull_request`, `permissions: contents: read`; `fail-on-severity: high` (o `moderate`);
    `fail-on-scopes: runtime` es el defecto; `allow-licenses` **o** `deny-licenses`, no ambos;
    `comment-summary-in-pr: on-failure` exige `pull-requests: write`. `warn-only: true` anula el bloqueo: no en
    producción. La versión actual es `v5` (node24, runner ≥ 2.327.1).
    (fuente: https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/configuring-the-dependency-review-action,
    https://github.com/actions/dependency-review-action)

### Secret scanning y push protection

15. **Secret scanning revisa todo el historial, todas las ramas, issues, PR, discussions y wikis.** Se vuelve a correr
    cuando GitHub suma tipos de secreto. Gratis y activo por defecto en públicos. En privados de organización exige
    **GitHub Secret Protection** (plan Team o Enterprise Cloud).
    (fuente: https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning)
16. **Ante una alerta: rotar primero.** Borrar del historial es opcional y caro si la credencial ya se revocó. En repo
    público, los secretos de socios (partner alerts) van directo al proveedor, que puede revocarlos; no aparecen en
    el repo. (fuente: about-secret-scanning, https://docs.github.com/en/code-security/secret-scanning/managing-alerts-from-secret-scanning/about-alerts)
17. **Patrones AWS que cubre:** `aws_access_key_id` + `aws_secret_access_key` (socio, usuario, push protection y
    validez); `aws_session_token` y `aws_temporary_access_key_id` (usuario, push protection y validez, sin socio).
    Un par de credenciales solo alerta si **ambas partes están en el mismo archivo**. Push protection solo cubre las
    versiones recientes de cada token.
    (fuente: https://docs.github.com/en/code-security/secret-scanning/introduction/supported-secret-scanning-patterns, about-alerts)
18. **Activar los patrones genéricos.** Claves privadas y cadenas de conexión PostgreSQL/MySQL tienen precisión alta:
    cubren una URL de conexión a Aurora o RDS. Van a una lista aparte ("Generic") con más falsos positivos, tope 5 000 por
    repo. (fuente: supported-secret-scanning-patterns, about-alerts)
19. **Push protection a nivel de repo, no solo la del usuario.** La del usuario (activa por defecto) solo protege
    pushes a repos **públicos** y no crea alertas de bypass. La del repo está apagada por defecto, requiere Secret
    Protection, bloquea CLI, web y subidas, y deja rastro.
    (fuente: https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection,
    https://docs.github.com/en/code-security/secret-scanning/enabling-secret-scanning-features/enabling-push-protection-for-your-repository)
20. **Bypass con motivo, y revisar los "lo arreglo después".** Motivos: usado en tests (alerta cerrada), falso
    positivo (cerrada), lo arreglo después (abierta). Todo bypass crea alerta, entrada en el audit log y correo a
    admins. Con *delegated bypass* solo un grupo aprueba. La URL de bypass sirve 3 horas y solo al que hizo el push.
    (fuente: about-push-protection, https://docs.github.com/en/code-security/secret-scanning/working-with-secret-scanning-and-push-protection/working-with-push-protection-from-the-command-line)
21. **Push bloqueado: sacar el secreto de todos los commits.** Último commit: `git commit --amend --all`. Uno
    anterior: rebase interactivo desde el commit previo (si el agente no puede usar `-i`, lo hace la persona).
    (fuente: working-with-push-protection-from-the-command-line)
22. **Custom patterns para lo propio** (por ejemplo, el formato de una clave de API propia si tiene uno). Repo, organización o
    enterprise. Probar con *dry run* (hasta 1 000 muestras, sin alertas) antes de publicar; luego se puede activar push
    protection para el patrón. Requiere Secret Protection.
    (fuente: https://docs.github.com/en/code-security/secret-scanning/using-advanced-secret-scanning-and-push-protection-features/custom-patterns/defining-custom-patterns-for-secret-scanning)

### Code scanning (CodeQL y SARIF)

23. **Default setup para empezar.** Sin workflow; GitHub elige lenguajes, suite y disparadores. Requiere Actions
    activo y repo público o Code Security. El escaneo semanal se apaga tras 6 meses sin actividad. Suites:
    `default` (precisa) o `security-extended` ("Extended").
    (fuente: https://docs.github.com/en/code-security/code-scanning/enabling-code-scanning/configuring-default-setup-for-code-scanning,
    https://docs.github.com/en/code-security/code-scanning/managing-your-code-scanning-configuration/codeql-query-suites)
24. **Advanced setup cuando haga falta controlar:** suite `security-and-quality`, packs propios, `paths-ignore`,
    `merge_group` o subir SARIF de terceros. Pasar de advanced a default desactiva el workflow y bloquea subidas.
    `github/codeql-action/init@v4` y `analyze@v4`; una matriz por lenguaje.
    (fuente: https://docs.github.com/en/code-security/code-scanning/creating-an-advanced-setup-for-code-scanning/customizing-your-advanced-setup-for-code-scanning,
    https://docs.github.com/en/code-security/code-scanning/creating-an-advanced-setup-for-code-scanning/configuring-advanced-setup-for-code-scanning)
25. **Lenguajes típicos de un repo de infraestructura:** `python` (funciones), `javascript-typescript` (funciones o
    frontend) y `actions` (los workflows, cuando existan). CodeQL **no analiza HCL**: Terraform va por SARIF de terceros.
    Python y JS no necesitan build. (fuente: https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql, customizing-your-advanced-setup)
26. **SARIF de terceros para Terraform** (trivy, checkov, tflint) con `github/codeql-action/upload-sarif@v4`.
    Permisos: `security-events: write`, `contents: read`, y `actions: read` solo en privados. Un `category` distinto
    por herramienta: sin él, la segunda subida del mismo commit reemplaza la primera.
    (fuente: https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/uploading-a-sarif-file-to-github)
27. **Acciones de terceros fijadas por SHA.** La plantilla oficial de trivy fija `aquasecurity/trivy-action` por SHA y
    avisa que no está certificada por GitHub. La plantilla aún usa `upload-sarif@v3` y `checkout@v4`: no copiarla tal
    cual. Hay plantillas de trivy y tfsec; de checkov y tflint no (sus flags SARIF: **POR VERIFICAR** en su propia
    documentación). (fuente: https://github.com/actions/starter-workflows/tree/main/code-scanning)
28. **Si se fija `codeql-action` por SHA, mantenerlo con Dependabot.** La doc recomienda el tag mayor; la regla del
    área B (fijar por SHA) manda aquí, con Dependabot `github-actions` actualizándolo. (fuente: configuring-advanced-setup)

### Política, reporte privado y advisories

29. **`SECURITY.md` con versiones soportadas y cómo reportar.** Se crea desde Security > Security policy. Ubicación:
    `.github/`, raíz o `docs/`; el default de la organización sale de un repo público `.github` y vale también en
    privados. (fuente: https://docs.github.com/en/code-security/getting-started/adding-a-security-policy-to-your-repository,
    https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)
30. **Private vulnerability reporting en repos públicos.** Botón "Report a vulnerability" en Advisories; formulario
    propio en `.github/VULNERABILITY_REPORT.yml`; se puede exigir CWE y limitar reportes por día. Lo activan owners y
    admins. En privados: **POR VERIFICAR**.
    (fuente: https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository)
31. **Repository security advisories para corregir en privado.** Borrador privado, fork temporal privado para el fix,
    CVE pedido a GitHub (CNA, revisión ~72 h), publicación al Advisory Database. Útil si algún día se publica un
    paquete; para una aplicación (no una librería) es baja prioridad.
    (fuente: https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/about-repository-security-advisories)

### Qué es gratis y qué se paga

| Función | Público | Privado (organización) |
|---|---|---|
| Dependency graph, SBOM, Dependabot alerts, security y version updates | gratis | gratis |
| Security policy (SECURITY.md) | gratis | gratis |
| Push protection del usuario | gratis (solo protege pushes a públicos) | no aplica |
| Secret scanning, push protection del repo, custom patterns, delegated bypass | gratis | **Secret Protection** |
| Code scanning (CodeQL o SARIF), CodeQL CLI, dependency review | gratis | **Code Security** |
| Private vulnerability reporting, repository advisories | sí | **POR VERIFICAR** |

- Las licencias se compran en **GitHub Team o Enterprise**; Free y Pro no aparecen. Se cobra por *committer activo*:
  quien empujó un commit suyo en los últimos 90 días; los bots de GitHub App no cuentan.
  (fuente: https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security,
  https://docs.github.com/en/billing/concepts/product-billing/github-advanced-security)
- **Precio: POR VERIFICAR.** La doc usa "$19 por committer activo" solo como ejemplo en la calculadora de Secret
  Protection; no da el de Code Security. El blog de GitHub (2025, fuera de las fuentes válidas) dice USD 19 y 30 al mes.
  (fuente: https://docs.github.com/en/code-security/how-tos/secure-at-scale/configure-organization-security/configure-specific-tools/estimating-the-price-of-secret-protection)
- Hay evaluaciones gratuitas de riesgo de secretos y de código para organizaciones Team/Enterprise. Los escaneos
  consumen minutos de Actions. (fuente: about-github-advanced-security, about-code-scanning)

## 2. Trampas y errores frecuentes

- **Dependabot Terraform soporta hasta 1.15.x** según la tabla; con una versión más nueva puede fallar al leer el código o
  ignorar sintaxis nueva: **POR VERIFICAR** con un PR de prueba.
- **Terraform no tiene security updates**: un proveedor vulnerable no genera PR automático; solo version updates.
- **Que actualice `.terraform.lock.hcl`** la doc solo lo dice para OpenTofu: **POR VERIFICAR** para Terraform. Si no lo
  actualiza, el PR rompe `init` por hash distinto.
- **Versiones fuera de manifiestos no se ven**: `$tfVersion` en un `.ps1`, `GITLEAKS_VERSION` en un buildspec, un
  `ADD` de un rpm `latest`. Dependabot no los toca.
- **`FROM ${ARG}` en un Dockerfile**: si Dependabot resuelve el valor por defecto del ARG: **POR VERIFICAR**.
- **Alertas de Actions con SHA**: no hay alertas para acciones fijadas por SHA; queda solo version updates.
- **Push protection del usuario no basta en privado**: solo actúa en públicos y no deja alertas.
- **Pares de credenciales en archivos distintos no alertan** (id en un archivo, secreto en otro).
- **SARIF sin `category`**: dos herramientas en el mismo commit se pisan los resultados.
- **dependency-review con `pull-requests: write` sin necesidad**: solo si se usa `comment-summary-in-pr`.
- **`warn-only: true` olvidado**: el check pasa siempre.
- **Secretos para workflows de Dependabot en Actions secrets**: no los lee; van en Dependabot secrets.
- **Default setup y workflow CodeQL a la vez**: activar default desactiva el workflow advanced.

## 3. Qué revisar en un repo

- `.github/dependabot.yml` con un bloque por ecosistema real (`terraform` en cada carpeta de entornos y módulos,
  `github-actions` en `/`, `uv`, `npm`, `docker` donde haya manifiesto). Código sin manifiesto no tiene nada que
  declarar.
- `.terraform.lock.hcl` commiteado (no en `.gitignore`): base para que Dependabot y dependency review vean los
  proveedores.
- Versiones fijadas fuera de manifiestos (scripts, buildspecs, Dockerfiles con `latest`): revisarlas a mano o con
  una tarea periódica.
- Dependency review como check obligatorio; `npm audit` en otro CI no cubre licencias ni Terraform.
- Push protection del repo y patrones genéricos; un escáner en PR llega tarde (el commit ya está en GitHub).
- Code scanning: CodeQL por lenguaje + SARIF de Terraform con `category` propio.
- `SECURITY.md` y, si es público, reporte privado.
- Un repo con credenciales en el historial: antes de activar secret scanning, esperar alertas sobre el historial y
  rotar primero.

## 4. Fuentes (leídas el 2026-11-21)

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference | Dependabot options reference | claves, groups, cooldown, límites, terraform ≤ 1.15.x | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/dependabot-security-updates/about-dependabot-security-updates | About Dependabot security updates | requisitos, agrupación, transitivas | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/dependabot-alerts/about-dependabot-alerts | About Dependabot alerts | fuente de avisos, notificaciones, Actions con semver | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates | About Dependabot version updates | cooldown de 3 días, pausa | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/ecosystems-supported-by-dependabot/supported-ecosystems-and-repositories | Supported ecosystems and repositories | qué cubre cada ecosistema, notas de Actions y Terraform | 2026-11-21 |
| https://docs.github.com/en/code-security/dependabot/working-with-dependabot/automating-dependabot-with-github-actions | Automating Dependabot with GitHub Actions | Dependabot secrets, auto-merge | 2026-11-21 |
| https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/dependency-graph-supported-package-ecosystems | Dependency graph supported ecosystems | lock files por ecosistema | 2026-11-21 |
| https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/about-the-dependency-graph | About the dependency graph | SBOM, dependents solo en públicos | 2026-11-21 |
| https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/about-dependency-review | About dependency review | disponibilidad, bloqueo de merge | 2026-11-21 |
| https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/configuring-the-dependency-review-action | Configuring the dependency review action | opciones, workflow mínimo | 2026-11-21 |
| https://github.com/actions/dependency-review-action | dependency-review-action (README) | v5, comment-summary, warn-only, permisos | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning | About secret scanning | alcance, disponibilidad, partner alerts | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection | About push protection | repo vs usuario, bypass, delegated bypass | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/enabling-secret-scanning-features/enabling-push-protection-for-your-repository | Enabling push protection for your repository | pasos | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/working-with-secret-scanning-and-push-protection/working-with-push-protection-from-the-command-line | Push protection from the command line | quitar el secreto, bypass de 3 h | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/introduction/supported-secret-scanning-patterns | Supported secret scanning patterns | patrones AWS, genéricos | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/managing-alerts-from-secret-scanning/about-alerts | About secret scanning alerts | tipos de alerta, pares, tope genérico | 2026-11-21 |
| https://docs.github.com/en/code-security/secret-scanning/using-advanced-secret-scanning-and-push-protection-features/custom-patterns/defining-custom-patterns-for-secret-scanning | Defining custom patterns | niveles, dry run, push protection | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning | About code scanning | CodeQL y terceros, minutos de Actions | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql | About code scanning with CodeQL | default vs advanced, lenguajes | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/enabling-code-scanning/configuring-default-setup-for-code-scanning | Configuring default setup | requisitos, escaneo semanal, runners | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/creating-an-advanced-setup-for-code-scanning/configuring-advanced-setup-for-code-scanning | Configuring advanced setup | pasos, tag mayor vs SHA | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/creating-an-advanced-setup-for-code-scanning/customizing-your-advanced-setup-for-code-scanning | Customizing advanced setup | triggers, matriz, queries, category | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/managing-your-code-scanning-configuration/codeql-query-suites | CodeQL query suites | default, extended, security-and-quality | 2026-11-21 |
| https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/uploading-a-sarif-file-to-github | Uploading a SARIF file to GitHub | upload-sarif@v4, permisos, category | 2026-11-21 |
| https://github.com/actions/starter-workflows/tree/main/code-scanning | starter-workflows / code-scanning | hay trivy y tfsec; no checkov ni tflint; trivy.yml por SHA | 2026-11-21 |
| https://docs.github.com/en/code-security/getting-started/adding-a-security-policy-to-your-repository | Adding a security policy | contenido de SECURITY.md | 2026-11-21 |
| https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository | Configuring private vulnerability reporting | activación, formulario, límites | 2026-11-21 |
| https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/about-repository-security-advisories | About repository security advisories | borrador, fork privado, CVE | 2026-11-21 |
| https://docs.github.com/en/code-security/getting-started/github-security-features | GitHub security features | gratis vs pago por función | 2026-11-21 |
| https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security | About GitHub Advanced Security | Secret Protection y Code Security, planes | 2026-11-21 |
| https://docs.github.com/en/billing/concepts/product-billing/github-advanced-security | GHAS billing | committer activo, metered vs volume | 2026-11-21 |
| https://docs.github.com/en/code-security/how-tos/secure-at-scale/configure-organization-security/configure-specific-tools/estimating-the-price-of-secret-protection | Estimating the price of Secret Protection | USD 19 solo como ejemplo | 2026-11-21 |
