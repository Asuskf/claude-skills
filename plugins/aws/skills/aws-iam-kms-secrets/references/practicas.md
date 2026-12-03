# Prácticas en detalle: IAM, KMS y Secrets Manager

Cada práctica: regla, por qué y fuente. Leídas el 2026-11-20; cifras revisadas el 2026-11-21
y el 2026-11-28 (precio de KMS y de Access Analyzer, cuotas de KMS). Lo propio de Secrets Manager (nombres, rotación,
extensión de Lambda, borrado) vive en la skill `aws-secrets-manager`; aquí queda solo su lado IAM/KMS.

## IAM

### P1. Credenciales temporales con roles
- Regla: toda carga (Lambda, contenedor de AgentCore, instancias de GameLift, Pipes) usa un rol; nada de access keys.
- Por qué: en Lambda o EC2, AWS entrega credenciales temporales del rol y el SDK las encuentra solo.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html

### P2. Mínimo privilegio y salida de las políticas gestionadas
- Regla: acciones y recursos concretos, con condiciones. Se puede empezar amplio, luego se recorta.
- Por qué: las políticas gestionadas de AWS son para todos los clientes y pueden dar de más.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html

### P3. Recortar con datos: Access Analyzer y "last accessed"
- Regla: generar políticas desde la actividad en CloudTrail y quitar permisos o roles sin uso.
- Por qué: el analizador ve qué servicios y acciones usó un rol en un rango de fechas.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html

### P4. Validar las políticas antes de aplicarlas
- Regla: pasar cada política por `aws accessanalyzer validate-policy`. Hallazgos: security warning, error,
  warning, suggestion. Los custom checks (p. ej. "¿da acceso nuevo?") cuestan 0,002 USD por llamada.
- Por qué: más de 100 checks de gramática y buenas prácticas.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html

### P5. Analizador de acceso externo
- Regla: crear un analizador de acceso externo en cada región donde haya recursos.
- Por qué: revisa políticas de recursos (S3, roles, claves KMS, secretos, SQS, SNS, Lambda, ECR, tablas y streams
  de DynamoDB) y genera un hallazgo si algo es público o de otra cuenta. Reanaliza en unos 30 minutos tras un cambio.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html

### P6. Confused deputy en políticas de recurso y trust
- Regla: cuando un principal de servicio accede a un recurso nuestro, añadir `aws:SourceArn` (más específico) o
  `aws:SourceAccount`. Para organizaciones, `aws:SourceOrgID`.
- Por qué: una política que confía en un servicio sin condición lo autoriza también cuando actúa para otra cuenta
  que conozca el nombre del recurso.
- Nota: los ejemplos oficiales de trust de Lambda y GameLift no traen condición, y la guía de Backup pide las claves
  en políticas de recurso (p. ej. la política de clave para `backup-storage`), no en el trust (revisado 2026-11-28).
  No exigirlas sin probar en una cuenta de pruebas: si el servicio no las envía, el rol deja de asumirse.
- Fuentes: https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html ;
  https://docs.aws.amazon.com/gameliftservers/latest/developerguide/setting-up-role.html ;
  https://docs.aws.amazon.com/lambda/latest/dg/lambda-intro-execution-role.html ;
  https://docs.aws.amazon.com/aws-backup/latest/devguide/cross-service-confused-deputy-prevention.html

### P7. Bucket de CloudTrail con aws:SourceArn
- Regla: en `GetBucketAcl` y en `PutObject`, condición `aws:SourceArn` = ARN del trail; mantener
  `s3:x-amz-acl = bucket-owner-full-control`.
- Por qué: asegura que CloudTrail escribe solo para nuestro trail.
- Nota: para evitar un ciclo, el ARN del trail se puede construir con cuenta, región y nombre sin referenciar el recurso.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html

### P8. Crear y pasar roles con cuidado (iam:PassRole)
- Regla: solo administradores crean roles de servicio arbitrarios; quien pasa un rol no debe obtener así más
  permisos de los que tiene.
