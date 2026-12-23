---
name: aws-deteccion
description: Revisar, cambiar o auditar la detección de una cuenta AWS en Terraform - CloudTrail multirregión y su bucket, GuardDuty con sus planes (S3, RDS, Lambda) y Security Hub CSPM con FSBP, que necesita AWS Config. Úsala al tocar el trail, su bucket o su CMK, al declarar planes de GuardDuty por entorno, al llevar hallazgos a EventBridge y SNS, al encender Security Hub o Config, al decidir qué controles FSBP se aceptan o se desactivan, o al estimar el costo de detección. Frases que la disparan - "endurecer la detección", "cifra el trail con KMS", "activa RDS Protection", "apaga GuardDuty en dev", "manda los hallazgos de GuardDuty por correo", "no llegan las alertas de GuardDuty", "por qué Security Hub no da hallazgos", "Config.1 en FAILED", "CloudTrail.5", "falla CloudTrail.2", "data events de S3", "cuánto cuesta GuardDuty", "cuánto cuesta Security Hub", "FSBP".
---

# aws-deteccion: CloudTrail, GuardDuty y Security Hub CSPM

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-deteccion.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Antes de cambiar algo, lee la sección de [references/practicas.md](references/practicas.md) que toque. Páginas leídas: [references/fuentes.md](references/fuentes.md).

| Si vas a... | Lee |
|---|---|
| Cifrar el trail o tocar la política del bucket | practicas C3-C8 y skill `aws-iam-kms-secrets` |
| Activar data events (p. ej. auditar un bucket con datos personales) | practicas C9 y skill `aws-s3` |
| Decidir CloudTrail.5 o alarmas sobre la API | practicas C11 |
| Declarar o apagar planes de GuardDuty | practicas G1-G4 y G7 |
| Llevar hallazgos a correo | practicas G5 y S4; skill `aws-observabilidad-costos` |
| Encender Security Hub o AWS Config | practicas S2, S3 y S6 |
| Estimar el costo | tabla de abajo, practicas C10, G7 y S5 |

Skills vecinas (enlaza, no copies): `aws-s3` (bucket del trail: TLS, versionado, Object Lock, data events),
`aws-iam-kms-secrets` (CMK y `aws:SourceArn`), `aws-observabilidad-costos` (tema SNS de alertas),
`aws-api-gateway-http` (APIGateway.8/.9), `terraform-aws` (alias de proveedor por región).

## Buenas prácticas

CloudTrail
1. Un trail multirregión con gestión de lectura y escritura, sin exclusiones (CloudTrail.1). (C1; fuente:
   https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html)
2. Validación de integridad activada, y usarla: `aws cloudtrail validate-logs` en cada auditoría. (C2; fuente:
   https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html)
3. SSE-KMS con `kms_key_id`; sin clave el trail usa SSE-S3 y falla CloudTrail.2. Leer un log exige S3 y
   `kms:Decrypt`. (C3; fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html)
4. La política de la clave da a CloudTrail `kms:GenerateDataKey*` y `kms:DescribeKey` con `aws:SourceArn`, y
   `kms:Decrypt` solo a quien lee. (C4; fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-kms-key-policy-for-cloudtrail.html)
5. `aws:SourceArn` del trail en los dos statements del bucket; el ARN se arma como texto para evitar un ciclo.
   (C5; fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html)
6. Si el bucket solo admite SSE-KMS, permitir también `AES256`: los digests lo necesitan. (C8; fuente:
   https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html)
7. Data events solo con selectores avanzados filtrados; nunca sobre el bucket del trail (o `recursive_logging =
   false`). Desde el 18-01-2027 suman eventos de lifecycle y fallos de autenticación de S3, que se excluyen antes de esa
   fecha con un selector sobre `eventSource`. (C9; fuente:
   https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html)
8. Un solo trail de gestión: la primera copia por región es gratis, la segunda se paga. (C10; fuente:
   https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html)
9. CloudWatch Logs (CloudTrail.5) solo si hay alarmas que lo usen; si no, decidirlo por escrito. (C11; fuente:
   https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html)

