# Fuentes leídas

Todas leídas completas (la de data events en dos tramos) el 2026-11-20. Las de docs.aws.amazon.com se leyeron en
su versión `.md`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html | Security best practices in AWS CloudTrail | Trail multirregión, validación, bucket dedicado, SSE-KMS y AES256, SourceArn, MFA delete vs lifecycle, limitar AWSCloudTrail_FullAccess | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html | Validating CloudTrail log file integrity | Digests horarios firmados, carpeta aparte, validar con CLI | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html | Encrypting CloudTrail log files ... with AWS KMS keys | SSE-S3 sin clave, doble permiso para leer, misma región, Bucket Keys | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-kms-key-policy-for-cloudtrail.html | Configure AWS KMS key policies for CloudTrail | Statements GenerateDataKey*, DescribeKey, Decrypt con condiciones | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html | Amazon S3 bucket policy for CloudTrail | Política con aws:SourceArn, Requester Pays, reintento de 30 días con cargo | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html | Logging data events | Selectores básicos vs avanzados, campos, límites, bucle recursivo, aviso de nuevos eventos S3 en 12-2026 | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html | Managing CloudTrail trail costs | Primera copia gratis, copias extra, excluir KMS y RDS Data API | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/send-cloudtrail-events-to-cloudwatch-logs.html | Sending events to CloudWatch Logs | Rol y política mínima, latencia, límite de 256 KB | 2026-11-20 |
| https://aws.amazon.com/cloudtrail/pricing/ | AWS CloudTrail pricing | Precios de copias extra, data events, Insights, Lake | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-features-activation-model.html | Feature names for protection plans in GuardDuty API | Fuentes base vs features | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-feature-object-api-changes-march2023.html | GuardDuty API changes in March 2023 | Tabla dataSources → features, nombres de features | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html | Processing GuardDuty findings with Amazon EventBridge | Esquema del evento, frecuencia, patrón por severidad, input transformer, 90 días | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/monitoring_costs.html | Monitoring GuardDuty Usage and Estimating Costs | Métricas AWS/GuardDuty, prueba de 30 días, filtros no afectan | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/rds-protection.html | GuardDuty RDS Protection | Versiones de Aurora PostgreSQL, login y datos, aprendizaje de 2 semanas | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/lambda-protection.html | GuardDuty Lambda Protection | Logs de red de Lambdas en VPC y fuera, cobro por GB | 2026-11-20 |
| https://docs.aws.amazon.com/guardduty/latest/ug/s3-protection.html | GuardDuty S3 Protection | Data events sin activarlos en el trail, Extended Threat Detection | 2026-11-20 |
| https://aws.amazon.com/guardduty/pricing/ | Amazon GuardDuty pricing | Precios us-east-1 por fuente y plan | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html | Introduction to AWS Security Hub CSPM | Alcance, solo hallazgos posteriores y por región, prueba gratis | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html | Enabling and configuring AWS Config for Security Hub CSPM | Config obligatorio, reintentos, globales en una región, ResourceCompliance, Config.1 | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html | AWS Foundational Security Best Practices standard | Lista de controles de FSBP | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html | Security Hub CSPM controls for AWS CloudTrail | CloudTrail.1-.10: severidad y qué evalúan | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/guardduty-controls.html | Security Hub CSPM controls for Amazon GuardDuty | GuardDuty.1-.13: severidad y qué evalúan | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-cwe-integration-types.html | Security Hub CSPM event types in EventBridge | Findings - Imported, Custom Action, Insight Results | 2026-11-20 |
| https://aws.amazon.com/security-hub/pricing/ | AWS Security Hub pricing | Modelo nuevo por recurso; sin precio por check de CSPM visible | 2026-11-20 |

Revisión de hechos del 2026-11-21 (relectura de las de arriba marcadas con *, y páginas nuevas):

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| * https://aws.amazon.com/guardduty/pricing/ | Amazon GuardDuty pricing | Precios us-east-1 confirmados; RDS 0,25 USD por ACU al mes | 2026-11-21 |
| * https://aws.amazon.com/cloudtrail/pricing/ | AWS CloudTrail pricing | Copia extra 2,00, data events 0,10, Insights 0,35 por 100 000 | 2026-11-21 |
| * https://aws.amazon.com/security-hub/pricing/ | AWS Security Hub pricing | Essentials por unidad de recurso, ejemplo 3,75 USD; sin precio por check | 2026-11-21 |
| * https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html | Processing GuardDuty findings with EventBridge | 90 días, esquema, plantilla de una línea, frecuencias | 2026-11-21 |
| * https://docs.aws.amazon.com/guardduty/latest/ug/rds-protection.html | GuardDuty RDS Protection | Versiones login/datos, prueba de datos aparte, no se apaga sola | 2026-11-21 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html | Enabling and configuring AWS Config for Security Hub CSPM | Grabador vinculado con el nuevo Security Hub, reintentos, Config.1 | 2026-11-21 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html | FSBP standard | CloudTrail.6/.7/.9 y GuardDuty.4 no están en FSBP | 2026-11-21 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html | CloudTrail controls | CloudTrail.6/.7 son CIS; .9 de etiquetado | 2026-11-21 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/guardduty-controls.html | GuardDuty controls | GuardDuty.1 recomienda todas las regiones; .4 de etiquetado | 2026-11-21 |
| * https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html | Logging data events | 1-5 selectores, 250 recursos, `RecursiveLogging`, 21-12-2026 | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/guardduty_detector_feature.html.markdown | Resource aws_guardduty_detector_feature | Argumentos, nombres (AI_PROTECTION, RDS_DATA_RISK), destruir no apaga | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/guardduty_detector.html.markdown | Resource aws_guardduty_detector | `datasources` obsoleto, valores de frecuencia | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/cloudtrail.html.markdown | Resource aws_cloudtrail | `kms_key_id` ARN, `:*` en log group, valores por defecto | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/securityhub_account.html.markdown | Resource aws_securityhub_account | `enable_default_standards` por defecto `true` | 2026-11-21 |