- Por qué: crear un rol y adjuntarle cualquier política es una vía de escalada.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-service.html

### P9. Guardarraíles multicuenta y límites de permisos
- Regla: con AWS Organizations, SCP/RCP como guardarraíles; permissions boundaries si se delega crear roles.
- Por qué: no dan permisos, solo limitan el máximo.
- Fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html

## KMS

### P10. Política de clave explícita, con la sentencia de la cuenta
- Regla: escribir la política de la CMK. Mantener la sentencia que da `kms:*` a `arn:aws:iam::<cuenta>:root`
  (habilita IAM) y añadir aparte las sentencias para principales de servicio.
- Por qué: sin política propia, la clave solo tiene esa sentencia y no se puede autorizar a un principal de
  servicio (p. ej. CloudWatch para SNS). Sin la sentencia de la cuenta, las políticas IAM no sirven y la clave puede
  quedar inmanejable. KMS rechaza políticas que dejen sin `PutKeyPolicy` a quien la cambia (lockout check).
- Fuente: https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html

### P11. Separar administradores y usuarios de la clave
- Regla: los administradores gestionan (incl. `ScheduleKeyDeletion`) pero no cifran; los usuarios cifran y crean
  grants solo para recursos de AWS (`kms:GrantIsForAWSResource`).
- Por qué: un administrador puede cambiar la política y darse más permisos; gestionar tags y alias también controla
  el acceso (ABAC).
- Fuente: https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html

### P12. kms:ViaService y encryption context
- Regla: en IAM o en la política de clave, limitar cada uso a las llamadas que hace el servicio integrado:
  `kms:ViaService` = `dynamodb.<región>.amazonaws.com`, `s3.…`, `secretsmanager.…`, `rds.…`, `ecr.…`, `sqs.…`,
  `sns.…`, `backup.…`, `lambda.…`. Afinar más con `kms:EncryptionContext:*` cuando el servicio documenta su contexto
  (Secrets Manager usa `SecretARN` y `SecretVersionId`).
- Por qué: sin la condición, el rol puede usar la clave directamente (`Decrypt` de cualquier texto cifrado con ella).
  Todas las claves gestionadas por AWS usan `kms:ViaService`. No usar `ForAllValues` con el encryption context:
  coincide también con solicitudes sin contexto.
- Fuentes: https://docs.aws.amazon.com/kms/latest/developerguide/least-privilege.html ;
  https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html

### P13. Principales de servicio en la política de clave
- Regla: si un servicio usa la clave como principal propio (CloudTrail, CloudWatch hacia SNS), añadir
  `aws:SourceArn`/`aws:SourceAccount` además del encryption context.
- Por qué: los valores de origen solo llegan cuando la solicitud viene de otro servicio; evita confused deputy.
- Fuente: https://docs.aws.amazon.com/kms/latest/developerguide/least-privilege.html

### P14. SNS cifrado que recibe eventos de servicios
- Regla: el tópico que recibe alarmas de CloudWatch (`cloudwatch.amazonaws.com`) o eventos de EventBridge
  (`events.amazonaws.com`) debe usar una CMK cuya política dé `kms:GenerateDataKey*` y `kms:Decrypt` a ese
  principal. Para EventBridge no se admiten las condiciones `aws:Source*` en la política de KMS.
- Por qué: la clave gestionada `aws/sns` no se puede editar para dar acceso a esos servicios.
- Budgets publica como `budgets.amazonaws.com`: con tópico cifrado necesita una CMK que le dé permiso, y además una
  política del tópico que le permita `SNS:Publish` (con `aws:SourceAccount` y `aws:SourceArn` =
  `arn:aws:budgets::<cuenta>:*`). GameLift (revisado 2026-11-28): la política de la CMK da `kms:Decrypt` y
  `kms:GenerateDataKey` a `gamelift.amazonaws.com` con `aws:SourceArn` de la cola (`gamesessionqueue/<nombre>`) y
  `kms:EncryptionContext:aws:sns:topicArn` del tópico; el tópico necesita además política que le deje `sns:Publish`
  con el mismo `aws:SourceArn`.
