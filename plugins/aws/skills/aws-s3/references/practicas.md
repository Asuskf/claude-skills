# Prácticas de S3 en detalle

Cada práctica: regla, porqué y fuente. Leídas el 2026-11-20; precios revisados el 2026-11-28.

## 1. Acceso y exposición

### 1.1 ACL apagadas (`BucketOwnerEnforced`)
- **Regla:** fijar `object_ownership = "BucketOwnerEnforced"` en todo bucket.
- **Porqué:** el dueño del bucket es dueño de todos los objetos y el acceso depende solo de políticas (IAM, bucket,
  VPC endpoint, SCP, RCP). Es el valor por defecto de los buckets nuevos.
- **Efecto:** solo se aceptan `PUT` sin ACL o con `bucket-owner-full-control`. Otra ACL da 400
  `AccessControlListNotSupported`. CloudTrail manda `bucket-owner-full-control`, así que el trail sigue funcionando.
- **OAC lo exige:** CloudFront con OAC pide *Bucket owner enforced*.
- **Nota:** declararlo también en buckets que lo heredan por defecto (p. ej. el del trail), para que el drift se
  vea en el plan.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html ·
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html

### 1.2 Block Public Access en cuenta y bucket
- **Regla:** las 4 opciones en `true` en cada bucket y también en la cuenta.
- **Porqué:** se aplica la combinación más restrictiva entre organización, cuenta, bucket y access point.
  `BlockPublicPolicy` a nivel de bucket se puede desactivar si alguien cambia la política; a nivel de cuenta no.
  Quitar BPA no borra políticas ni ACL públicas existentes: las vuelve a activar.
- **Qué es "público":** una política es pública salvo que solo conceda a valores fijos (principal, `aws:SourceArn`,
  `aws:SourceVpce`, `aws:SourceAccount`, CIDR acotado...). La de OAC con `AWS:SourceArn` fijo no es pública.
- **Controles:** S3.1 (cuenta, severidad media) y S3.8 (bucket, alta).
- **Nota:** además de cada bucket, `aws_s3_account_public_access_block` en la cuenta.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/s3-controls.html

### 1.3 Mínimo privilegio y roles
- **Regla:** cada rol pide solo las acciones y el prefijo que usa; credenciales por rol, nunca llaves fijas.
- **Porqué:** reduce el impacto de un error o una credencial filtrada.
- **Nota:** acota cada rol por prefijo; si los datos son multiinquilino, por prefijo de inquilino
  (`<prefijo>/<tenant_id>/*`), tanto para quien escribe como para quien lee.
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html

### 1.4 Políticas para servicios con `aws:SourceArn`
- **Regla:** todo statement con `Principal = Service` lleva `aws:SourceArn` (o `aws:SourceAccount`) fijo.
- **Porqué:** evita que otro recurso del mismo servicio, de otra cuenta, use tu bucket (*confused deputy*).
- **CloudTrail:** AWS pide añadirlo a `s3:GetBucketAcl` y a `s3:PutObject`, con el ARN del trail. Si el bucket no
  es alcanzable, CloudTrail reintenta 30 días y eso se cobra.
- **Logging de S3:** al principal `logging.s3.amazonaws.com` con `aws:SourceArn` del bucket origen y
  `aws:SourceAccount`.
- **Nota:** para evitar un ciclo, el ARN del trail se puede construir con `name`, región y cuenta sin referenciar
  el recurso.
- Fuentes: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html ·
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/enable-server-access-logging.html

### 1.5 Revisar exposición con Access Analyzer
- **Regla:** usar IAM Access Analyzer for S3 y reglas de Config (`s3-bucket-public-read-prohibited`, etc.).
- **Porqué:** avisa de buckets compartidos con internet u otras cuentas.
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html

## 2. Cifrado

### 2.1 En tránsito: solo TLS
- **Regla:** en cada bucket, `Deny` `s3:*` a `Principal "*"` sobre `arn:...:bucket` y `arn:...:bucket/*` si
  `aws:SecureTransport` es `false`.
- **Porqué:** evita lectura o manipulación en la red. Es el control S3.5 y la regla de Config
  `s3-bucket-ssl-requests-only`. AWS sugiere además alarmar si aparece `tlsDetails.tlsVersion` ausente en CloudTrail.
- **No fijar certificados de S3** en clientes: S3 los renueva en cualquier momento.
- **Nota:** un bucket admite una sola política: si ya tiene una (OAC, CloudTrail), añadir el statement a esa
  política (fusionar), no crear otra.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html ·
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/example-bucket-policies.html

### 2.2 En reposo: SSE-KMS con CMK para datos sensibles
- **Regla:** buckets con datos (informes, base de conocimiento, builds, artefactos) con `aws:kms` y una CMK; un
  bucket web servido por CloudFront puede quedar en SSE-S3.
