---
name: aws-codebuild
description: Especialista en AWS CodeBuild. Úsala al crear o revisar un aws_codebuild_project, aws_codebuild_webhook, aws_codebuild_source_credential o aws_codebuild_fleet, un buildspec, el rol de un proyecto o la conexión CodeConnections; al sumar plan de Terraform por PR con rol por cuenta o apply con aprobación, un zip para Lambda armado en Linux, una imagen arm64 con push a ECR o un build pesado (p. ej. un servidor de juego). Se dispara con "el proyecto de PR falla", "el PR no muestra el check", "buildspec", "webhook de PR", "PR desde un fork", "/codebuild_run", "ACTOR_ACCOUNT_ID", "pull_request_build_policy", "la conexión quedó PENDING", "CodeBuild o GitHub Actions", "runner de GitHub Actions en CodeBuild", "modo privilegiado", "docker build arm64", "push a ECR desde CI", "caché de CodeBuild", "Lambda compute", "flota reservada", "secretos en el buildspec", "plan guardado en CI", "cuánto cuesta CodeBuild". OIDC y Actions van en la skill github.
---

# AWS CodeBuild

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-codebuild.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Índice. El detalle y la fuente de cada práctica están en [references/practicas.md](references/practicas.md):
§A cómputo e imagen, §B GitHub y webhooks, §C rol, secretos y cifrado, §D Docker/ECR/caché, §E buildspec y
Terraform, §F recursos del proveedor, §G comparación con Actions. Páginas leídas: [references/fuentes.md](references/fuentes.md).

Skills vecinas (enlaza, no copies):
- `github`: OIDC, workflows y *environments* de Actions, rulesets que exigen el check y CODEOWNERS.
- `terraform-aws` / `terraform-core`: el pipeline de Terraform, el plan guardado (`-out`) y tflint.
- `aws-iam-kms-secrets`: la CMK y los roles; `aws-s3`: el bucket de artefactos.
- `aws-gamelift-servers` (build de un servidor de juego), `aws-lambda` (zip de una función).
- `aws-observabilidad-costos`: el SNS de alarmas al que irían los fallos de build.

## Casos de uso típicos

| Caso | Cómo encaja en CodeBuild | Alternativa | Lo que pesa |
|---|---|---|---|
| Checks de PR (lint, tests, `terraform validate`) | Proyecto de PR sin permisos de escritura, buildspec en línea (§B5-B6) | GitHub Actions (`github`) | Una plataforma menos si el resto ya vive en AWS |
| `plan` por PR por cuenta | Proyecto por cuenta con rol de solo lectura + estado (§B6) | Actions + OIDC (`github`) | El plan ejecuta código del PR |
| Apply con aprobación | Plan guardado como artefacto cifrado y apply de ese archivo (§E6) | Apply humano | CodeBuild no aprueba: CodePipeline (aprobación manual, falla a los 7 días) o *environments* de GitHub |
| Imagen arm64 a ECR | `ARM_CONTAINER` + `amazonlinux-aarch64-standard`, privileged, push con tag nuevo (§D1) | `docker buildx` local con emulación; runner arm64 de Actions (`github`) | Build nativo; imágenes pesadas: caché de capas o Docker server (§D3-D4) |
| Build con un motor de juego | Imagen propia con el editor (hasta 50 GB) y zip versionado en S3 | Compilar en la máquina con licencia | Licencia del motor en CI y tamaño: **POR VERIFICAR** (fuera de la doc de AWS) |

## Buenas prácticas

1. **Un proyecto por nivel de confianza.** El de PR no escribe; el que despliega solo lo disparan actores de
   confianza. (§B6; fuente: https://docs.aws.amazon.com/codebuild/latest/userguide/webhooks.html)
2. **`ACTOR_ACCOUNT_ID` con regex anclada** (`^(111|222)$`, RE2, sin lookahead). Sin anclar dio acceso de
   administrador en repos de AWS. (§B3; https://aws.amazon.com/security/security-bulletins/2026-002-AWS)
3. **`pull_request_build_policy` explícito en `ALL_PULL_REQUESTS`.** Es el defecto de proyectos nuevos, con
   aprobadores ADMIN, MAINTAIN y WRITE; otro autor necesita `/codebuild_run(<sha>)`. (§B4; pull-request-build-policy.html)
4. **Buildspec en línea o en S3**, nunca leído del PR. Si vive en el repo, excluirlo con `FILE_PATH`
   (solo mira 100 archivos). (§B5; webhooks.html, github-webhook.html)
5. **`plan` también ejecuta código del PR** (`data "external"`, proveedores): rol de solo lectura, sin
   `GetSecretValue`, y solo para actores de confianza. Razonamiento propio sobre la práctica 1. (§B6)
6. **Rol mínimo con `aws:SourceArn` = ARN del proyecto.** La política de ejemplo de AWS usa `Resource: "*"`:
   acotarla. (§C1; setting-up-service-role.html, cross-service-confused-deputy-prevention.html)
7. **Secretos solo por `parameter-store` / `secrets-manager`.** `PLAINTEXT` se ve en consola; el enmascarado solo
   tapa el valor exacto (un base64 sale en claro). (§C2; build-spec-ref.html)
8. **GitHub por CodeConnections**, no PAT. El ARN no es secreto. La conexión nace `PENDING` hasta que una persona
   la completa en la consola, y un mismo GitHub App sirve a todas las conexiones. (§B1; connections-github-app.html)
9. **Imagen fijada.** Las curadas, por versión mayor (en caché, arrancan antes) y con `runtime-versions`. Las de
   un registro público, por tag exacto o digest. (§A3; build-env-ref-compute-types.html, available-runtimes.html)
10. **Lambda compute para lo corto y sin Docker**; EC2 para Docker, VPC, caché o más de 15 min;
    `ARM_LAMBDA_MICROVM` si basta Docker en ARM hasta 8 h, sin VPC. (§A1-A2; lambda.html, lambda-microvm.html)
11. **Privileged solo en el proyecto que hace `docker build`.** Da acceso a todos los dispositivos del host.
    (§D2; build-caching.html)
12. **Push a ECR acotado al repositorio**; `GetAuthorizationToken` en `*`. El rol no necesita KMS para el push:
    ECR usa sus *grants*. Con IMMUTABLE, tag nuevo por build. (§D1; sample-docker.html, ECR encryption-at-rest.html)
13. **`encryption_key` = CMK** en artefactos, caché y logs S3. El plan guardado lleva secretos en claro.
    (§C3; security-encryption.html, setting-up-kms.html)
14. **`project_visibility = "PRIVATE"`.** Hacerlo público expone todos los logs y artefactos, también los viejos.
    (§C4; public-builds.html)
15. **VPC solo si el build necesita algo privado.** Exige subred privada con NAT. (§E5; vpc-support.html)
16. **Batch builds con su propio rol** y `restrictions`. (§E3; batch-build.html)
17. **Fallos por EventBridge al SNS de alarmas** (`CodeBuild Build State Change`, `FAILED`/`STOPPED`). Estado y fase
    en reglas separadas. (§E4; sample-build-notifications.html)
18. **Herramientas descargadas con versión y SHA256 fijos** (Terraform, tflint, gitleaks). (§E6; patrón Terraform
    de AWS Prescriptive Guidance)
19. **El estado del build llega solo al PR** cuando lo dispara un webhook; para que bloquee el merge hay que
    exigirlo en un ruleset (práctica 2 de `github`). (§B8; API_ProjectSource.html)

## Cuotas, límites y costos

| Dato | Valor | Fuente |
|---|---|---|
| Timeout de build | 5 a 2160 min; defecto Terraform 60 | limits.html, registry |
| `queued_timeout` | 5 a 480 min, defecto 480 | registry codebuild_project |
| Builds concurrentes por tipo (Linux/ARM Small a XLarge, Lambda) | 1 por defecto, ajustable | limits.html |
| Linux/2XLarge y GPU | 0 por defecto | limits.html |
| Lambda compute | 1-10 GB RAM, 10 GB de disco, máx. 15 min, sin Docker/VPC/caché | lambda.html |
| Linux/ARM Small | 4 GiB, 2 vCPU, 64 GB | compute-types |
| Imagen propia | hasta 50 GB sin comprimir | compute-types |
| Proyectos por región | 5000 (ajustable) | limits.html |
| Reportes | 5 por proyecto; 30 días | limits.html |
| Historial de builds | 1 año | limits.html |
| VPC | 16 subredes, 5 SG | limits.html |
| Flotas reservadas | 10 por cuenta; mínimo de 60 min por instancia | limits.html, pricing |
| Capa gratuita (no caduca) | 100 min/mes general1.small o arm1.small; 6000 s/mes Lambda 1 GB | pricing |
| EC2 on-demand us-east-1 (USD/min) | general1 small 0,005 · medium 0,01 · large 0,02; arm1 small 0,0034 · medium 0,007 · large 0,015 | Price List `CodeBuild` (pub. 2026-09-11) |
| Lambda us-east-1 (USD/s) | 1 GB: arm 0,00001, x86 0,00002; se dobla con cada tamaño (10 GB: 0,0001 / 0,0002) | Price List |
| Reservada us-east-1 (USD/min) | x86 g1.small 0,003; arm g1.small 0,00204, cobrada mientras exista | Price List |
| Docker server us-east-1 | small 0,00003 USD/s mientras está activo; sin capa gratuita | Price List, pricing |

Orden de magnitud: un build de 5 min en general1.small cuesta 0,025 USD fuera de la capa gratuita.

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| Webhook de PR en el proyecto que aplica o escribe el estado | Proyecto aparte de solo lectura (práctica 1) |
| `ACTOR_ACCOUNT_ID` sin `^...$`, o la política de PR en `DISABLED` | Regex anclada (con `validation` en la variable) y `ALL_PULL_REQUESTS` explícito |
| Buildspec leído del repo del PR | `source.buildspec = file(...)` en línea |
| Tokens en `environment_variable` `PLAINTEXT` o en el buildspec | `SECRETS_MANAGER` / `PARAMETER_STORE` con el rol acotado |
| `privileged_mode = true` "por si acaso" | Solo en el proyecto de `docker build` |
| Proyecto en VPC sin NAT | Sin VPC, salvo que necesite un recurso privado |
| Lambda compute para `docker build` o un `plan` largo | EC2 (`LINUX_CONTAINER` / `ARM_CONTAINER`) o `ARM_LAMBDA_MICROVM` |
| `PUBLIC_READ` con planes o logs | `PRIVATE` (defecto) |
| Apply desde CI sin aprobación | Apply humano o con aprobación explícita («Antes de decidir» de `github`) |
| Subir siempre el artefacto a una clave fija (`.../latest.zip`) | Clave por versión o `object_version` |
| Imagen con tag móvil (`node:24-bookworm`) | Tag exacto o `@sha256:` del digest |

## Checklist de revisión

- [ ] La confianza del rol lleva `aws:SourceArn` = ARN del proyecto y `aws:SourceAccount`.
- [ ] `terraform plan` del módulo: ninguna política con `Resource: "*"`, salvo `ecr:GetAuthorizationToken`.
- [ ] Cada webhook tiene `EVENT`, `ACTOR_ACCOUNT_ID` anclado y `pull_request_build_policy` = `ALL_PULL_REQUESTS`.
- [ ] `source.buildspec` sale de un archivo controlado por la infraestructura, no de una ruta del repo del PR.
- [ ] Un `grep` de `PLAINTEXT`, `token` y `password` en los buildspecs y el HCL del CI no muestra valores.
- [ ] `source.auth.type = "CODECONNECTIONS"`; la conexión está `AVAILABLE` en la cuenta.
- [ ] `privileged_mode = true` solo donde el buildspec corre `docker build`.
- [ ] `encryption_key` = la CMK del proyecto; ningún `encryption_disabled = true`.
- [ ] `project_visibility = "PRIVATE"` y `badge_enabled` ausente o `false`.
- [ ] `build_timeout`, `queued_timeout` y `concurrent_build_limit` explícitos; log group con retención.
- [ ] Cada imagen y herramienta con versión exacta; las descargas con `sha256sum -c`.
- [ ] Existe la regla EventBridge `FAILED`/`STOPPED` hacia el SNS de alarmas.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.

## Probar sin AWS

- Un emulador de AWS puede crear y releer proyectos, roles y log groups, pero no ejecuta builds ni habla con
  GitHub: apaga los webhooks ahí. `artifacts.packaging = "NONE"` explícito evita un diff perpetuo.
- El buildspec se prueba a mano en la misma imagen (`docker run` sobre una copia limpia del repo). Webhook, conexión
  y push a ECR solo se prueban en una cuenta real.
