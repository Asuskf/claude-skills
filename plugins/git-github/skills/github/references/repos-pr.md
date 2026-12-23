# GitHub: repos, PR y reglas (área A)

Referencia de la skill `github`. Cubre GitHub
flow, métodos de merge, protección de ramas y rulesets, CODEOWNERS, firma de commits, plantillas, merge queue,
auto-merge, entornos de despliegue y configuración segura del repo. La seguridad de Actions (permisos del token,
`pull_request_target`, OIDC) está en `actions.md`. CodeBuild está en la skill `aws-codebuild` y no se repite aquí.
El formato de los mensajes de commit está en la skill `conventional-commits`.

Leído el 2026-11-21. Lo que no se vio en la fuente lleva **POR VERIFICAR**.

## 1. Prácticas

### Flujo de ramas y PR

1. **Una rama corta por cambio, PR a la rama por defecto y borrar la rama al fusionar.** Así la rama por defecto
   siempre se puede desplegar y cada cambio se revisa aislado. Encaja con trabajar una tarea por sesión. (fuente: https://docs.github.com/es/get-started/using-github/github-flow)
2. **Commits pequeños y aislados, que se puedan revertir solos.** Un revert limpio es la vuelta atrás más barata.
   (fuente: https://docs.github.com/es/get-started/using-github/github-flow)
3. **PR en borrador para pedir opinión temprana y enlazar la feature o el issue.** Un borrador no pide revisión a
   CODEOWNERS hasta marcarlo listo. (fuente: https://docs.github.com/es/get-started/using-github/github-flow,
   https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)

### Métodos de merge

4. **Squash como método único.** Un PR = una tarea = un commit en la rama por defecto. El historial
   queda lineal y un revert deshace la feature entera. Con un solo método activado, ese método queda forzado.
   (fuente: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github)
5. **Mensaje del squash = título del PR (+ descripción).** Por defecto, con un commit se usa su mensaje y con varios
   el título del PR más la lista de commits. Elegir "Pull request title and description" hace que el título del PR
   mande; por eso el título sigue Conventional Commits. (fuente: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests)
6. **Merge commit solo si los commits valen por sí mismos o la rama vive mucho.** Squash en ramas largas reaparece
   commits ya fusionados y repite conflictos. (fuente: https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges)
7. **Rebase merge solo si los commits ya vienen ordenados y no se exige firma.** GitHub reescribe los commits (nuevo
   SHA y committer) y no puede firmarlos: se pierden las firmas originales. La salida es rebase local firmado y push.
   (fuente: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github,
   https://docs.github.com/es/authentication/managing-commit-signature-verification/about-commit-signature-verification)

### Protección de rama y rulesets

8. **Preferir rulesets a la protección clásica.** Varios rulesets se suman en la misma rama; gana la versión más
   restrictiva de cada regla. Se pueden desactivar sin borrar, y cualquiera con lectura los ve (auditoría sin ser
   admin). La protección clásica admite una sola regla por rama. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
9. **Ruleset mínimo de la rama por defecto:** exigir PR, ≥ 1 aprobación, descartar aprobaciones obsoletas, aprobación
   del último push, revisión de CODEOWNERS, conversaciones resueltas, status checks requeridos en modo estricto,
   historial lineal, bloquear force push y borrado. Bloquear force push y borrado vienen activados por defecto.
   (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
10. **Descartar aprobaciones obsoletas + aprobación del último push.** Sin ellas, alguien añade un commit a un PR ya
    aprobado y lo fusiona sin revisión. La segunda sola es un término medio menos seguro. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
11. **Status checks requeridos atados a su fuente.** Fijar la GitHub App que publica el check (Actions o la app de
    CodeBuild). Con "cualquier fuente", cualquiera que pueda publicar un estado con ese nombre lo satisface. Nombres
    de job únicos entre workflows: dos iguales dan un resultado ambiguo. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
12. **Modo estricto en la rama por defecto.** La rama del PR debe estar al día con la base antes de fusionar; si no,
    dos PR verdes por separado pueden romper `main` juntos. Cuesta más builds; con mucho tráfico se cambia por merge
    queue. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
13. **Bypass mínimo y "For pull requests only".** Quien pueda saltarse el ruleset debe hacerlo abriendo un PR, que
    deja rastro. Nadie en bypass "Always" salvo una cuenta de emergencia. Pueden ir en bypass roles, equipos, GitHub
    Apps y Dependabot. Las listas de bypass solo existen en repos de organización. (fuente: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)
14. **Protección clásica: marcar "no permitir la omisión".** Por defecto los admins no quedan sujetos a la regla.
    (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
15. **Ruleset de push para archivos peligrosos** (`**/*.tfstate`, `**/*.tfplan`, `**/.env` y `**/*.pem` en "Restrict
    file paths"): bloquear ruta, extensión o tamaño en cada push. `*` no cruza `/`: sin `**/`, un archivo en una
    subcarpeta pasa (la doc usa `fnmatch` con `FNM_PATHNAME`; probarlo también con carpetas ocultas, como
    `.terraform/`). `**/.env` no cubre `.env.local`: listar cada variante, porque `**/.env.*` bloquea también
    `.env.example`. Solo aplica a repos privados o internos y a toda su red de forks. Complementa al
    `.gitignore`, que no impide un `git add -f`. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets,
    https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
16. **Rulesets como código:** se importan desde JSON, lo que permite versionar la configuración y aplicarla igual en
    varios repos. GitHub publica recetas en `github/ruleset-recipes`. (fuente: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)

### CODEOWNERS

17. **`.github/CODEOWNERS` con dueño para lo que despliega o da permisos:** el código de infraestructura, el CI, los
    scripts, los hooks del agente, los servicios y el propio `/.github/`. Proteger el archivo con su propio dueño evita que un PR
    se quite la revisión. (fuente: https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
18. **Gana el último patrón que coincide; varios dueños van en la misma línea.** Poner lo general arriba y lo
    específico abajo. Basta la aprobación de uno de los dueños listados. (misma fuente)
19. **Los dueños necesitan permiso de escritura explícito** y los equipos deben ser visibles. Si no, la línea no asigna
    a nadie y no hay error visible en el PR. (misma fuente)
20. **CODEOWNERS sin "exigir revisión de code owners" solo pide revisión; no bloquea.** Activar la regla en el
    ruleset. (misma fuente)

### Firma de commits

21. **Firma SSH para personas** (Git ≥ 2.34): `gpg.format ssh`, `user.signingkey <ruta .pub>`, `commit.gpgsign true`,
    `tag.gpgSign true`. Es la más simple de montar; GPG sirve si se quiere marcar claves expiradas o revocadas.
    El correo del commit debe estar verificado en GitHub. (fuente: https://docs.github.com/es/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key,
    https://docs.github.com/es/authentication/managing-commit-signature-verification/about-commit-signature-verification)
22. **Exigir commits firmados en la rama por defecto solo junto con squash o merge desde la web.** GitHub firma lo que
    crea en la web (clave `web-flow`). El rebase merge de la web produce commits sin firma y queda bloqueado.
    (fuente: https://docs.github.com/es/authentication/managing-commit-signature-verification/about-commit-signature-verification,
    https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
23. **Vigilant mode solo si se firma todo.** Marca como "Unverified" todo commit sin firma con tu autoría, así que
    detecta a quien se haga pasar por ti. "Partially verified" = firma válida pero otro autor con vigilant mode.
    (fuente: https://docs.github.com/es/authentication/managing-commit-signature-verification/displaying-verification-statuses-for-all-of-your-commits)
24. **La verificación es persistente:** GitHub guarda el registro al hacer push y no se pierde si la clave se rota o
    la persona se va. Tampoco se revalida: revocar una clave no marca los commits viejos. (fuente: https://docs.github.com/es/authentication/managing-commit-signature-verification/about-commit-signature-verification)
25. **Bots y apps firman solo si se autentican como app y no ponen autor ni committer propios.** (misma fuente)

### Plantillas

26. **`.github/pull_request_template.md` con la lista de "hecho" del repo**: la tarea, la salida de la verificación
    del proyecto, `plan` de dev sin `must be replaced` en recursos con datos, decisiones registradas. Solo se aplica tras fusionarse en la rama por defecto. Varias plantillas van en
    `.github/PULL_REQUEST_TEMPLATE/` y se eligen con `?template=`. (fuente: https://docs.github.com/es/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository)
27. **Issues: `.github/ISSUE_TEMPLATE/` con formularios YAML y `config.yml`.** `blank_issues_enabled: false` y un
    `contact_links` que mande los reportes de seguridad al canal privado, no a un issue público. El `name` de cada
    plantilla debe tener más de 3 caracteres o no aparece. (fuente: https://docs.github.com/es/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository)

### Merge queue y auto-merge

28. **Merge queue solo cuando el modo estricto atasca la rama.** Valida cada grupo contra la base actualizada más los
    PR de delante, en ramas `gh-readonly-queue/<base>`. Un workflow de Actions debe escuchar `merge_group` además de
    `pull_request`; otro CI debe correr en esas ramas. La cola fija el método de merge. Para un equipo pequeño no
    suele hacer falta. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
29. **Auto-merge sí, sobre reglas fuertes.** Solo aparece si el PR aún no puede fusionarse por reglas pendientes, así
    que su seguridad es la del ruleset. Se apaga solo si alguien sin escritura empuja a la rama del PR o cambia la
    base. (fuente: https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/automatically-merging-a-pull-request)

### Entornos de despliegue

30. **Un entorno por cuenta AWS (`dev`, `staging`, `prod`) con los secretos y variables de esa cuenta.** Un job solo
    ve los secretos de su entorno y, si hay aprobación, no los ve hasta que se apruebe. (fuente: https://docs.github.com/es/actions/reference/workflows-and-actions/deployments-and-environments)
31. **`prod` (y `staging`): revisores requeridos + "prevent self-review" + sin bypass de admins.** Hasta 6 revisores;
    basta uno. Sin "prevent self-review", quien lanza el despliegue lo aprueba. Por defecto los admins se saltan las
    reglas. Es el lugar natural de la aprobación manual de una promoción a prod. (fuente: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
32. **Ramas permitidas: "Selected branches" con solo `main`.** "Protected branches only" deja desplegar a todas si
    ninguna está protegida. No añadir `refs/pull/*/merge`: habilita desplegar desde un PR. (fuente: https://docs.github.com/es/actions/reference/workflows-and-actions/deployments-and-environments)
33. **Wait timer (1 a 43 200 min) como ventana para cancelar**, no como control: no reemplaza al revisor. No se
    factura la espera. (misma fuente)
34. **Crear y configurar los entornos antes del primer workflow.** Un workflow que nombra un entorno inexistente lo
    crea sin reglas ni secretos, y cualquiera que edite workflows puede hacerlo. (fuente: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
35. **"Require deployments to succeed" en el ruleset** si se quiere que un PR pase por `dev` antes de fusionar.
    (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)

### Configuración segura del repo

36. **Repos de infraestructura privados.** Pasar a público expone historial y logs de Actions y desactiva los rulesets de push.
    Antes de publicar algo: revisar historial, secretos y logs. Al volver a privado, los forks públicos siguen
    públicos. (fuente: https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility)
37. **Forks de repos privados desactivados** en la organización (es el defecto en organizaciones nuevas) y en cada
    repo. (fuente: https://docs.github.com/en/organizations/managing-organization-settings/managing-the-forking-policy-for-your-organization,
    https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-the-forking-policy-for-your-repository)
38. **Si se permiten forks privados: workflows de PR de fork sin token de escritura, sin secretos y con aprobación.**
    (fuente: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
39. **"Automatically delete head branches" activado.** Las reglas de rama pueden impedir el borrado; en PR desde fork
    manda la configuración del fork. (fuente: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches,
    vía resultado de búsqueda; la página en `/es` dio 404)
40. **Repos en una organización, no en una cuenta personal.** Bypass lists, restricción de push y reglas por equipo
    solo existen en organizaciones. (fuente: https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

## 2. Trampas y errores frecuentes

- **Plan de GitHub.** En Free, protección de ramas, CODEOWNERS y entornos con revisores solo van en repos públicos.
  Pro/Team los dan en privados, pero los revisores requeridos y el wait timer de entornos privados aparecen como
  Enterprise. Los rulesets de repo van en públicos con Free, y en públicos y privados con Pro, Team y Enterprise Cloud;
  los de organización, con Team y Enterprise. Para repos privados la aprobación de `prod` en GitHub exige Enterprise
  Cloud. Si un repo pasa de público a
  privado sin plan, las reglas de entornos se ignoran. (fuentes: githubs-plans, manage-environments, about-rulesets)
- **Commit sin firmar heredado de la base** bloquea el squash aunque GitHub firme el commit final. Arreglarlo exige
  reescribir y hacer force push, que el propio ruleset bloquea: hace falta bypass. (fuente: about-protected-branches,
  available-rules-for-rulesets)
- **Historial lineal sin squash ni rebase activados** en el repo deja el PR sin forma de fusionarse. Lo mismo si el
  ruleset pide un método que el repo desactivó. (fuente: available-rules-for-rulesets)
- **Merge manual con aprobaciones obsoletas activas:** crear el commit de merge a mano y empujarlo falla salvo que
  sea idéntico al de GitHub. (fuente: about-protected-branches)
- **Otro PR con el mismo commit de cabecera** y una revisión pendiente o rechazada bloquea el PR aprobado. (misma)
- **Merge indirecto:** si los commits llegan a la base por otro camino, el PR se marca `merged` y se saltan sus
  reglas. Cerrar la vía de push directo. (fuente: about-pull-request-merges)
- **CODEOWNERS:** no admite `!`, `[ ]` ni escapar `#`; las líneas inválidas se ignoran en silencio; mayúsculas
  importan; más de 3 MB no carga. Se usa el de la rama base del PR. (fuente: about-code-owners)
- **Merge queue no admite patrones con `*`** en la regla de rama, y sin `merge_group` en el workflow los checks nunca
  llegan y la cola falla. (fuente: managing-a-merge-queue)
- **"Solo combinar PR sin errores" apagado** valida por grupo: un PR roto puede entrar si el último del grupo pasa.
  (misma)
- **Bloquear force push impide cambiar o renombrar la rama por defecto** a quien no tenga bypass. Hay que pensarlo
  antes de renombrar `master` a `main`. (fuente: available-rules-for-rulesets)
- **Patrones de entorno:** el `*` no cruza `/`. Una etiqueta con el nombre de una rama protegida no despliega con
  "Protected branches only". (fuente: deployments-and-environments)
- **Runner autohospedado:** el entorno no aísla los secretos del host. (misma)
- **Vigilant mode** con commits sin firmar empuja todo a "Unverified". (fuente: displaying-verification-statuses)
- **Estado "Evaluate" de los rulesets:** se menciona solo para restricciones de metadatos; disponibilidad por plan
  **POR VERIFICAR**.

## 3. Configuración recomendada

Para un repo de infraestructura nuevo (antes del primer push): organización, privado, forks desactivados, solo squash
con mensaje "título y descripción del PR", borrar ramas al fusionar, ruleset de rama por defecto (práctica 9) con
bypass solo "For pull requests only" para una cuenta de emergencia, ruleset de push (práctica 15), CODEOWNERS (17),
plantilla de PR (26) y entornos `dev`/`staging`/`prod` (30-34). Decidir el nombre de la rama por defecto antes del
primer push: renombrar después choca con el bloqueo de force push.

## 4. Fuentes

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.github.com/es/get-started/using-github/github-flow | Flujo de GitHub | Pasos del flujo, ramas cortas, borrar rama | 2026-11-21 |
| https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github | About merge methods on GitHub | Los tres métodos, rebase sin firma, cola fija el método | 2026-11-21 |
| https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges | Acerca de las fusiones de PR | Cuándo usar cada método, ramas largas, merge indirecto | 2026-11-21 |
| https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests | Configuring commit squashing | Formatos del mensaje de squash | 2026-11-21 |
| https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches | Acerca de las ramas protegidas | Cada opción de protección y sus trampas; firma y squash | 2026-11-21 |
| https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets | Acerca de los conjuntos de reglas | Capas, estados, visibilidad, rulesets de push, plan | 2026-11-21 |
| https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets | Reglas disponibles | Reglas y parámetros, restricciones de archivos | 2026-11-21 |
| https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository | Creating rulesets | Bypass y "For pull requests only", importar JSON | 2026-11-21 |
| https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners | Acerca de los propietarios de código | Ubicación, sintaxis, permisos, proteger el archivo | 2026-11-21 |
| https://docs.github.com/es/authentication/managing-commit-signature-verification/about-commit-signature-verification | Verificación de firma de commits | GPG/SSH/S/MIME, estados, persistencia, web-flow, bots | 2026-11-21 |
| https://docs.github.com/es/authentication/managing-commit-signature-verification/displaying-verification-statuses-for-all-of-your-commits | Modo vigilante | Qué hace y sus estados | 2026-11-21 |
| https://docs.github.com/es/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key | Informar a Git de la clave de firma | Configuración GPG y SSH | 2026-11-21 |
| https://docs.github.com/es/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository | Plantilla de PR | Ubicaciones, varias plantillas | 2026-11-21 |
| https://docs.github.com/es/communities/using-templates-to-encourage-useful-issues-and-pull-requests/configuring-issue-templates-for-your-repository | Plantillas de issues | ISSUE_TEMPLATE, formularios, config.yml | 2026-11-21 |
| https://docs.github.com/es/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue | Administrar una cola de fusión | Parámetros, merge_group, trampas | 2026-11-21 |
| https://docs.github.com/es/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/automatically-merging-a-pull-request | Fusión automática | Requisitos y cuándo se apaga | 2026-11-21 |
| https://docs.github.com/es/actions/reference/workflows-and-actions/deployments-and-environments | Despliegues y entornos | Revisores, wait timer, ramas, secretos, plan | 2026-11-21 |
| https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments | Managing environments | Creación implícita, bypass, plan | 2026-11-21 |
| https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility | Visibilidad del repositorio | Efectos de cambiarla | 2026-11-21 |
| https://docs.github.com/es/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-the-forking-policy-for-your-repository | Política de forks del repo | Dónde se configura | 2026-11-21 |
| https://docs.github.com/en/organizations/managing-organization-settings/managing-the-forking-policy-for-your-organization | Forking policy (organización) | Defecto en organizaciones nuevas | 2026-11-21 |
| https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository | Actions settings del repo | Workflows de forks privados | 2026-11-21 |
| https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches | Automatic deletion of branches | Borrar ramas; forks (solo vía resultado de búsqueda) | 2026-11-21 |
| https://docs.github.com/en/get-started/learning-about-github/githubs-plans | GitHub's plans | Qué incluye cada plan en privados | 2026-11-21 |