- **Porqué:** la CMK permite política de clave, rotación, desactivación y auditoría. Las claves gestionadas por
  AWS (`aws/s3`) no sirven entre cuentas. S3 solo acepta claves simétricas y en la misma región del bucket.
- **Permisos:** `PutObject` necesita `kms:GenerateDataKey`; `GetObject`, `kms:Decrypt`; multipart, los dos.
- **Exigir la clave:** se puede negar `PutObject` si `s3:x-amz-server-side-encryption-aws-kms-key-id` no es el ARN
  de la CMK. IAM no valida que el ARN exista. Con cifrado por defecto ya configurado es opcional.
- **Peticiones:** todo `GET`/`PUT` de objetos SSE-KMS va por TLS y firmado. No mandar cabeceras de cifrado en
  `GET`/`HEAD` (400).
- **SSE-C:** desde abril de 2026 S3 lo deshabilita en buckets nuevos y en los existentes de cuentas sin objetos
  SSE-C. Mantenerlo así: una escritura con SSE-C bloqueado da 403.
- **Control:** S3.17 pide SSE-KMS; un bucket web en SSE-S3 o un trail con el cifrado por defecto lo fallan. Para el
  web suele ser una decisión aceptada; para el trail ver la skill `aws-deteccion`.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html ·
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html

### 2.3 Bucket Keys
- **Regla:** `bucket_key_enabled = true` en todo bucket SSE-KMS.
- **Porqué:** S3 genera una clave de bucket de vida corta y deja de llamar a KMS por objeto: hasta 99 % menos
  peticiones y costo.
- **Cambios:** el contexto de cifrado pasa a `aws:s3:arn = ARN del bucket`. Las políticas que condicionan
  `kms:EncryptionContext` por ARN de objeto dejan de funcionar. CloudTrail registra menos eventos de KMS y con el
  ARN del bucket. Los objetos existentes no la usan hasta copiarlos.
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/bucket-key.html

### 2.4 Web con OAC y KMS (opcional)
- OAC soporta SSE-KMS. Requiere un statement en la política de la clave para `cloudfront.amazonaws.com` con
  `kms:Decrypt` (y `Encrypt`/`GenerateDataKey*` si escribe) condicionado por `AWS:SourceArn` de la distribución.
- Mantener SSE-S3 en el bucket web es válido: el contenido es público vía CloudFront.
- Fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html

## 3. Protección de datos

### 3.1 Versionado
- **Regla:** versionado en buckets con datos que no se regeneran (informes, conocimiento, builds, trail). En un
  bucket de artefactos donde cada build escribe en su propia carpeta pesa más expirar la versión actual.
- **Porqué:** recupera borrados (delete marker) y sobrescrituras. Un bucket versionado nunca vuelve a "sin
  versionar"; solo se suspende. Cada versión se cobra completa.
- **MFA delete (S3.20):** solo root lo activa y es incompatible con lifecycle.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/s3-controls.html

### 3.2 Object Lock
- **Regla:** considerar Object Lock en el bucket del trail.
- **Modos:** Governance (se salta con `s3:BypassGovernanceRetention` y la cabecera
  `x-amz-bypass-governance-retention:true`) y Compliance (nadie, ni root, borra ni acorta; solo cerrando la
  cuenta). Legal hold sin fecha. Existe también retención variable (*event hold*), revisada el 2026-11-21.
- **Límites:** exige versionado. Protege versiones, no impide delete markers. Lifecycle no actúa sobre versiones no
  actuales bloqueadas. Un bucket con Object Lock no puede ser destino de server access logs.
- **Nota:** con `force_destroy` en un entorno desechable y `terraform destroy`, Object Lock rompe el ciclo: usar
  un interruptor `enable_*` y Governance primero.
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html

### 3.3 Replicación entre regiones
- S3.7 (severidad baja) la pide. Exige versionado en origen y destino. Fuera de alcance por costo; anotar como
  decisión si se pide cumplimiento.
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html

## 4. Ciclo de vida y costo

### 4.1 Lifecycle en todo bucket versionado
- **Regla:** `noncurrent_version_expiration` (días y, si se quiere, `newer_noncurrent_versions` de 1 a 100, que
  exige `filter`) y `expired_object_delete_marker`.
- **Porqué:** sin esto las versiones viejas se acumulan para siempre. S3.10 (media) y S3.13 (baja) solo miran que
  exista una configuración de lifecycle, no qué expira. Si se añade versionado a un
  bucket que ya expiraba objetos, hay que añadir expiración de no actuales para mantener el borrado permanente.
- **Comportamiento:** en buckets versionados, `Expiration` solo crea un delete marker sobre la versión actual. Una
  política de bucket no frena al lifecycle. Un objeto recibe una acción por día; el borrado permanente gana a
  transicionar, pero transicionar gana a crear un delete marker.
  Las reglas aplican también a objetos ya existentes. No se cobra el tiempo tras la fecha de expiración.
