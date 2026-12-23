# Fuentes leídas

Todas completas salvo donde se indica. Las páginas del registry se leyeron por su API pública
(`registry.terraform.io/v2/provider-docs/<id>`, versión 6.73.0), porque la web es una SPA.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/introduction.html | Best practices for using the Terraform AWS Provider | Alcance (Terraform >= 1.11, proveedor 6.x) y tabla de contenidos | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/security.html | Security best practices | Mínimo privilegio, credenciales temporales, OIDC, permisos del estado, secretos (ephemeral, write-only, gestionados), escaneo, drift, policy as code, allowed_account_ids | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/backend.html | Backend best practices | Backend S3, use_lockfile, migración desde DynamoDB, KMS, versionado, backend por entorno, CloudTrail y alertas sobre .tflock | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html | Best practices for code base structure and organization | Estructura de repo, variables/outputs, required_providers, region por recurso, nombres, attachment resources, default_tags, fuentes de módulos, fmt/validate/tflint, moved/import/removed/query | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/best-practices-for-testing.html | Best practices for testing | validation/conditions/check, terraform test, mock_provider, mock_ephemeral, expect_failures, integración | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/version.html | Best practices for AWS Provider version management | Lock file, -lockfile=readonly, providers lock, TFLint, Dependabot/Renovate, subida mayor en pasos | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/community.html | Best practices for community modules | Fuentes confiables, fijar versión o SHA | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/test-aws-infra-localstack-terraform.html | Test AWS infrastructure by using LocalStack and Terraform Tests | terraform test contra emulador en Docker, workflow de CI, no modo privilegiado | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs | AWS Provider (overview) | Orden de credenciales, argumentos del provider (allowed_account_ids, assume_role, default_tags, ignore_tags, insecure, skip_*, max_retries 25, retry_mode) | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/enhanced-region-support | Enhanced Region Support | region por recurso, reemplazo al cambiar, import @region, migración, recursos globales | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/version-6-upgrade | Version 6 Upgrade Guide | Requisitos de subida, aws_region.region, bucket_region, cambios por recurso (WAF Bot Control, user_data, flow_log, guardduty) | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/resource-tagging | Resource Tagging | tags, ignore_changes, ignore_tags, *_tag, default_tags y tags_all | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/custom-service-endpoints | Custom Service Endpoint Configuration | Orden de resolución de endpoints, AWS_ENDPOINT_URL, soporte "best effort", ejemplos locales (tabla de servicios ojeada) | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/ephemeral-resources/secretsmanager_secret_version | Ephemeral: aws_secretsmanager_secret_version | Lectura de secretos sin estado, version_stage | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/secretsmanager_secret_version | Resource: aws_secretsmanager_secret_version | secret_string_wo y _wo_version, versión fija vs rotación, import con identity | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/dynamodb_table | Resource: aws_dynamodb_table | Solo argumentos: deprecación de hash_key/range_key en GSI a favor de key_schema (lectura parcial) | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/data-sources/region | Data Source: aws_region | `name` e `id` deprecados, usar `region` (v6.73.0, por la API del registry) | 2026-11-21 |
| https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md | CHANGELOG del proveedor AWS | Fechas de 6.70.0 a 6.74.0; 6.74.0 sin cambios incompatibles ni deprecaciones, avisos de `tags_all`, `tags` en data sources y `cluster_members`; error TLS de 6.71/6.72 (Go 1.27.3) corregido en 6.73.0; `aws_lambdaweb_*` desde 6.72.0; sin `metadata_configuration` para el runtime de AgentCore | 2026-11-28 |
| https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/index.html.markdown | AWS Provider (overview, fuente del registry) | `allowed_account_ids`/`forbidden_account_ids` excluyentes, orden de búsqueda de la cuenta, `max_retries` 25, `retry_mode`, argumentos de `assume_role`, orden de credenciales | 2026-11-28 |
| https://github.com/hashicorp/terraform-provider-awscc/blob/main/docs/index.md | AWS Cloud Control provider (awscc) | Generado de esquemas de CloudFormation, Cloud Control API, argumentos del proveedor; no documenta `default_tags` ni `allowed_account_ids` | 2026-11-28 |
| https://aws.amazon.com/cloudtrail/pricing/ | AWS CloudTrail pricing | Data events: 0,10 USD por 100 000, sin capa gratuita | 2026-11-28 |
| https://aws.amazon.com/s3/pricing/ · https://aws.amazon.com/kms/pricing/ | Amazon S3 pricing · AWS KMS pricing | S3 Standard (GB-mes, PUT, GET) y KMS (CMK, solicitudes); tomados de una tabla interna de precios que cita estas URLs | 2026-11-28 |
| https://github.com/hashicorp/terraform-provider-aws/releases | Releases del proveedor AWS | 6.75.0 (2026-12-03): `aws_ebs_encryption_by_default` usa la región como `id` | 2026-12-22 |

Intentos fallidos: `prescriptive-guidance/latest/secure-sensitive-data-secrets-manager-terraform/introduction.md`
(404) y el blog "Terraform CI/CD and testing on AWS with the new Terraform Test Framework" (no se pudo extraer el
cuerpo). No se usaron.

Revisión 2026-11-21: se releyeron (fecha nueva) backend.md, security.md y best-practices-for-testing.md de PG, y del
registry 6.73.0 el overview, enhanced-region-support, version-6-upgrade y resource-tagging, para contrastar 13
afirmaciones. Todas coinciden.

Refinamiento 2026-11-28: las páginas del proveedor se leyeron en el repositorio de HashiCorp (de ahí sale el
registry, que no se lee sin JavaScript), como ya hicieron dynamodb y deteccion. `awscc` es de
`github.com/hashicorp`, fuera de la lista estricta del encargo; se usó por el mismo motivo y lo cita también
`aws-gamelift-servers`. El post del blog de DevOps de AWS sobre `awscc` no devolvió el cuerpo.

Contenido sospechoso: ninguna página contenía instrucciones dirigidas a un agente.
