# Prácticas detalladas: AWS CodeBuild

Cada práctica: regla, porqué y fuente. Leídas el 2026-11-21; revisadas el 2026-11-28. Cómo aplica cada una a un
proyecto concreto va en su `docs/skills/aws-codebuild.md`.

## A. Elegir cómputo e imagen

### A1. Lambda compute para pasos cortos sin Docker
- Regla: `LINUX_LAMBDA_CONTAINER` / `ARM_LAMBDA_CONTAINER` (`BUILD_LAMBDA_1GB` a `10GB`, 10 GB de disco) para tareas
  de minutos que no usan Docker.
- Porqué: arranca con menos latencia y escala sin cola. Límites: sin root (`yum`, `rpm`), sin Docker, solo escribe
  en `/tmp`, sin caché, sin timeout propio ni de cola, sin privileged, sin VPC ni EFS, máx. 15 min. Un runner de
  GitHub Actions cancelado no se para: corre hasta los 15 min y termina en `FAILED`.
- Herramientas de la imagen Lambda: AWS CLI v2, SAM CLI, git, Go, Java, Node.js, Python, pip, Ruby, .NET.
  **No trae Terraform**: hay que descargarlo en `install` (con SHA256) o usar imagen propia (requiere `curl` o
  `wget`; no admite imágenes multiarquitectura). La página dice a la vez que Lambda no admite "custom runtime
  environments" y que sí admite imagen propia: probar antes de depender de ello. Las imágenes Lambda curadas traen
  un solo runtime; de Node.js hay `nodejs22`, `nodejs24` y `nodejs26`.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/lambda.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/lambda-compute-images.html (2026-12-22) ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-compute-types.html

### A2. EC2 on-demand para Docker, caché, VPC o builds largos
- Regla: `LINUX_CONTAINER` / `ARM_CONTAINER` con `BUILD_GENERAL1_SMALL` (4 GiB, 2 vCPU, 64 GB) hasta `2XLARGE`.
- Porqué: es el único modo con VPC y caché local, y el único con Docker en x86. El disco listado solo está en
  `CODEBUILD_SRC_DIR`.
- Alternativa: `ARM_LAMBDA_MICROVM` también corre Docker (con privileged), hasta 8 h y con caché S3; solo ARM e
  imágenes curadas, sin VPC ni batch.
- Fuente: build-env-ref-compute-types.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/lambda-microvm.html (2026-12-22)

### A3. Imágenes curadas: fijar la versión mayor y los runtimes
- Regla: `aws/codebuild/amazonlinux-x86_64-standard:5.0` o `6.0`, `amazonlinux-aarch64-standard:3.0` o `4.0`,
  `standard:7.0`/`8.0` (Ubuntu). No usar la versión fina (`5.0-1.0.0`). Fijar `runtime-versions`: `nodejs: 24`
  existe (y es el defecto) en AL2023 x86_64 5.0/6.0, aarch64 3.0/4.0 y Ubuntu 7.0/8.0, junto a 22 y 26.
- Porqué: la última versión de cada mayor está en caché en la AMI y aprovisiona antes. Sin `runtime-versions`,
  el runtime por defecto cambia cuando el anterior llega al EOL. Ninguna curada trae Terraform.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/ec2-compute-images.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-available.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/available-runtimes.html · build-spec-ref.html

### A4. Flotas de capacidad reservada solo con uso continuo
- Regla: `aws_codebuild_fleet` (`base_capacity`, `overflow_behavior` QUEUE u ON_DEMAND, escalado por
  `FLEET_UTILIZATION_RATE`) solo si hay builds casi todo el día.
- Porqué: las máquinas están siempre encendidas y se cobran mientras existan, con mínimo de 60 min por instancia.
  La caché de una flota es visible para otros proyectos de la cuenta. No dan métricas de utilización de build.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/fleets.html · https://aws.amazon.com/codebuild/pricing/ ·
  registry `codebuild_fleet`

