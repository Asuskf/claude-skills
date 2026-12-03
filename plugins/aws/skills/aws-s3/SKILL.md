---
name: aws-s3
description: Especialista en Amazon S3. Úsala al revisar, crear o cambiar buckets (web servido por CloudFront, informes con datos personales, base de conocimiento, builds, artefactos de CI, el bucket del trail); al decidir cifrado SSE-KMS o SSE-S3, Bucket Keys, Block Public Access, Object Ownership, políticas de bucket (TLS, OAC, CloudTrail), versionado, lifecycle, Object Lock, URLs prefirmadas y logs; y al estimar el costo de S3 o del egreso a internet. Frases que la disparan "revisa los buckets", "agrega un bucket", "el PDF del informe no descarga", "AccessDenied en S3", "cifrado del bucket", "política de bucket", "exigir HTTPS en S3", "lifecycle de versiones", "el bucket de artefactos crece", "latest.zip", "Object Lock del trail", "URL prefirmada", "server access logs", "costo de S3", "egreso de S3", "data transfer out", "S3.5 de Security Hub".
---

# aws-s3: buckets de Amazon S3

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-s3.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Antes de cambiar algo, lee la sección de `references/practicas.md` que toque.

| Si vas a... | Lee |
|---|---|
| Tocar acceso, BPA, ownership o una política de bucket | practicas §1 y §2.1 |
| Cambiar cifrado, la CMK o Bucket Keys | practicas §2.2-2.4 |
| Activar versionado, Object Lock o lifecycle | practicas §3 y §4.1-4.2 |
| Estimar costo o egreso (Fabric, Synapse, descargas) | practicas §4.3-4.4 |
| Entregar objetos privados (PDF) a una app | practicas §5 |
| Activar logs o data events | practicas §6 y skill `aws-deteccion` |
| Crear un bucket nuevo o en un entorno nuevo | practicas §7 y §8 |

Skills vecinas (enlaza, no copies): `aws-cloudfront-waf` (OAC y distribución), `aws-deteccion` (trail, data events,
GuardDuty S3 Protection), `aws-iam-kms-secrets` (política de la CMK), `aws-gamelift-servers` (build y
`object_version`), `aws-codebuild` (artefactos de CI), `aws-vpc` (endpoint gateway de S3), `aws-bedrock-kb`
(ingesta desde el bucket de conocimiento), `msft-fabric` y `azure-synapse` (consumen el egreso de §4.4).

## Patrón recomendado

- Buckets de datos desde un `for_each` común, con nombre que incluya la cuenta, Block Public Access (4 en `true`),
  `BucketOwnerEnforced`, SSE-KMS con una CMK de datos y Bucket Key, versionado y lifecycle (§1-§4).
- Bucket web con SSE-S3 detrás de CloudFront con OAC: así CloudFront lee sin tocar la política de la clave. OAC
  **sí** soporta SSE-KMS si la clave lo permite a `cloudfront.amazonaws.com` (§2.4).
- El bucket de informes con datos personales es el más sensible: prefijo por inquilino, retención definida y data
  events (§1.3, §4.1, §6.1).
- Las Lambdas en VPC llegan a S3 por el endpoint gateway (skill `aws-vpc`).
- `force_destroy = true` solo en entornos desechables.

## Buenas prácticas

1. **ACL apagadas con `BucketOwnerEnforced`.** El acceso queda solo en políticas y es más fácil de auditar.
   (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html)