Refinamiento del 2026-11-28 (relecturas marcadas con *, y páginas nuevas):

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| * https://aws.amazon.com/cloudtrail/pricing/ | AWS CloudTrail pricing | Sin cambios: 2,00 copia extra, 0,10 data events "delivered", Insights 0,35 (gestión) y 0,03 (datos) por 100 000 | 2026-11-28 |
| * https://aws.amazon.com/guardduty/pricing/ | Amazon GuardDuty pricing | Tramos Flow Logs/DNS (1,00/0,50/0,25) y S3 (0,80/0,40); RDS login 0,25 por ACU; datos sin tarifa por ACU; prueba también por plan nuevo | 2026-11-28 |
| * https://aws.amazon.com/security-hub/pricing/ | AWS Security Hub pricing | Essentials por unidad (ejemplo 3,75), pesos EC2/Lambda/ECR/IAM, CSPM sin precio por check | 2026-11-28 |
| https://aws.amazon.com/config/pricing/ | AWS Config pricing | 0,003 por elemento continuo, 0,012 diario, 0,001 por evaluación de regla | 2026-11-28 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html | FSBP standard | Lista completa: Config.1, CloudTrail.1/.2/.4/.5, GuardDuty.1/.5-.13, Inspector.1-.4, Macie.1/.2, APIGateway.8/.9 | 2026-11-28 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html | CloudTrail controls | CloudTrail.5 media, falla con `CloudWatchLogsLogGroupArn` vacío; admite otra solución | 2026-11-28 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/guardduty-controls.html | GuardDuty controls | GuardDuty.1-.13 sin cambios; .12 y .13 media, el resto de planes alta | 2026-11-28 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/config-controls.html | Config controls | Config.1 crítico, rol vinculado `AWSServiceRoleForConfig`, `includeConfigServiceLinkedRoleCheck` | 2026-11-28 |
| * https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html | Enabling and configuring AWS Config for Security Hub CSPM | Grabador `AWSConfigurationRecorderForSecurityHubCSPM`, reintentos, ResourceCompliance, daily vs continuo | 2026-11-28 |
| * https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html | Logging data events | `RecursiveLogging`, eventos nuevos de S3 desde el 21-12-2026, 500 valores sin comodines (primeros 100 000 caracteres) | 2026-11-28 |
| * https://docs.aws.amazon.com/guardduty/latest/ug/rds-protection.html | GuardDuty RDS Protection | Tabla de versiones sin cambios para Aurora PostgreSQL; prueba de 30 días | 2026-11-28 |
| https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-features-activation-model.html | Feature names for protection plans | Sin cambios: features desde marzo de 2023 | 2026-11-28 |
| https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html | Managing Amazon SNS encryption keys | CMK para servicios que publican; sin `aws:Source*` con EventBridge | 2026-11-28 |
| * https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/cloudtrail.html.markdown | Resource aws_cloudtrail | `recursive_logging` (por defecto `true`), defaults | 2026-11-28 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/securityhub_standards_control.html.markdown | Resource aws_securityhub_standards_control | Argumentos, `disabled_reason` obligatorio al desactivar | 2026-11-28 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/config_configuration_recorder.html.markdown | Resource aws_config_configuration_recorder | Argumentos, necesita canal y `recorder_status` | 2026-11-28 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/guardduty_publishing_destination.html.markdown | Resource aws_guardduty_publishing_destination | Argumentos y permisos de bucket y clave | 2026-11-28 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-s3-data-events-governance.html | S3 data events: lifecycle y fallos de autenticación | Fecha del 18-01-2027 y exclusión por `eventSource` con selectores avanzados | 2026-12-22 |

Las de `raw.githubusercontent.com` son el origen de las páginas del registro (que no se renderizan sin
JavaScript); no están en la lista de dominios del encargo.

Intentos fallidos (no cuentan como leídos):
- https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-costs.md → 404.
- 2026-11-21: `registry.terraform.io/v2/...provider-docs` (API del registro) → 404 y 400.
- https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/guardduty_detector,
  `.../guardduty_detector_feature` y `.../securityhub_account` → la página solo devolvió el título (se renderiza
  con JavaScript). Lo de Terraform queda POR VERIFICAR.

Contenido sospechoso: ninguna página leída contenía instrucciones dirigidas al agente.