GuardDuty
10. Declarar cada plan con `aws_guardduty_detector_feature` (`S3_DATA_EVENTS`, `RDS_LOGIN_EVENTS` con
    `RDS_DATA_RISK`, `LAMBDA_NETWORK_LOGS`), también los apagados (`status = "DISABLED"`). Si no, quedan como AWS
    los encendió en la prueba. (G1; fuente: https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-feature-object-api-changes-march2023.html)
11. RDS Protection cubre Aurora PostgreSQL 16.1+ (login) y 15.2+ con mayores siguientes (datos). Aprende hasta
    dos semanas. (G2; fuente: https://docs.aws.amazon.com/guardduty/latest/ug/rds-protection.html)
12. S3 Protection detecta abuso de un bucket sin data events; no reemplaza la auditoría por objeto de C9. (G4;
    fuente: https://docs.aws.amazon.com/guardduty/latest/ug/s3-protection.html)
13. Hallazgos a EventBridge (`aws.guardduty`, `GuardDuty Finding`, severidad ≥ 4) hacia un tema SNS cifrado con
    CMK que permita `events.amazonaws.com`. Plantilla del input transformer en una línea. (G5; fuente:
    https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html)
14. Hallazgos duran 90 días: exportar a S3 con `aws_guardduty_publishing_destination` si auditoría pide más. (G6;
    fuente: https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html)
15. Medir el costo en los 30 días de prueba (`AWS/GuardDuty`); al terminar no se apaga nada. (G7; fuente:
    https://docs.aws.amazon.com/guardduty/latest/ug/monitoring_costs.html)

Security Hub CSPM
16. Sin AWS Config grabando no hay hallazgos de control. Config.1 (crítico) exige además el rol vinculado
    `AWSServiceRoleForConfig`. Encender Config antes del estándar. (S2; fuente:
    https://docs.aws.amazon.com/securityhub/latest/userguide/config-controls.html)
17. No grabar `AWS::Config::ResourceCompliance` y grabar recursos globales en una sola región. (S2; fuente:
    https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html)
18. Desactivar con razón escrita los controles FSBP que no aplican (EKS, ECS, EC2 Runtime) y decidir
    Inspector y Macie. (S3; fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html)
19. Con Security Hub encendido, notificar desde `Security Hub Findings - Imported` (una regla para todo). (S4;
    fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-cwe-integration-types.html)

## Cuotas, límites y costos

| Concepto | Valor (us-east-1) | Fuente |
|---|---|---|
| Copia 1 de eventos de gestión por región | gratis; copias extra 2,00 USD / 100 000 entregados | https://aws.amazon.com/cloudtrail/pricing/ |
| Data events | 0,10 USD / 100 000 entregados (igual que `aws-s3`) | https://aws.amazon.com/cloudtrail/pricing/ |
| CloudTrail Insights | 0,35 (gestión) y 0,03 (datos) USD / 100 000 analizados | https://aws.amazon.com/cloudtrail/pricing/ |
| GuardDuty: CloudTrail de gestión | 4,00 USD / millón de eventos | https://aws.amazon.com/guardduty/pricing/ |
| GuardDuty: Flow Logs y DNS | 1,00 / 0,50 / 0,25 USD por GB (500 GB, 2 000 GB, resto) | https://aws.amazon.com/guardduty/pricing/ |
| GuardDuty S3 Protection | 0,80 USD / millón (primeros 500 M), luego 0,40 | https://aws.amazon.com/guardduty/pricing/ |
| GuardDuty RDS, Serverless v2, login | 0,25 USD por ACU al mes, prorrateado; datos: **POR VERIFICAR** | https://aws.amazon.com/guardduty/pricing/ |
| GuardDuty Lambda Protection | 1,00 USD / GB (primeros 500 GB) | https://aws.amazon.com/guardduty/pricing/ |
| Prueba gratis | 30 días por cuenta y región (GuardDuty, cada plan nuevo y Security Hub) | guardduty/pricing, security-hub/pricing |
| Security Hub (plan Essentials, incluye CSPM) | por unidad de recurso; ejemplo 3,75 USD/unidad/mes. Precio por check: ya no se publica | https://aws.amazon.com/security-hub/pricing/ |
| AWS Config | 0,003 USD por elemento (continuo); 0,012 por elemento diario; reglas 0,001 por evaluación | https://aws.amazon.com/config/pricing/ |
| CMK del trail | 1,00 USD/mes + 0,03 USD / 10 000 solicitudes | https://aws.amazon.com/kms/pricing/ (detalle en `aws-iam-kms-secrets`) |
| CloudWatch Logs (CloudTrail.5) | ingesta 0,50 USD/GB; medir el volumen del trail antes | skill `aws-observabilidad-costos` |
| Selectores avanzados | 500 valores en total; sin comodines | logging-data-events-with-cloudtrail |
| Evento a CloudWatch Logs / EventBridge | máximo 256 KB | send-cloudtrail-events-to-cloudwatch-logs |
| Retención de hallazgos GuardDuty | 90 días | guardduty_findings_eventbridge |

El SSE-KMS de los buckets genera muchos eventos de KMS; GuardDuty los analiza aunque el trail los filtre. Los Bucket
Keys bajan ese volumen.

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| `datasources` en `aws_guardduty_detector` | Un `aws_guardduty_detector_feature` por plan |
| Quitar un `aws_guardduty_detector_feature` para apagar el plan (solo sale del estado) | `status = "DISABLED"` y `apply` |
| "Apagado en dev" sin declarar nada (AWS lo enciende en la prueba) | Declarar los planes con `status` por entorno |
| Security Hub sin AWS Config ("todo pasa") | Config con rol vinculado antes del estándar, o Security Hub apagado |
| Grabador de Config con un rol propio | `aws_iam_service_linked_role` de `config.amazonaws.com` (Config.1) |
| Omitir `enable_default_standards` (vale `true`) | `enable_default_standards = false` explícito |
| Desactivar un control FSBP sin razón escrita | `disabled_reason` + decisión escrita en el registro de decisiones |
| Regla de EventBridge hacia un tema con `alias/aws/sns` | Tema con CMK que dé `kms:GenerateDataKey*`/`kms:Decrypt` a `events.amazonaws.com` |
| Plantilla del input transformer en varias líneas | JSON de una sola línea |
| Data events sobre todos los buckets, incluido el del trail | Selector avanzado por `resources.ARN` y `recursive_logging = false` |
| Reusar la CMK sin los statements de CloudTrail | Añadir C4 a la política antes del `apply` del trail |
| Borrar la CMK del trail | Deshabilitar; los logs viejos quedan ilegibles sin ella |
| Segundo trail "de pruebas" con los mismos eventos | Un solo trail; para pruebas, selectores en el mismo |

## Checklist de revisión

- [ ] El trail declara `is_multi_region_trail`, `include_global_service_events` y `enable_log_file_validation` en `true`.
- [ ] El trail tiene `kms_key_id` y la política de la clave los 3 statements de C4 con `aws:SourceArn`.
- [ ] La política del bucket lleva `aws:SourceArn` (C5) y el `Deny` sin TLS (ver `aws-s3`).
- [ ] El bucket tiene BPA, `BucketOwnerEnforced`, versionado y `abort_incomplete_multipart_upload`.
- [ ] La retención del trail cumple lo que pidan auditoría y la ley aplicable; los digests viven lo mismo.
- [ ] Ningún selector de data events apunta al bucket del trail; un solo trail de gestión.
- [ ] Hay un `aws_guardduty_detector_feature` por plan (`S3_DATA_EVENTS`, `RDS_LOGIN_EVENTS`, `LAMBDA_NETWORK_LOGS`) con `status` por entorno.
- [ ] Existe `aws_cloudwatch_event_rule` con `source = aws.guardduty` y severidad ≥ 4, y el tema destino usa CMK.
- [ ] Si Security Hub está encendido: grabador de Config con rol vinculado, canal de entrega y `recorder_status` activo.
- [ ] Cada control FSBP desactivado tiene `disabled_reason` y su decisión escrita.
- [ ] `plan` sin cambios y la verificación del proyecto pasa.

## Probar sin AWS

- Un emulador puede crear y releer el bucket del trail, su política, el trail y el detector, pero no entrega logs,
  hallazgos ni digests: validación, EventBridge con hallazgos y costos se prueban en una cuenta real.
- En una cuenta real, `CreateSampleFindings` de GuardDuty prueba la ruta EventBridge → SNS.