- Fuentes: https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html ;
  https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-sns-policy.html ;
  https://docs.aws.amazon.com/gameliftservers/latest/developerguide/queue-notification.html

### P15. Rotación automática
- Regla: dejar `enable_key_rotation = true`. Periodo 365 días por defecto, configurable entre 90 y 2560; existe
  rotación bajo demanda. `kms:RotationPeriodInDays` puede imponer un mínimo.
- Por qué: cambia solo el material actual; el ID, el ARN y la política no cambian y KMS descifra con el material
  correcto, así que no hay cambios en las apps. No re-cifra datos ni protege de una data key filtrada.
- Costo: +1 USD/mes en la 1.ª y en la 2.ª rotación; después no suma.
- Fuentes: https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html ; https://aws.amazon.com/kms/pricing/

### P16. Borrado de la clave
- Regla: deshabilitar antes de borrar; ventana de 7 a 30 días (30 por defecto; puede tardar hasta 24 h más);
  alarma de CloudWatch si alguien la intenta usar en la espera. `kms:ScheduleKeyDeletionPendingWindowInDays` y
  `kms:TrailingDaysWithoutKeyUsage` pueden impedir ventanas cortas o borrar claves en uso.
- Por qué: es irreversible; todo lo cifrado queda irrecuperable.
- Fuentes: https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html ;
  https://docs.aws.amazon.com/kms/latest/developerguide/conditions-kms.html

### P17. Una clave o varias
- Regla: separar claves cuando se necesitan permisos o auditoría distintos por grupo de datos. RDS recomienda
  poder separar el cifrado de la BD del de sus credenciales.
- Por qué: con una clave, cualquier rol con `kms:Decrypt` sin condición puede descifrar todo lo que lea.
- Costo: cada clave 1-3 USD/mes; las solicitudes cuestan igual.
- Fuentes: https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html ;
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html ; https://aws.amazon.com/kms/pricing/

### P18. Cuota de solicitudes
- Regla: vigilar la cuota compartida de operaciones simétricas (100 000/s en us-east-1, us-west-2 y eu-west-1;
  10 000 o 20 000 en otras regiones). Las llamadas de servicios
  en nuestro nombre cuentan. S3 Bucket Keys y la caché de data keys reducen llamadas.
- Fuente: https://docs.aws.amazon.com/kms/latest/developerguide/requests-per-second.html

## Secrets Manager (solo el lado IAM/KMS)

Nombres, etiquetas, rotación, extensión de Lambda, caché, borrado y alarmas de secretos: skill `aws-secrets-manager`
(su `practicas.md`). Aquí quedan P19 y P25.

### P19. Clave del secreto y permiso del lector
- Regla: por defecto, `aws/secretsmanager` (sin costo). Con CMK, limitar la clave con
  `kms:ViaService = secretsmanager.<región>.amazonaws.com` y con el contexto `SecretARN`.
- Por qué: quien lee el secreto necesita `kms:Decrypt` sobre esa clave; quien lo escribe, `GenerateDataKey`.
  Cambiar la clave re-cifra AWSCURRENT, AWSPENDING y AWSPREVIOUS.
- Fuentes: https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html ;
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html ;
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html

### P20-P24. Movidas a `aws-secrets-manager` (2026-11-28)
- Rotación del `rds!` y clientes que cachean, extensión Parameters and Secrets, rotación de secretos propios, borrado
  y ventana de recuperación, y acceso por red o política de recurso: ver `aws-secrets-manager`.

### P25. Usuario de la aplicación en Aurora
- Regla: el usuario maestro queda para administración; la app usa un usuario con permisos propios (o IAM auth).
- Por qué: deriva del mínimo privilegio; además RDS administra y rota el maestro.
- Fuentes: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html ;
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html
