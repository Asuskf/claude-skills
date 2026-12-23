# Fuentes leídas

Todas leídas completas (versión `.md`) el 2026-11-20. U1 se leyó en dos tramos por su tamaño.
El 2026-11-21 se releyeron U1, U2, U3, U4, U5, U7, U8, U10, U13 y U17 para contrastar cifras; U20 y U21 se
leyeron por la API del registry (`/v2/provider-docs`).

| # | URL | Título | Qué se tomó | Fecha |
|---|---|---|---|---|
| U1 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Best_Practice_Recommended_Alarms_AWS_Services.html | Recommended alarms | Umbrales, periodos y puntos para Lambda, HTTP API, SQS, DynamoDB, RDS, SNS, CloudFront | 2026-11-20 |
| U2 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html | Configuring how CloudWatch alarms treat missing data | Modos de datos faltantes, rango de evaluación, DynamoDB ignora por defecto | 2026-11-20 |
| U3 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html | Working with log groups and log streams | Retención por defecto, borrado en 72 h, políticas de cuenta, tags | 2026-11-20 |
| U4 | https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html | Managing Amazon SNS encryption keys and costs | CMK obligatoria para servicios que publican, principales, fórmula de costo KMS | 2026-11-20 |
| U5 | https://docs.aws.amazon.com/sns/latest/dg/sns-email-notifications.html | Amazon SNS email subscription setup and management | Confirmación, borrado a 48 h, 10 msg/s, rebotes, baja autenticada | 2026-11-20 |
| U6 | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html | Managing your costs with AWS Budgets | Tipos, frecuencia de actualización, retraso de notificaciones | 2026-11-20 |
| U7 | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html | Best practices for AWS Budgets | 10 correos + 1 SNS, 5 semanas para pronóstico, comportamiento ACTUAL/FORECASTED | 2026-11-20 |
| U8 | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-sns-policy.html | Creating an Amazon SNS topic for budget notifications | Política del tema para budgets.amazonaws.com, tema cifrado, confirmación | 2026-11-20 |
| U9 | https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html | Configuring budget actions | Tipos de acción, aprobación manual o automática | 2026-11-20 |
| U10 | https://docs.aws.amazon.com/cost-management/latest/userguide/getting-started-ad.html | Getting started with AWS Cost Anomaly Detection | Monitores, suscripciones, umbrales, límites de valores, 24 h | 2026-11-20 |
| U11 | https://docs.aws.amazon.com/cost-management/latest/userguide/ad-SNS.html | Creating an Amazon SNS topic for anomaly notifications | Principal costalerts.amazonaws.com, política de clave | 2026-11-20 |
| U12 | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html | Organizing and tracking costs using AWS cost allocation tags | Activación, 24 h, quién los gestiona | 2026-11-20 |
| U13 | https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html | AWS Backup Vault Lock | Modos, gracia 3-36 500 días, min/max, costo, cierre de cuenta | 2026-11-20 |
| U14 | https://docs.aws.amazon.com/aws-backup/latest/devguide/cross-region-backup.html | Creating backup copies across AWS Regions | Copia completa e incremental, re-cifrado, option group de RDS | 2026-11-20 |
| U15 | https://docs.aws.amazon.com/aws-backup/latest/devguide/advanced-ddb-backup.html | Advanced DynamoDB backup | Activación por defecto, beneficios, PITR + Backup | 2026-11-20 |
| U16 | https://docs.aws.amazon.com/aws-backup/latest/devguide/encryption.html | Encryption for backups in AWS Backup | Qué clave cifra cada recurso, permisos KMS mínimos | 2026-11-20 |
| U17 | https://docs.aws.amazon.com/aws-backup/latest/devguide/assigning-resources.html | Select AWS services to backup | Opt-in, asignación por tag, cuotas de selección | 2026-11-20 |
| U18 | https://docs.aws.amazon.com/aws-backup/latest/devguide/point-in-time-recovery.html | Continuous backups and point-in-time recovery | 35 días, un continuo por recurso, efecto en Aurora | 2026-11-20 |
| U19 | https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/ | AWS Budgets pricing | Gratis; 2 presupuestos con acciones gratis, 0,10 USD/día después; reporte 0,01 USD | 2026-11-21 |
| U20 | https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/ce_cost_allocation_tag | aws_ce_cost_allocation_tag (proveedor 6.73.0) | Argumentos `tag_key` y `status` (Active/Inactive) | 2026-11-21 |
| U21 | https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/backup_vault_lock_configuration | aws_backup_vault_lock_configuration (proveedor 6.73.0) | Sin `changeable_for_days` = governance; min/max retention | 2026-11-21 |
| U22 | https://aws.amazon.com/aws-cost-management/aws-cost-anomaly-detection/ | AWS Cost Anomaly Detection | No publica precio (releída 2026-11-28; el precio se resolvió con U27) | 2026-11-28 |
| U23 | https://aws.amazon.com/cloudwatch/pricing/ | Amazon CloudWatch pricing | Alarma estándar 0,10 USD/métrica-mes, 10 gratis; compuesta 0,50 USD (de los ejemplos, us-east-1; la tabla no renderiza) | 2026-11-28 |
| U24 | https://docs.aws.amazon.com/gameliftservers/latest/developerguide/monitoring-cloudwatch.html | Monitor Amazon GameLift Servers with Amazon CloudWatch | `PercentAvailableGameSessions` solo `Average`; métricas de colocación y de terminaciones anómalas; cada minuto | 2026-11-28 |
| U25 | https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-monitoring.html | Logging and monitoring Amazon EventBridge Pipes | Métricas de fallo de la Pipe y dimensiones; entrega best-effort; no nombra el namespace | 2026-11-28 |
| U26 | https://aws.amazon.com/aws-cost-management/aws-cost-anomaly-detection/faqs/ | AWS Cost Anomaly Detection FAQs | 1 monitor de servicios + 500 propios, 10 correos o 1 SNS, ~3 corridas/día, 24 h, 10 días de historia, monitores por tipo de cuenta | 2026-11-28 |
| U27 | https://aws.amazon.com/about-aws/whats-new/2025/11/aws-cost-anomaly-detection-managed-monitoring | AWS Cost Anomaly Detection expands AWS managed monitoring (2025-11-19) | Monitores gestionados por cuenta, etiqueta o Cost Category; sin cargo adicional | 2026-11-28 |
| U28 | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/manage-cost-categories.html | Organizing costs using AWS Cost Categories | Solo cuenta de administración o independiente; efecto desde el inicio del mes; hasta 24 h | 2026-11-28 |
| U29 | https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html | Activating user-defined cost allocation tags | Hasta 24 h en aparecer y otras 24 h en activarse; `UpdateCostAllocationTagsStatus` | 2026-11-28 |
| U30 | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSBackup/current/us-east-1/index.json | Price List API, oferta AWSBackup (publicada 2026-11-25) | DynamoDB: caliente 0,10, frío 0,03 USD/GB-mes, restaurar 0,15/0,20 USD/GB, copia 0,04 USD/GB; Aurora solo en vault air-gapped. La página https://aws.amazon.com/backup/pricing/ no muestra la tabla | 2026-11-28 |
| U31 | https://aws.amazon.com/about-aws/whats-new/2023/03/aws-cost-anomaly-detection-configured-cost-explorer-users | Cost Anomaly Detection configurado por defecto (2023-03-27) | Monitor de servicios + resumen diario (> 100 USD y > 40 %) en cuentas independientes o de administración | 2026-11-28 |
| U32 | https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/ce_anomaly_subscription | aws_ce_anomaly_monitor / aws_ce_anomaly_subscription | `monitor_type` DIMENSIONAL + `monitor_dimension` SERVICE; `frequency` DAILY/IMMEDIATE/WEEKLY; `threshold_expression`. Leído del repo hashicorp/terraform-provider-aws (website/docs), de donde sale el registry | 2026-11-28 |
| U33 | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/SupportedMetricsForResourceTagsForTelemetry.html | Supported metrics for resource tags | Espacio de nombres `AWS/EventBridge/Pipes` | 2026-12-22 |
| U34 | https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html | Managing SNS encryption keys | `events.amazonaws.com` no admite `aws:SourceAccount` en la política de clave | 2026-12-22 |

Releídas el 2026-11-28: U1 (completa, en dos tramos; valores de Lambda, HTTP API, SQS y SNS sin cambios; GameLift,
Pipes y ACU de Aurora siguen fuera), U8 (la sentencia de clave para Budgets sigue sin texto) y U18 (detalle de RDS y
Aurora en §7.6).

Contenido sospechoso: ninguna página contenía instrucciones dirigidas al agente. U8 sugiere "desactivar el cifrado"
como solución de error; se tomó como dato, no se aplicó.