## B. Fuente GitHub, webhooks y builds no confiables

### B1. Conexión por CodeConnections (GitHub App)
- Regla: credencial de cuenta con `aws_codebuild_source_credential` `auth_type = "CODECONNECTIONS"`,
  `server_type = "GITHUB"`, `token` = ARN de la conexión; o `source.auth { type = "CODECONNECTIONS" }` por proyecto.
- Porqué: el ARN no es secreto; un PAT sí. Solo hay una credencial por tipo de servidor y región. El rol necesita
  `codeconnections:GetConnectionToken` y `GetConnection` (la doc da un `Resource` de ejemplo raro: acotarlo al ARN
  de la conexión). Conexiones UAT: GitHub invalida el token si dos builds concurrentes lo refrescan, y caducan a
  los 6 meses sin uso.
- Alta de la conexión: creada por CLI, CloudFormation o Terraform queda `PENDING`; una persona la completa en la
  consola y pasa a `AVAILABLE`. Hace falta ser dueño de la organización de GitHub. El GitHub App "AWS Connector
  for GitHub" se instala una vez por cuenta de GitHub y sirve a todas las conexiones.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/connections-github-app.html ·
  https://docs.aws.amazon.com/dtconsole/latest/userguide/connections-create-github.html · registry
  `codebuild_source_credential`

### B2. Filter groups: OR entre grupos, AND dentro
- Eventos GitHub: `PUSH`, `PULL_REQUEST_CREATED`, `_UPDATED`, `_REOPENED`, `_MERGED`, `_CLOSED`, `RELEASED`,
  `PRERELEASED`, `WORKFLOW_JOB_QUEUED`. Filtros: `ACTOR_ACCOUNT_ID` (id del `sender`), `HEAD_REF`, `BASE_REF`
  (solo PR), `FILE_PATH` (primeros 100 archivos), `COMMIT_MESSAGE`, `TAG_NAME`, `RELEASE_NAME`, `REPOSITORY_NAME`,
  `ORGANIZATION_NAME`, `WORKFLOW_NAME`. Regex RE2 (sin lookahead ni backreferences).
- En Terraform al menos un grupo debe llevar `EVENT`. Preferir `filter_group` a `branch_filter`.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/github-webhook.html · registry `codebuild_webhook`

### B3. ACTOR_ACCOUNT_ID anclado
- Regla: `^(id1|id2)$`, nunca `id1|id2` ni un prefijo.
- Porqué: en enero de 2026 una regex sin anclar en cuatro repos de AWS permitió a un tercero con un id predecible
  disparar builds y obtener permisos de administrador sobre el repo. AWS lo trata como mala configuración del
  proyecto y pide auditar que los filtros cubran solo identidades permitidas.
- Fuente: https://aws.amazon.com/security/security-bulletins/2026-002-AWS · webhooks.html

### B4. Política de builds de PR con aprobación por comentario
- Regla: `pull_request_build_policy { requires_comment_approval = "ALL_PULL_REQUESTS" }` con `approver_roles`
  explícito. Defecto de AWS en proyectos nuevos: `ALL_PULL_REQUESTS` y aprobadores `GITHUB_ADMIN`,
  `GITHUB_MAINTAIN` y `GITHUB_WRITE`. Quitar `GITHUB_WRITE` si no se confía en todo el que puede escribir.
- Porqué: un PR de alguien sin rol aprobador queda en "Failed" hasta que un aprobador comenta
  `/codebuild_run(<sha del último commit>)`. Fijar el SHA evita que se cuele un commit posterior.
  `FORK_PULL_REQUESTS` solo protege forks.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/pull-request-build-policy.html · registry
  `codebuild_webhook`

### B5. Buildspec fuera del alcance del PR
- Regla: buildspec en línea (`source.buildspec` con heredoc) o en S3; o `FILE_PATH` `^buildspec.yml$` con
  `exclude_matched_pattern = true`.