- **Mínimos:** expirar antes de 30 d en Standard-IA/One Zone-IA, 90 d en Glacier Flexible o 180 d en Deep Archive
  cobra el mínimo.
- **Nota:** el caso más urgente es un objeto que se sobrescribe con el mismo nombre (p. ej. `latest.zip`): cada
  subida deja una versión no actual. Si un consumidor fija `object_version`, conservar al menos la versión que usa
  antes de expirar. Un bucket que suma una carpeta por build necesita `expiration { days }` sobre ese prefijo más
  expiración de no actuales. Datos personales: la retención la define el negocio.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html ·
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-expire-general-considerations.html

### 4.2 Abortar multipart incompletos
- **Regla:** `abort_incomplete_multipart_upload { days_after_initiation = 7 }` en todo bucket.
- **Porqué:** las partes de subidas no terminadas se cobran y no se ven como objetos. La acción no borra objetos
  ni genera cargos de borrado anticipado. Storage Lens detecta buckets sin esta regla.
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html

### 4.3 Costos de almacenamiento y peticiones
- Precios de lista OnDemand en `us-east-1` (AWS Price List API, oferta `AmazonS3`, publicación 2026-11-27):
  S3 Standard 0,023 USD/GB-mes los primeros 50 TB (0,022 los 450 TB siguientes); PUT/COPY/POST/LIST
  0,005 USD por 1 000; GET y el resto 0,0004 USD por 1 000; Standard-IA 0,0125 USD/GB-mes. LIST se cobra como PUT.
- Las transiciones de lifecycle cobran por petición. A este volumen (PDF y zips) pesa más el número de versiones
  guardadas que la clase de almacenamiento: primero expirar, luego transicionar.
- Fuentes: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json ·
  https://aws.amazon.com/s3/pricing/

### 4.4 Egreso: sacar datos de S3
- **Regla:** antes de un flujo que saca datos de S3 a internet (shortcut de Fabric, copia a Synapse, descargas
  directas por URL prefirmada), estimar GB/mes por la tarifa de egreso.
- **Tarifa en `us-east-1`:** los primeros 100 GB/mes son gratis, sumando todos los servicios y regiones (salvo
  China y GovCloud). Después, `DataTransfer-Out-Bytes` a internet: 0,09 USD/GB los primeros 10 TB/mes, 0,085 los
  40 TB siguientes, 0,07 los 100 TB siguientes y 0,05 por encima de 150 TB.
- **Sin cargo:** S3 → CloudFront (la página de precios lo lista como excepción y la Price List lo pone en 0,00).
  Desde CloudFront se paga su propia salida: 0,085 USD/GB en Norteamérica, con 1 TB/mes gratis (ver skill
  `aws-cloudfront-waf`). Dentro de la región, S3 → Lambda por el endpoint gateway no
  es egreso a internet.
- **Porqué:** el egreso es el costo de S3 que más crece con el uso y no aparece en un emulador local.
- Fuentes: https://aws.amazon.com/s3/pricing/ (los 100 GB y la excepción de CloudFront) ·
  https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json
  (tramos, publicación 2026-11-19; mismo dato que `msft-fabric`)

## 5. URLs prefirmadas

- **Regla:** si una app entrega objetos privados (p. ej. PDF de informes), usar URL prefirmada de `GET` de pocos minutos (AWS usa 300 s en
  su ejemplo), firmada por un rol de sesión única por emisión, y registrar la emisión (usuario opaco, ARN de sesión,
  clave, expiración) sin guardar la URL.
- **Porqué:** la URL es un token al portador: quien la tenga accede hasta que caduca. Con credenciales temporales
  (Lambda) caduca cuando caduca la sesión, aunque pida más. Con usuario IAM y SigV4, máximo 7 días.
- **Limitar:** `s3:signatureAge` en la política (ejemplo de AWS: negar si pasa de 600 000 ms), red con
  `aws:SourceVpce` o `aws:SourceIp`. CloudTrail marca la petición con `AuthenticationMethod = QueryString` y
  `X-Amz-Expires`.
- **Cuidado:** los server access logs guardan el Request-URI con firma y token STS: restringir y cifrar ese destino.
- **Nota:** con SSE-KMS, el rol que firma necesita también `kms:Decrypt` sobre la CMK para que la URL funcione.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html ·
  https://docs.aws.amazon.com/prescriptive-guidance/latest/presigned-url-best-practices/introduction.html

## 6. Logs y monitoreo

### 6.1 CloudTrail data events vs server access logs
- AWS recomienda CloudTrail para acciones de bucket y de objeto. Data events: entrega cada 5 min, validación de
  integridad, filtro por prefijo, se cobran. Server access logs: best effort, horas de retraso, sin cargo extra
  (solo almacenamiento), incluyen fallos de autenticación y acciones de lifecycle.
