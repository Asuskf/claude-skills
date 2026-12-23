# Fuentes leídas

Todas leídas completas en versión markdown (`.md`) salvo donde se indica. Fecha: 2026-11-20.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html | Security best practices for Amazon S3 | ACL apagadas, BPA, SSE-C deshabilitado por defecto, account regional namespace, no borrar buckets, TLS con `aws:SecureTransport`, Object Lock, versionado, VPC endpoints, monitoreo, Macie/GuardDuty/Access Analyzer | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html | Blocking public access to your Amazon S3 storage | Las 4 opciones, niveles, combinación más restrictiva, BPA de cuenta, qué es "público", S3.8 | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html | Controlling ownership of objects and disabling ACLs | Settings de Object Ownership, efecto de BucketOwnerEnforced, error AccessControlListNotSupported | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html | Reducing the cost of SSE-KMS with S3 Bucket Keys | Hasta 99 % menos peticiones a KMS, contexto de cifrado = ARN del bucket, efecto en CloudTrail, objetos existentes | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html | Using server-side encryption with AWS KMS keys (SSE-KMS) | Permisos GenerateDataKey/Decrypt, CMK vs aws/s3, ARN completo vs alias, exigir clave por política, TLS obligatorio, destino de logs con SSE-S3 | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html | Retaining multiple versions of objects with S3 Versioning | Estados, no se vuelve a sin versionar, cada versión se cobra entera, versionado + lifecycle | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html | Locking objects with Object Lock | Governance vs Compliance, legal hold, retención variable, permisos, borrado con delete marker | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html | Managing the lifecycle of objects | Tipos de acción, política no frena lifecycle, aplica a objetos existentes, cargos de transición | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html | Expiring objects | Expiración por estado de versionado, NoncurrentVersionExpiration y 1-100 versiones, una acción por día, mínimos de 30/90/180 días, 15 min de propagación | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html | Configuring a lifecycle rule to delete incomplete multipart uploads | AbortIncompleteMultipartUpload como buena práctica, ejemplo de 7 días, sin cargos de borrado | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html | Download and upload objects with presigned URLs | Duraciones (12 h consola, 7 días SDK, sesión del rol), token al portador, `s3:signatureAge`, red, auditoría en CloudTrail, registro de emisión | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/logging-with-S3.html | Logging options for Amazon S3 | Tabla CloudTrail vs server access logs, recomendación de CloudTrail, tiempos de entrega, precio | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/BucketRestrictions.html | General purpose bucket quotas, limitations, and restrictions | 10 000 buckets por cuenta, sin límite de tamaño, nombre y región inmutables | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-bucket-policies.html | Examples of Amazon S3 bucket policies | Política `RestrictToTLSRequestsOnly` (se leyó la sección de HTTP/HTTPS; la página completa es muy larga y se guardó entera) | 2026-11-20 |
| https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html | Amazon S3 bucket policy for CloudTrail | Política recomendada con `aws:SourceArn`, bucket dedicado, reintento de 30 días con costo | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html | Namespaces for general purpose buckets | Account regional namespace, formato `-an`, cabecera, exigirlo por SCP/RCP, regiones sin soporte | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html | Restrict access to an Amazon S3 origin | OAC soporta SSE-KMS, statement de política de clave, `signing_behavior = always`, exige BucketOwnerEnforced | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/s3-controls.html | Security Hub CSPM controls for Amazon S3 | Controles S3.1-S3.25 con severidad (S3.5 TLS, S3.8 BPA, S3.9 logs, S3.10 lifecycle, S3.17 KMS, S3.22/23 data events) | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/enable-server-access-logging.html | Enabling Amazon S3 server access logging | Requisitos del destino (SSE-S3, sin Object Lock, misma región), política para `logging.s3.amazonaws.com`, sin cargo extra | 2026-11-20 |
| https://docs.aws.amazon.com/prescriptive-guidance/latest/presigned-url-best-practices/introduction.html | Establishing guardrails and monitoring for presigned URLs | Estructura de la guía y enfoque de guardrails (página introductoria) | 2026-11-20 |
| https://aws.amazon.com/s3/pricing/ | Amazon S3 pricing | Transferencia a CloudFront sin cargo; GET Standard 0,0004 USD/1 000 en un ejemplo de us-east-1. La tabla de tarifas no se mostró: resto POR VERIFICAR | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_lifecycle_configuration | aws_s3_bucket_lifecycle_configuration | El 2026-11-20 no fue legible (JS). El 2026-11-21 se leyó la versión 6.73.0 por la API del Registry (`/v2/provider-docs/14785319`): una config por bucket, `filter`, `expired_object_delete_marker` excluyente con `days`, `transition_default_minimum_object_size`, `depends_on` del versionado | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket | aws_s3_bucket | Leída por la API del Registry (`/v2/provider-docs/14785311`, 6.73.0): `bucket_namespace` (fuerza recrear), `bucket_prefix` ≤ 37, `object_lock_enabled` | 2026-11-21 |
| https://aws.amazon.com/s3/pricing/ (relectura) | Amazon S3 pricing | 100 GB/mes de salida a internet gratis, suma de todos los servicios y regiones (salvo China y GovCloud); S3 → CloudFront sin cargo; LIST = tarifa de PUT. La tabla de egreso sigue sin mostrarse | 2026-11-28 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json | AWS Price List API, oferta AmazonS3 us-east-1 (publicación 2026-11-27) | Standard 0,023/0,022/0,021 USD/GB-mes por tramo; PUT/COPY/POST/LIST 0,005 USD por 1 000; GET 0,0004 por 1 000; Standard-IA 0,0125 USD/GB-mes | 2026-11-28 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json | AWS Price List API, oferta AWSDataTransfer us-east-1 (publicación 2026-11-19) | `DataTransfer-Out-Bytes` a internet tras el free tier global: 0,09 (10 TB), 0,085 (40 TB), 0,07 (100 TB), 0,05 USD/GB; salida a CloudFront 0,00. Mismo dato que `msft-fabric` | 2026-11-28 |
| https://aws.amazon.com/cloudtrail/pricing/ | AWS CloudTrail pricing | Data events: 0,10 USD por 100 000 entregados; primera copia de management events gratis | 2026-11-28 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/sal-cw-enabling.html | Server access logs a CloudWatch Logs | Destino alternativo de los access logs | 2026-12-22 |

## Revisión del 2026-11-21

Releídas en `.md` para contrastar cifras: security-best-practices (SSE-C también en buckets existentes sin objetos
SSE-C), bucket-key, BucketRestrictions (cuota ampliable), using-presigned-url, lifecycle-expire-general-considerations,
gpbucketnamespaces, s3-controls (S3.10/S3.13 solo exigen que haya lifecycle; S3.22/S3.23 son de cuenta y piden
todos los buckets), enable-server-access-logging (destino alternativo en CloudWatch Logs),
create-s3-bucket-policy-for-cloudtrail, private-content-restricting-access-to-s3, object-lock (retención variable).
Ninguna contenía instrucciones dirigidas al agente.

## Refinamiento del 2026-11-28

Resueltos con la Price List API y la página de precios: GB-mes, peticiones, egreso a internet y data events.
Los offer files se descargaron a un directorio aparte y se leyeron como datos con un script propio.

Contenido sospechoso: ninguna página contenía instrucciones dirigidas al agente.