2. **Block Public Access con las 4 opciones, en el bucket y en la cuenta.** `BlockPublicPolicy` protege de
   verdad solo a nivel de cuenta. Security Hub lo mide con S3.1 (cuenta) y S3.8 (bucket).
   (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
3. **Negar todo lo que no llegue por TLS** con `aws:SecureTransport = false` sobre `bucket` y `bucket/*`. Es el
   control S3.5. (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html)
4. **SSE-KMS con CMK para datos sensibles y Bucket Key activada.** La Bucket Key baja hasta 99 % las peticiones a
   KMS. Ojo: el contexto de cifrado pasa a ser el ARN del bucket, no el del objeto.
   (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html)
5. **Dar `kms:GenerateDataKey` a quien escribe y `kms:Decrypt` a quien lee.** El multipart upload necesita los
   dos. (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)
6. **ARN completo de la clave, nunca el alias, al exigir una clave.** Un alias se resuelve en la cuenta de quien
   llama. (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html)
7. **Versionado + lifecycle siempre juntos.** Cada versión se cobra entera. Sin `NoncurrentVersionExpiration`
   el bucket crece sin tope. S3.10 solo mira que exista lifecycle; pasar el control no basta.
   (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
8. **`AbortIncompleteMultipartUpload` en todo bucket** (AWS usa 7 días en su ejemplo). Las partes huérfanas se
   cobran. (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html)
9. **Bucket del trail dedicado, con `aws:SourceArn` del trail** en cada statement para evitar el *confused
   deputy*. (fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html)
10. **Object Lock para los logs de CloudTrail.** Governance para probar; Compliance solo si hay requisito, porque
    ni root puede borrar. Exige versionado.
    (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)
11. **OAC con `signing_behavior = "always"` y política con `AWS:SourceArn` de la distribución.**
    (fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)
12. **URLs prefirmadas cortas, firmadas por un rol y registradas al emitirlas.** Son tokens al portador. Con
    credenciales temporales caducan con la sesión. Limita con `s3:signatureAge` en la política.
    (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)
13. **Auditar objetos sensibles con data events de CloudTrail** (S3.22/S3.23). AWS recomienda CloudTrail sobre
    server access logs. (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/logging-with-S3.html)
14. **Buckets nuevos en el *account regional namespace*** (`<prefijo>-<cuenta>-<región>-an`). Nadie más puede
    recrear ese nombre. En Terraform: `bucket_namespace = "account-regional"` (fuerza recrear el bucket).
    (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html)
15. **No borrar buckets del namespace global**: otra cuenta puede tomar el nombre y recibir tráfico. Vaciarlo y
    conservarlo. (fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html)
16. **Sacar datos de S3 por CloudFront o dentro de AWS, no directo a internet.** S3 → CloudFront no cobra
    transferencia; S3 → internet sí, pasados 100 GB/mes gratis de toda la cuenta (practicas §4.4).
    (fuente: https://aws.amazon.com/s3/pricing/)

## Cuotas, límites y costos

Precios de lista en `us-east-1`.

| Qué | Valor | Fuente |
|---|---|---|
| Buckets por cuenta | 10 000 por defecto; ampliable en Service Quotas (us-east-1) | BucketRestrictions.html |
| Tamaño de bucket / número de objetos | sin límite | BucketRestrictions.html |
| Nombre de bucket | 3 a 63 caracteres; el sufijo regional cuenta | gpbucketnamespaces.html |
| Ahorro de KMS con Bucket Key | hasta 99 % de peticiones | bucket-key.html |
| URL prefirmada | consola 1 min a 12 h; CLI/SDK hasta 7 días; con rol, lo que dure la sesión | using-presigned-url.html |
| `NewerNoncurrentVersions` | 1 a 100 (exige `filter`) | lifecycle-expire-general-considerations.html |
| Duración mínima cobrada | Standard-IA/One Zone-IA 30 d; Glacier Flexible 90 d; Deep Archive 180 d | lifecycle-expire-general-considerations.html |
| Acciones de lifecycle | 1 por objeto al día; cambios de regla tardan hasta 15 min | lifecycle-expire-general-considerations.html |
| S3 Standard, almacenamiento | 0,023 USD/GB-mes los primeros 50 TB | Price List API `AmazonS3` (pub. 2026-11-27) |
| S3 Standard, peticiones | PUT/COPY/POST/LIST 0,005 USD por 1 000; GET y resto 0,0004 por 1 000 | ídem |
| S3 Standard-IA | 0,0125 USD/GB-mes; mínimo 30 días | ídem |
| Egreso S3 → internet | 100 GB/mes gratis (suma de todos los servicios y regiones); luego 0,09 USD/GB hasta 10 TB, 0,085 los 40 TB siguientes | s3/pricing (los 100 GB) · Price List API `AWSDataTransfer` (pub. 2026-11-19) |
| Transferencia S3 → CloudFront | sin cargo | s3/pricing · Price List API `AWSDataTransfer` |
| Server access logs | sin cargo extra, solo almacenamiento | enable-server-access-logging.html |
| CloudTrail data events | 0,10 USD por 100 000 eventos entregados | https://aws.amazon.com/cloudtrail/pricing/ |

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| Versionado sin lifecycle (un `latest.zip` sobrescrito y cada build de artefactos se acumulan) | `noncurrent_version_expiration` + `abort_incomplete_multipart_upload`; en artefactos, expirar también la versión actual |
| SSE-KMS en el destino de server access logs (nadie puede leerlos) | Destino con SSE-S3 |
| `Deny` amplio en la política sin excepción para servicios (corta OAC, CloudTrail o logging) | `Deny` solo por condición (`aws:SecureTransport`) y probar con OAC y el trail |
| Cabeceras de cifrado en `GET`/`HEAD` de objetos SSE-KMS (400) | No mandarlas; el cifrado por defecto basta |
| Condicionar por ARN del objeto con Bucket Key activa | Condicionar por ARN del bucket |
| Confiar en una política de bucket para frenar el lifecycle | Object Lock o reglas de lifecycle acotadas por `filter` |
| Borrar un bucket con nombre predecible | Vaciarlo y conservarlo |
| Guardar la URL prefirmada o el token STS en logs | Registrar usuario opaco, clave y expiración, no la URL |
| Compliance mode "para probar" | Governance detrás de un `enable_*` |
| `expired_object_delete_marker = true` junto a `days` en el mismo `expiration` (el proveedor lo rechaza) | Regla aparte para los delete markers |
| Dos `aws_s3_bucket_lifecycle_configuration` sobre el mismo bucket (diff perpetuo) | Una sola, con varias `rule` |
| Exportar datos a Fabric o Synapse releyendo todo S3 cada vez (egreso por GB) | Caché del shortcut o copia incremental; ver `msft-fabric` |

## Checklist de revisión

- [ ] Bucket nuevo: Block Public Access (4 en `true`), `BucketOwnerEnforced` y cifrado explícito en el plan.
- [ ] Datos sensibles: `sse_algorithm = "aws:kms"`, `kms_master_key_id` = ARN de la CMK, `bucket_key_enabled = true`.
- [ ] Cada bucket tiene política con `Deny` si `aws:SecureTransport = false`, sobre bucket y `/*`.
- [ ] Todo statement con `Principal = Service` lleva `aws:SourceArn` o `aws:SourceAccount` fijos.
- [ ] Cada bucket de `aws_s3_bucket_versioning` tiene su `aws_s3_bucket_lifecycle_configuration` con `noncurrent_version_expiration`.
- [ ] Todo bucket tiene `abort_incomplete_multipart_upload { days_after_initiation = 7 }`.
- [ ] Los roles que leen tienen `kms:Decrypt`; los que escriben, `kms:GenerateDataKey`.
- [ ] `Resource` de cada rol acotado al prefijo que usa (por inquilino si los datos son multiinquilino).
- [ ] Ningún `Principal = "*"` sin condición fija; Access Analyzer sin hallazgos nuevos.
- [ ] Bucket con datos personales: retención definida y data events de lectura y escritura en el trail.
- [ ] Un flujo que saca datos de S3 a internet tiene estimado el egreso (GB/mes × 0,09 USD tras 100 GB).
- [ ] `force_destroy = true` solo en entornos desechables.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
