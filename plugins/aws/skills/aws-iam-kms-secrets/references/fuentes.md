# Fuentes leídas

Todas leídas completas el 2026-11-20 (versión markdown de docs.aws.amazon.com cuando existía).

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html | Security best practices in IAM | Roles y credenciales temporales, mínimo privilegio, políticas gestionadas, Access Analyzer, last accessed, condiciones, SCP/RCP, boundaries | 2026-11-20 |
| https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html | The confused deputy problem | aws:SourceArn/SourceAccount/SourceOrgID en políticas de recurso; ejemplo de CloudTrail; RCP | 2026-11-20 |
| https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html | Using IAM Access Analyzer | Tipos de analizador, recursos analizados, por región, qué se cobra | 2026-11-20 |
| https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html | Validate policies with IAM Access Analyzer | Categorías de hallazgo, validate-policy, check for new access con costo | 2026-11-20 |
| https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-service.html | Create a role to delegate permissions to an AWS service | PassRole, quién crea roles de servicio, boundaries | 2026-11-20 |
| https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html | Default key policy | Política por defecto programática, sentencia de la cuenta, admins vs usuarios, lockout check, GrantIsForAWSResource | 2026-11-20 |
| https://docs.aws.amazon.com/kms/latest/developerguide/least-privilege.html | Least-privilege permissions | kms:* solo con IAM restrictivo, encryption context, aws:SourceArn para principales de servicio | 2026-11-20 |
| https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html | AWS KMS condition keys | kms:ViaService y su tabla de servicios, CallerAccount, EncryptionContext, RotationPeriodInDays (90-2560), ScheduleKeyDeletionPendingWindowInDays, TrailingDaysWithoutKeyUsage | 2026-11-20 |
| https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html | Rotate AWS KMS keys | Periodo 365 días, bajo demanda, material conservado, costo de rotación, monitoreo | 2026-11-20 |
| https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html | Delete an AWS KMS key | Irreversible, ventana 7-30 (30 por defecto, hasta +24 h), deshabilitar antes, alarma | 2026-11-20 |
| https://docs.aws.amazon.com/kms/latest/developerguide/requests-per-second.html | Request quotas | 100 000 rps simétricas en us-east-1, cuota compartida, llamadas de servicios cuentan | 2026-11-20 |
| https://aws.amazon.com/kms/pricing/ | AWS KMS Pricing | 1 USD/mes por clave, +1 USD por 1.ª y 2.ª rotación, 0,03 USD/10 000, 20 000 gratis, claves pendientes sin cargo | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html | AWS Secrets Manager best practices | Clave del secreto y ViaService, caché, rotación cada 4 h, acceso, VPC endpoint | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html | Rotate AWS Secrets Manager secrets | Rotación gestionada vs Lambda | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html | Lambda function rotation strategies | Usuario único vs alternos, conexiones durante la rotación, reintentos | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/manage_delete-secret.html | Delete an AWS Secrets Manager secret | Ventana mínima 7 días, force delete, sin cargo, alarma de acceso | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html | Secret encryption and decryption | Envelope encryption, permisos KMS por operación, encryption context, política de aws/secretsmanager, cambio de clave | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html | Use Secrets Manager secrets in Lambda functions | Extensión, endpoint VPC necesario en VPC | 2026-11-20 |
| https://aws.amazon.com/secrets-manager/pricing/ | AWS Secrets Manager Pricing | 0,40 USD/secreto/mes, 0,05 USD/10 000 llamadas | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html | Use Secrets Manager secrets in Lambda | Puerto 2773, cabecera, TTL 300 s (0-300), caché 1000, rotación y versionStage | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html | Password management with Aurora and Secrets Manager | Rotación cada 7 días, CMK no cambiable luego, permisos, separar claves, cobro del secreto | 2026-11-20 |
| https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html | Managing Amazon SNS encryption keys and costs | Servicios que publican en SNS cifrado necesitan CMK y permiso al principal; tabla de principales; EventBridge sin aws:Source* | 2026-11-20 |
| https://docs.aws.amazon.com/gameliftservers/latest/developerguide/setting-up-role.html | Set up an IAM service role for GameLift Servers | Trust con gamelift.amazonaws.com sin condición en el ejemplo oficial | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html | Amazon S3 bucket policy for CloudTrail | aws:SourceArn con el ARN del trail en ambas sentencias | 2026-11-20 |
| https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_DeleteSecret.html | DeleteSecret (API) | RecoveryWindowInDays de 7 a 30, 30 por defecto | 2026-11-21 |
| https://docs.aws.amazon.com/kms/latest/APIReference/API_EnableKeyRotation.html | EnableKeyRotation (API) | RotationPeriodInDays 90-2560, 365 por defecto | 2026-11-21 |
| https://aws.amazon.com/iam/access-analyzer/pricing/ | IAM Access Analyzer pricing | Externo gratis; no usado 0,20 USD/rol/mes; interno 9 USD/recurso/mes; custom checks 0,002 USD/llamada | 2026-11-21 |
| https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-sns-policy.html | Creating an Amazon SNS topic for budget notifications | Principal budgets.amazonaws.com, política del tópico con SourceAccount/SourceArn, tópico cifrado necesita CMK | 2026-11-21 |
| https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/kms_key.html.markdown | aws_kms_key (doc del proveedor) | Sin `policy` queda la política por defecto; deletion_window 7-30 (30); rotation_period_in_days 90-2560 | 2026-11-21 |
| https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/secretsmanager_secret.html.markdown | aws_secretsmanager_secret (doc del proveedor) | recovery_window_in_days 0 o 7-30, 30 por defecto | 2026-11-21 |

| https://docs.aws.amazon.com/gameliftservers/latest/developerguide/queue-notification.html | Set up event notification for game session placement | Política de la CMK para `gamelift.amazonaws.com` (Decrypt, GenerateDataKey) con `aws:SourceArn` de la cola y contexto `aws:sns:topicArn`; política del tópico | 2026-11-28 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-intro-execution-role.html | Lambda execution role | Trust con `lambda.amazonaws.com` sin condición en el ejemplo; Access Analyzer para recortar | 2026-11-28 |
| https://docs.aws.amazon.com/aws-backup/latest/devguide/cross-service-confused-deputy-prevention.html | AWS Backup: cross-service confused deputy prevention | `aws:SourceArn`/`aws:SourceAccount` en políticas de recurso; ejemplo deny en la política de clave para `backup-storage.amazonaws.com` | 2026-11-28 |

Total: 33 páginas. Ninguna contenía instrucciones dirigidas a agentes de IA.

Revisión del 2026-11-21: se releyeron precios de KMS y Secrets Manager, cuotas de KMS, rotate-keys, deleting-keys,
sns-key-management, with-secrets-manager (Lambda) y rds-secrets-manager; las cifras coinciden salvo las anotadas.

Revisión del 2026-11-28: se releyeron precios de KMS y de Access Analyzer (validación y generación de políticas
gratis), cuotas de KMS (20 000/s en siete regiones), y setting-up-role de GameLift (sigue sin condición). Las páginas
propias de Secrets Manager (rotación, extensión, borrado) se mantienen como fuente histórica; su seguimiento es de
`aws-secrets-manager`.

Resuelto el 2026-11-28: permisos de GameLift para SNS cifrado y condiciones en los trust de Lambda, GameLift y Backup.
Sigue pendiente: si un emulador local de AWS evalúa políticas IAM y de clave; verificarlo en una cuenta real.