- Porqué: si el buildspec viaja en el PR, el PR decide qué comandos corren con el rol.
- Límite: el PR sigue controlando el código que el buildspec invoca (Terraform, scripts, `package.json`). Ver B6.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/webhooks.html · public-builds.html

### B6. Separar proyectos por permiso: prueba sin escritura, despliegue solo de confianza
- Regla (AWS): el proyecto que acepta webhooks de PR no tiene permisos de escritura; el de despliegue tiene
  escritura y su filtro solo deja pasar a actores de confianza.
- Razonamiento propio para Terraform: `terraform plan` ejecuta código del PR (data sources `external`, proveedores
  nuevos, `templatefile` con rutas). Con un rol `terraform-plan` el PR puede leer el estado (que guarda valores
  sensibles) y todo lo que el rol lea. Por eso: plan solo de PR de actores de confianza (B3+B4), rol de solo lectura
  sin `secretsmanager:GetSecretValue`, y `apply` en otro proyecto disparado tras merge.
- Fuente: webhooks.html

### B7. Runner de GitHub Actions alojado en CodeBuild
- Cómo: proyecto "runner" con webhook `WORKFLOW_JOB_QUEUED`; en el workflow
  `runs-on: codebuild-<proyecto>-${{ github.run_id }}-${{ github.run_attempt }}`. Se puede sobrescribir imagen,
  `instance-size` y `fleet` por etiqueta. Cada job arranca un runner efímero y se destruye al terminar. El buildspec
  se ignora salvo `buildspec-override:true` (y entonces no corre comandos en `BUILD` ni baja fuentes; el token del
  runner caduca en 1 h).
- Porqué interesa: el workflow y la aprobación (*environments*) se quedan en GitHub, y el job corre en la cuenta
  con el rol del proyecto, sin proveedor OIDC. Riesgo: cualquier workflow que nombre el proyecto lo usa; filtrar con
  `WORKFLOW_NAME` y `ACTOR_ACCOUNT_ID`.
- Si el nombre del proyecto no coincide, el job se queda colgado.
- Lo del lado de GitHub (permisos del workflow, acciones fijadas por SHA, *environments*) está en `github`
  (actions.md). Allí se advierte que la aprobación no aísla un runner autoalojado; este es efímero por job, pero
  cualquier workflow que lo nombre corre con el rol del proyecto.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/action-runner.html · lambda.html

### B8. El estado del build en el PR
- Un build disparado por webhook siempre reporta su estado al proveedor; `report_build_status` solo hace falta en
  builds lanzados de otra forma. Para reportar, el usuario o App del proveedor necesita escritura en el repo.
- `build_status_config { context, target_url }` cambia el nombre del check (solo GitHub, GitHub Enterprise y
  Bitbucket). Un cambio de esta configuración entra con el siguiente commit.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/APIReference/API_ProjectSource.html · registry
  `codebuild_project`

## C. Rol de servicio, secretos y cifrado

### C1. Mínimo privilegio y confused deputy
- Regla: confianza en `codebuild.amazonaws.com` con `aws:SourceArn` = `arn:aws:codebuild:<región>:<cuenta>:project/<nombre>`
  (y `aws:SourceAccount`). Política acotada a recursos: log group del proyecto, bucket y prefijo de artefactos,
  repositorio ECR, secretos concretos, la CMK.
- Porqué: CodeBuild usa el rol para todo; si tiene más que el usuario que lanza el build, eleva privilegios. La
  política mínima de la doc lleva `Resource: "*"` en logs, S3 y ECR: es un punto de partida.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/cross-service-confused-deputy-prevention.html

### C2. Secretos: Parameter Store o Secrets Manager
- Formato: `env.secrets-manager.<VAR>: <secret-id>:<json-key>:<version-stage>:<version-id>`; por defecto
  `AWSCURRENT`. `env.parameter-store.<VAR>: /ruta` (el rol necesita `ssm:GetParameters`).