- **Nota:** para acotar costo, data events (lectura y escritura) solo sobre el bucket sensible; S3.22/S3.23 piden
  todos los buckets: decidir. Ver skill `aws-deteccion`.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/logging-with-S3.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/s3-controls.html

### 6.2 Server access logs (si se activan)
- Destino en la misma región y cuenta, con SSE-S3 (no KMS), sin Object Lock ni retención por defecto, sin Requester
  Pays, distinto del origen (si no, bucle). Permiso vía política a `logging.s3.amazonaws.com`; con ACL apagadas no
  sirven *target grants*.
- Alternativa: entregarlos a un log group de la misma región (`put-delivery-source` con `S3_SERVER_ACCESS_LOGS`,
  `put-delivery-destination`, `create-delivery`; permiso `s3:AllowVendedLogDeliveryForResource`). Admite KMS; tarda
  15-20 min en propagarse y no trae histórico. Se paga la ingesta de CloudWatch Logs.
  (https://docs.aws.amazon.com/AmazonS3/latest/userguide/sal-cw-enabling.html, 2026-12-22)
- Data events de CloudTrail: 0,10 USD por 100 000 eventos entregados (https://aws.amazon.com/cloudtrail/pricing/).
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/enable-server-access-logging.html

### 6.3 Métricas y servicios gestionados
- Vigilar `4xxErrors`, `PutRequests`, `GetRequests`, `DeleteRequests`; alarma ante cambios de política, lifecycle o
  ACL. GuardDuty S3 Protection analiza eventos de S3; Macie detecta datos personales (útil para un bucket de informes).
- Fuente: https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html

## 7. Nombres y ciclo de vida del bucket

- **Account regional namespace:** nombre `<prefijo>-<cuenta>-<región>-an`, cabecera
  `x-amz-bucket-namespace: account-regional`. Solo tu cuenta puede crear ese nombre; recomendado como buena práctica
  de seguridad. No disponible en Bahrein ni EAU. Se puede exigir con `s3:x-amz-bucket-namespace` en IAM/SCP/RCP.
  La página no dice que un bucket existente pueda migrarse: renombrar implica bucket nuevo y copia.
- **Namespace global:** el nombre se libera al borrar y otra cuenta lo puede tomar. Con 10 000 buckets por cuenta no
  hace falta borrar: vaciar y conservar. No asumir que un nombre está libre; usar *bucket owner condition* si hay
  riesgo de nombre equivocado.
- Nombre y región no se cambian tras crear. 3 a 63 caracteres; el sufijo regional cuenta.
- **Nota:** migrar al namespace regional es una decisión para un entorno nuevo, antes de tener datos.
- Fuentes: https://docs.aws.amazon.com/AmazonS3/latest/userguide/gpbucketnamespaces.html ·
  https://docs.aws.amazon.com/AmazonS3/latest/userguide/BucketRestrictions.html

## 8. Terraform (proveedor 6.x)

- Un recurso por subconfiguración: `aws_s3_bucket_policy`, `_public_access_block`, `_ownership_controls`,
  `_server_side_encryption_configuration`, `_versioning`, `_lifecycle_configuration`, `_logging`,
  `_object_lock_configuration`. Un bucket tiene **una** política: si dos módulos la escriben, se pisan.
- `aws_s3_bucket_lifecycle_configuration` (Registry, versión 6.73.0, leído vía API el 2026-11-21):
  - Una sola configuración por bucket; dos recursos sobre el mismo bucket dan diferencia perpetua.
  - `filter {}` vacío = todos los objetos del bucket. `filter` admite vacío o exactamente uno de `prefix`, `tag`, `and`,
    `object_size_greater_than`, `object_size_less_than`. `prefix` a nivel de regla está deprecado.
  - `expired_object_delete_marker` es excluyente con `days`/`date`: va en su propia regla.
  - `noncurrent_version_expiration { noncurrent_days, newer_noncurrent_versions }`;
    `abort_incomplete_multipart_upload { days_after_initiation }`.
  - `transition_default_minimum_object_size`: `all_storage_classes_128K` (defecto) o `varies_by_storage_class`.
  - En bucket versionado, el ejemplo del Registry pone `depends_on = [aws_s3_bucket_versioning.<x>]`.
  - La propagación tarda; S3 dice hasta 15 min para cambios de regla.
- `aws_s3_bucket`: `bucket_namespace` (`account-regional` o `global`, defecto `global`) fuerza recrear el bucket.
  `bucket_prefix` admite hasta 37 caracteres. Object Lock: `object_lock_enabled = true` + recurso
  `aws_s3_bucket_object_lock_configuration`; el bloque `object_lock_configuration` está deprecado.
- Fuentes: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_lifecycle_configuration ·
  https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket
