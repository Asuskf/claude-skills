# Fuentes leídas

Leídas el 2026-11-21, versión `.md` de docs.aws.amazon.com cuando existía. Lo que no se pudo leer se anota al final.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-compute-types.html | Build environment compute modes and types | Modos EC2/Lambda, tamaños on-demand y reservados (ARM y Linux), caché de la imagen mayor, imagen propia hasta 50 GB, Docker en VPC exige privileged | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-available.html | Docker images provided by CodeBuild | Imágenes soportadas en caché; usar la versión mayor | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/ec2-compute-images.html | EC2 compute images | Identificadores AL2023 x86_64 5.0/6.0, aarch64 3.0/4.0, Ubuntu 7.0/8.0; alias `amazonlinux` | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/lambda.html | Run builds on AWS Lambda compute | Herramientas incluidas, regiones, todas las limitaciones (15 min, sin Docker/VPC/caché/root) | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/fleets.html | Run builds on reserved capacity fleets | Cobro continuo, caché compartida entre proyectos, attribute-based compute, regiones, limitaciones | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html | Build specification reference | Sintaxis 0.2, env (variables, parameter-store, secrets-manager, exported-variables), enmascarado, on-failure, finally, runtime-versions, artifacts, reports, cache | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/build-env-ref-env-vars.html | Environment variables in build environments | Variables `CODEBUILD_*` (webhook, actor, SHA), aviso sobre secretos en variables | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/webhooks.html | Use webhooks with AWS CodeBuild | Buenas prácticas: ACTOR_ACCOUNT_ID, FILE_PATH, proyectos separados prueba/despliegue, buildspec en línea o S3 | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/github-webhook.html | GitHub webhook events | Eventos, filtros, RE2, OR/AND de grupos, FILE_PATH 100 archivos | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/pull-request-build-policy.html | Pull request comment approval | `requiresCommentApproval`, `approverRoles`, comentario `/codebuild_run(<sha>)`, defecto ALL_PULL_REQUESTS | 2026-11-21 |
| https://aws.amazon.com/security/security-bulletins/2026-002-AWS | Bulletin 2026-002: Unanchored ACCOUNT_ID webhook filters | Incidente por regex sin anclar; recomendación de auditar filtros y usar la política de PR | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/connections-github-app.html | GitHub App connections | CodeConnections, permisos del rol, `import-source-credentials --auth-type CODECONNECTIONS`, problemas de UAT | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/action-runner.html | Configure a CodeBuild-hosted GitHub Actions runner | Etiqueta `runs-on`, overrides, buildspec ignorado, runner efímero, Terraform del webhook `WORKFLOW_JOB_QUEUED` | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-service-role.html | Allow CodeBuild to interact with other AWS services | Política mínima de ejemplo, riesgo de escalar privilegios, condiciones `aws:SourceAccount`/`aws:SourceArn` | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/cross-service-confused-deputy-prevention.html | Cross-service confused deputy prevention | `aws:SourceArn` = ARN del proyecto, ejemplo de confianza | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/vpc-support.html | Use AWS CodeBuild with Amazon VPC | Casos de uso, NAT obligatorio, subredes privadas, SG sin entrada, sin VPC compartidas | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker.html | Publish Docker image to Amazon ECR sample | Buildspec de login/build/push, permisos ECR del rol | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/sample-docker-server.html | Docker image build server sample | `dockerServer`, ciclo de vida del servidor, SG puerto 9876 | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/build-caching.html | Cache builds to improve performance | Tipos S3/local; privileged para caché de capas | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/caching-local.html | Local caching | Modos, best effort, no en VPC ni 2XLARGE | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/caching-s3.html | Amazon S3 caching | Claves dinámicas, `codebuild-hash-files`, fallback, `cacheNamespace` | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/public-builds.html | Get public build project URLs | Qué expone un proyecto público, avisos | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/security-encryption.html | Data encryption | Cifrado por defecto con claves AWS, CMK, `CODEBUILD_KMS_KEY_ID` | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/setting-up-kms.html | Encrypt build outputs using a customer managed key | Sentencias de la política de clave con `kms:ViaService` | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/batch-build.html | Run builds in batches | Tipos de batch, rol aparte y restricciones | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/sample-build-notifications.html | Build notifications sample | Patrones de EventBridge de estado y de fase, SNS, input transformer | 2026-11-21 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/limits.html | Quotas for AWS CodeBuild | Timeouts, concurrencia por tipo, proyectos, VPC, flotas, reportes, historial | 2026-11-21 |
| https://aws.amazon.com/codebuild/pricing/ | AWS CodeBuild pricing | Capa gratuita, mínimo de 60 min en reservados, 0,005 USD/min general1.small (de un ejemplo); el resto no se pudo leer | 2026-11-21 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/create-a-ci-cd-pipeline-to-validate-terraform-configurations-by-using-aws-codepipeline.html | Create a CI/CD pipeline to validate Terraform configurations | Etapas validate/plan/apply/destroy, TF 1.17.2 con SHA256, sin aprobación, una cuenta | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/codebuild_project.html.markdown | aws_codebuild_project | Argumentos y valores por defecto | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/codebuild_webhook.html.markdown | aws_codebuild_webhook | filter_group, pull_request_build_policy, atributos exportados | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/codebuild_source_credential.html.markdown | aws_codebuild_source_credential | auth_type, una credencial por servidor y región | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/codebuild_fleet.html.markdown | aws_codebuild_fleet | Argumentos de la flota | 2026-11-21 |

### Revisión del 2026-11-28 (refinamiento)

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/codebuild/latest/userguide/available-runtimes.html | Available runtimes | Node.js 22/24/26 (24 por defecto) en AL2023 5.0/6.0, aarch64 3.0/4.0 y Ubuntu 7.0/8.0; imágenes Lambda con Node hasta 22; sin Terraform | 2026-11-28 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/pull-request-build-policy.html | Pull request comment approval | Releída: activa por defecto en proyectos nuevos; aprobadores por defecto ADMIN, MAINTAIN, WRITE | 2026-11-28 |
| https://docs.aws.amazon.com/codebuild/latest/APIReference/API_ProjectSource.html | ProjectSource | Un build de webhook siempre reporta su estado; reportar exige escritura; `buildStatusConfig` | 2026-11-28 |
| https://docs.aws.amazon.com/dtconsole/latest/userguide/connections-create-github.html | Create a connection to GitHub | Conexión por CLI/IaC nace `PENDING`; hace falta dueño de la org; un App para todas las conexiones | 2026-11-28 |
| https://docs.aws.amazon.com/AmazonECR/latest/userguide/encryption-at-rest.html | ECR encryption at rest | Grants de ECR sobre la CMK; permisos KMS solo para crear/borrar el repo | 2026-11-28 |
| https://docs.aws.amazon.com/codepipeline/latest/userguide/approvals.html | Manual approval action | Aprobación manual; sin respuesta en 7 días, falla | 2026-11-28 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/limits.html | Quotas for AWS CodeBuild | Releída: sin cambios en timeouts, concurrencia (1; 2XLarge y GPU 0), 5000 proyectos, VPC, flotas | 2026-11-28 |
| https://aws.amazon.com/codebuild/pricing/ | AWS CodeBuild pricing | Releída: la tabla sigue sin cargar; capa gratuita y ejemplos (0,005 USD/min small, 0,003 reservada) | 2026-11-28 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/CodeBuild/current/us-east-1/index.json | Price List API, CodeBuild us-east-1 (pub. 2026-09-11) | Precios por minuto EC2 (general1/arm1), por segundo Lambda y Docker server, reservada x86/arm small | 2026-11-28 |
| registry `codebuild_project` y `codebuild_webhook` (URLs de arriba) | Proveedor AWS | Releídos: `queued_timeout` def. 480, `auto_retry_limit`, `build_status_config`; `pull_request_build_policy` opcional sin defecto documentado; `secret` solo al crear | 2026-11-28 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/lambda-compute-images.html | Lambda compute images | Imágenes nodejs22, nodejs24 y nodejs26 | 2026-12-22 |
| https://docs.aws.amazon.com/codebuild/latest/userguide/lambda-microvm.html | Lambda MicroVM compute | Tipo de entorno `ARM_LAMBDA_MICROVM` | 2026-12-22 |

## No leído o incompleto

- `security-best-practices.html` (la URL del encargo): el `.md` dio 404 y el `.html` llegó vacío. Sus temas se
  cubrieron con webhooks, pull-request-build-policy, setting-up-service-role, public-builds y el boletín 2026-002.
- Blog "Implementing defense-in-depth security for AWS CodeBuild pipelines"
  (https://aws.amazon.com/blogs/security/implementing-defense-security-for-aws-codebuild-pipelines): el cuerpo no se
  descargó.
- `docker-server.md` dio 404; se usó `sample-docker-server`.
- Precios por tipo de cómputo: la tabla de la página de precios no carga; se tomaron de la Price List API (2026-11-28).
- Ninguna página contenía instrucciones dirigidas al agente.