- Se enmascaran en logs las claves de acceso y los valores exactos de SSM/Secrets Manager. Si el build transforma el
  valor (base64, mayúsculas, concatenar), sale en claro.
- No se exportan (`exported-variables`) los secretos ni variables `AWS_*`. `git-credential-helper` no funciona en
  webhooks de repos públicos.
- Precedencia: StartBuild > proyecto > buildspec.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-env-vars.html

### C3. Cifrado con la CMK
- Regla: `encryption_key` = la CMK del proyecto; política de la clave con `kms:ViaService =
  s3.<región>.amazonaws.com` y `kms:CallerAccount`, más permiso al rol.
- Porqué: por defecto artefactos, caché, logs y reportes van con claves gestionadas por AWS (`aws/s3`). Con una CMK
  propia se controla quién descifra. Los EBS de las flotas van cifrados por defecto.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/security-encryption.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-kms.html

### C4. Visibilidad privada
- Regla: `project_visibility = "PRIVATE"` (defecto).
- Porqué: `PUBLIC_READ` publica todos los resultados, logs y artefactos, incluidos los de builds hechos cuando era
  privado. Un tercero puede distribuir artefactos maliciosos a través de builds públicos.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/public-builds.html

## D. Docker, ECR y caché

### D1. Imagen arm64 y push a ECR
- Pasos: `pre_build`: `aws ecr get-login-password --region <región> | docker login --username AWS --password-stdin <cuenta>.dkr.ecr.<región>.amazonaws.com`;
  `build`: `docker build` y `docker tag`; `post_build`: `docker push`. Sin bloque `artifacts`.
- Requiere `privileged_mode = true` (salvo Docker server). Permisos: `ecr:BatchCheckLayerAvailability`,
  `CompleteLayerUpload`, `InitiateLayerUpload`, `PutImage`, `UploadLayerPart` sobre el repo y
  `ecr:GetAuthorizationToken` en `*`.
- KMS: el repo usa la CMK. ECR crea *grants* sobre la clave al crear el repo y con ellos cifra en el push y
  descifra en el pull. La doc solo pide permisos KMS a quien crea o borra el repo (`kms:CreateGrant`,
  `kms:RetireGrant`, `kms:DescribeKey`): el rol de CI no necesita `kms:*` para el push. No revocar esos grants.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker.html · build-env-ref-compute-types.html ·
  https://docs.aws.amazon.com/AmazonECR/latest/userguide/encryption-at-rest.html

### D2. Privileged mode con cuidado
- Da al contenedor acceso a todos los dispositivos del host. Necesario para Docker en VPC y para la caché local de
  capas. Windows no lo admite.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html · caching-local.html

### D3. Docker server (servidor de imágenes gestionado)
- `environment.docker_server { compute_type, security_group_ids }`. Delega los `docker build` a un servidor con caché
  de capas persistente. Activo mientras hay builds, parado si no; se recicla a lo sumo al mes. El SG debe aceptar el
  puerto 9876 desde la VPC del proyecto. Se cobra aparte por segundo hasta deshabilitarlo; sin capa gratuita.
  Precio us-east-1: small 0,00003 USD/s (x86 y ARM), medium 0,00006, large 0,00012 (Price List `CodeBuild`).
- Si quita la necesidad de privileged y si admite arm64: **POR VERIFICAR** (el ejemplo es x86_64).
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker-server.html · pricing

### D4. Caché
- S3: compartida entre hosts; para dependencias pequeñas o medianas. Con `cache.key` (p. ej.
  `npm-$(codebuild-hash-files package-lock.json)`) y hasta 5 `fallback-keys`; cada clave crea una copia que no se
  actualiza. `cache_namespace` para compartir entre proyectos.
- Local: solo en el mismo host, *best effort*; modos `LOCAL_SOURCE_CACHE`, `LOCAL_DOCKER_LAYER_CACHE` (exige
  privileged, solo Linux), `LOCAL_CUSTOM_CACHE` (solo directorios; puede pisar directorios del código con el mismo
  nombre). **No funciona en VPC** ni en `2XLARGE`. Mala opción si los builds son poco frecuentes.
- Lambda no tiene caché.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/caching-s3.html ·
  https://docs.aws.amazon.com/codebuild/latest/userguide/caching-local.html

## E. Buildspec, artefactos y control

### E1. Estructura
- `version: 0.2` (todos los comandos en el mismo shell). Fases `install`, `pre_build`, `build`, `post_build`, cada
  una con `commands` y `finally`. `on-failure` (`ABORT`, `CONTINUE`, `RETRY-n`) **no funciona** en Lambda ni en
  capacidad reservada. Sin `run-as`, todo corre como root.
- `artifacts`: `files`, `base-directory`, `discard-paths`, `exclude-paths`, `name` (admite shell, p. ej.
  `$CODEBUILD_BUILD_NUMBER`), `secondary-artifacts`. El objeto S3 lleva `x-amz-meta-codebuild-buildarn` (trazabilidad
  del artefacto al build).
- `reports`: JUnit, Cobertura, etc.; máximo 5 grupos por proyecto.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html

### E2. Zip de una Lambda armado en Linux
- En Linux, `chmod +x run.sh` y `zip -r` guardan el modo Unix; `npm ci --omit=dev` compila dependencias nativas para
  Linux x86_64, igual que la Lambda. Artefacto `mi-app.zip` versionado (nombre con build o SHA) en S3 cifrado.
- La web (Vite) puede salir como `secondary-artifacts` hacia el bucket web; la invalidación de CloudFront es otro paso.
- `zip -X` quita campos extra, no el modo Unix. Un zip armado en Windows (`tar.exe`) no guarda el modo Unix.
- Fuente: build-spec-ref.html (artefactos y fuentes secundarias).

### E3. Batch builds con rol aparte
- Tipos: `build-graph` (dependencias), `build-list` (paralelo), `build-matrix`, `build-fanout`.
- El rol de batch (`StartBuild`, `StopBuild`, `RetryBuild`) debe ser distinto del rol del build; si no, un build
  podría lanzar otros y saltarse `restrictions` (`maximum_builds_allowed`, `compute_types_allowed`).
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/batch-build.html

### E4. Notificaciones
- Regla de EventBridge con `source = aws.codebuild`, `detail-type = "CodeBuild Build State Change"`,
  `build-status` `FAILED`/`STOPPED`, `project-name`; destino SNS con input transformer. Las fases (`CodeBuild Build
  Phase Change`) van en otra regla: combinarlas puede dejar de funcionar.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/sample-build-notifications.html

### E5. VPC
- Solo si el build necesita algo privado (migrar Aurora, endpoints solo VPC). Requiere subredes privadas con NAT
  (no vale el internet gateway: CodeBuild no asigna IP pública), varias AZ, SG sin entrada. No admite VPC compartidas.
  En VPC se pierde la caché local y Docker exige privileged.
- Fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html · caching-local.html

### E6. Terraform dentro de CodeBuild
- Patrón de AWS: proyectos `validate` (fmt -check, validate, checkov, trivy), `plan`, `apply` y `destroy`;
  Terraform 1.17.2 y proveedor AWS 6.x; descarga con `TF_VERSION` + `TF_SHA256` y el build se para si no coincide.
  El patrón no tiene aprobación manual y aplica solo: AWS lo limita a cuentas de prueba y a una cuenta/región.
- Aprobación: CodeBuild no la tiene. Opciones: acción de aprobación manual de CodePipeline (si nadie responde en
  7 días, falla) o *environments* de GitHub con revisores (skill `github`). Si el proyecto exige apply
  humano contra AWS real, esa regla manda («Antes de decidir» de `github`).
- Fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/create-a-ci-cd-pipeline-to-validate-terraform-configurations-by-using-aws-codepipeline.html ·
  https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html

## F. Recursos de Terraform (proveedor AWS 6.x)

| Recurso | Argumentos que importan | Notas |
|---|---|---|
| `aws_codebuild_project` | `service_role`, `environment { type, compute_type, image, privileged_mode, image_pull_credentials_type, environment_variable {type}, fleet, docker_server }`, `source { type, location, buildspec, auth, report_build_status, build_status_config, git_clone_depth }`, `secondary_sources`, `artifacts`, `cache`, `logs_config`, `vpc_config`, `encryption_key`, `build_timeout` (5-2160, def. 60), `queued_timeout` (5-480, def. 480), `concurrent_build_limit`, `project_visibility` (def. PRIVATE), `auto_retry_limit` (def. 0), `build_batch_config` | `build_timeout` y `queued_timeout` no aplican a Lambda. `logs_config.s3_logs.encryption_disabled` def. false. `image_pull_credentials_type` def. `CODEBUILD`; `SERVICE_ROLE` para ECR privado o de otra cuenta. `artifacts.packaging = "NONE"` explícito evita un diff perpetuo |
| `aws_codebuild_webhook` | `project_name`, `build_type`, `filter_group { filter { type, pattern, exclude_matched_pattern } }`, `pull_request_build_policy { requires_comment_approval, approver_roles }`, `scope_configuration`, `manual_creation` | Exporta `secret`, `payload_url` y `url`; `secret` solo se fija al crear y no vuelve por la API en todas las fuentes. Si el estado lo marca sensible: **POR VERIFICAR** (la página no lo dice). Sin credencial previa falla con "Could not find access token" |
| `aws_codebuild_source_credential` | `auth_type` (`CODECONNECTIONS`, `SECRETS_MANAGER`, `PERSONAL_ACCESS_TOKEN`, `BASIC_AUTH`), `server_type`, `token` | Con PAT, el token queda en el estado (la página no lo dice; asumir que sí). Usar CODECONNECTIONS |
| `aws_codebuild_fleet` | `base_capacity`, `compute_type`, `environment_type`, `overflow_behavior`, `scaling_configuration`, `vpc_config`, `fleet_service_role`, `image_id`, `compute_configuration` | Cobro continuo |

Fuente: https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/codebuild_project.html.markdown
y las páginas hermanas `codebuild_webhook`, `codebuild_source_credential`, `codebuild_fleet`.

## G. Cómo comparar con GitHub Actions + OIDC

Un motivo habitual para elegir CodeBuild es no sumar otra plataforma ni otro modelo de secretos. La
columna de Actions es un resumen: el detalle y sus fuentes están en la skill `github` (references/actions.md).

| Criterio | CodeBuild (proyecto por cuenta) | Runner de GHA en CodeBuild | GitHub Actions + OIDC |
|---|---|---|---|
| Credenciales AWS | Rol de servicio del proyecto | Rol del proyecto | Rol asumido por OIDC (trust con `aud` y `sub`) |
| Dónde vive la lógica | buildspec (en línea/S3) | workflow en GitHub | workflow en GitHub |
| Aprobación por entorno | No nativa: CodePipeline (falla a los 7 días) | *environments* de GitHub | *environments* de GitHub (disponibilidad según plan y visibilidad: `github`) |
| arm64 nativo y Docker | Sí (EC2) | Sí (EC2) | Runners arm64 de GitHub (`github`, actions.md, "Límites y costo") |
| Costo | general1.small 0,005 USD/min; arm1.small 0,0034; capa gratuita 100 min | Minutos de CodeBuild | Minutos de GitHub en privados (`github`, actions.md, "Límites y costo") |
| Superficie nueva | Conexión + webhook por cuenta | Conexión + webhook + etiqueta | Proveedor OIDC + trust por cuenta |
| Prueba en local | El buildspec en la misma imagen con `docker run` | No | Ver `github` |
