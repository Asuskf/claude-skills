# Secrets Manager: detalle de cada práctica

Cada práctica dice qué hacer, por qué y de dónde sale. IAM y KMS en general (trust policies, `kms:ViaService` en
todos los roles, política de la CMK, Access Analyzer) están en `aws-iam-kms-secrets`; aquí solo lo propio de Secrets
Manager y de Parameter Store (rotación y caché del `rds!` en §7-§8, rotación propia en §6, borrado en §10, red y
política de recurso en §4). Páginas leídas: `fuentes.md`.

## 1. Qué va en Secrets Manager y qué no

- **Secrets Manager** es para credenciales, claves de API y tokens. AWS lo dice en la tabla de Parameter Store:
  secretos como credenciales o claves de API van en Secrets Manager, que trae rotación y réplica.
  (https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)
- **Parameter Store `String`** es para "endpoint URLs, or resource identifiers" (misma fuente). Es lo que corresponde
  a ids de Cognito, URL de API y dominio de auth: valores que el navegador ve de todas formas.
- **No** van en Secrets Manager: credenciales AWS (roles de IAM), claves de cifrado (KMS), certificados (ACM).
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)
- `SecureString` de Parameter Store no reemplaza a Secrets Manager para credenciales: no rota.
  (https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)

## 2. Nombres y jerarquía

- Nombre: 1 a 512 caracteres alfanuméricos y `/_+=.@-`. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/create_secret.html)
- El ARN termina en `-` + 6 caracteres al azar. Para conceder por nombre exacto: `nombre-??????`. Con `nombre-*` se
  cuela también `nombre-<lo que sea>`. Si se borra y recrea con el mismo nombre, el permiso por patrón alcanza al
  nuevo. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_iam-policies.html)
- Un prefijo con `/` permite conceder una ruta entera: `secret:TestEnv/*` (misma fuente). Por eso un nombre como
  `<app>/<entorno>/interno/<componente>/<nombre>` convierte cada nivel en una frontera de IAM.
- En Terraform, para roles de servicio, usar el ARN del recurso (`aws_secretsmanager_secret.x.arn`), que ya incluye el
  sufijo: es la forma más estrecha. El patrón `-??????` sirve cuando el secreto está en otro estado o repo.
- **Nombre, descripción y etiquetas no se cifran**, tampoco la configuración de rotación ni el ARN de la clave.
  Nada sensible en ellos. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html)
- Los secretos gestionados por un servicio llevan `ServiceID!` (RDS: `rds!cluster-<uuid>`); solo los crea el servicio
  y su nombre no se elige. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/service-linked-secrets.html ;
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html)
- Parameter Store: jerarquía con `/`, hasta 15 niveles; IAM por ruta (`/myapp/prod/*` sí, `/myapp/dev/*` no).
  (https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-paramstore-hierarchies.html ;
  https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)

## 3. Etiquetas y ABAC

- Hasta 50 etiquetas; claves 1-128 y valores 0-256 caracteres; distinguen mayúsculas; `aws:` reservado.
  Sirven para buscar, controlar acceso y repartir costos.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/managing-secrets_tagging.html)
- ABAC: `secretsmanager:ResourceTag/<k>` o `aws:ResourceTag/<k>` igual a `${aws:PrincipalTag/<k>}`.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access-abac.html)
- Al crear: `aws:RequestTag/<k>` y `aws:TagKeys` existen en `CreateSecret`, `TagResource` y `UntagResource`; así se
  obliga a que todo secreto nuevo nazca con las etiquetas obligatorias (p. ej. componente y visibilidad) y se impide
  que alguien cambie la etiqueta para ganar acceso. `secretsmanager:Name` solo existe en `CreateSecret`.
  (https://docs.aws.amazon.com/service-authorization/latest/reference/list_awssecretsmanager.html)
- Security Hub `SecretsManager.5` (Baja) falla si el secreto no tiene las claves de `requiredTagKeys`.
  (https://docs.aws.amazon.com/securityhub/latest/userguide/secretsmanager-controls.html)
- Aurora crea su `rds!` con `secretsmanager:TagResource` a nombre de quien crea el clúster; la página de Aurora no
  dice si hereda las etiquetas del clúster. Si una etiqueta obligatoria hace falta ahí, **POR VERIFICAR** en una
  cuenta de prueba. (https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html)

**Prefijo de ARN o ABAC.** ARN exacto para los roles de servicio: cada Lambda o runtime lee una lista corta y
conocida, y el ARN es fijo en Terraform. ABAC (etiqueta de componente del secreto = la del rol) para los permission
sets de personas de IAM Identity Center, donde los secretos cambian y los roles no. Las dos a la vez: deny de
`TagResource`/`UntagResource` sobre las etiquetas de control salvo para el rol que aplica la infraestructura.
Opinión propia, apoyada en las dos fuentes de arriba.

## 4. Políticas de identidad, de recurso y de red

- Preferir política de identidad (en el rol). La de recurso sirve para un secreto con varios principales o para
  cuentas cruzadas. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_resource-policies.html)
- En políticas de identidad que permiten `PutResourcePolicy`, exigir `secretsmanager:BlockPublicPolicy = true`.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
- `aws:SourceIp` rompe a los servicios que llaman por ti (Lambda de rotación); restringir por `aws:SourceVpce` o
  `aws:SourceVpc`, sabiendo que también puede cortar a esos servicios. (misma fuente)
- Principal de servicio en la política de un secreto: `aws:SourceArn` + `aws:SourceAccount`.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_resource-policies.html)
- `BatchGetSecretValue` y `ListSecrets` piden `Resource = "*"`; el límite real lo pone `GetSecretValue` por ARN.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_iam-policies.html)
- Exigir CMK: deny de `CreateSecret`/`UpdateSecret` si `secretsmanager:KmsKeyArn` es la clave `aws/secretsmanager`, y
  otro deny, **solo de `CreateSecret`**, si es nulo. En `UpdateSecret` el deny por nulo bloquearía toda actualización
  que no mande la clave. Por lo mismo, el primer deny va con `StringLike`, no con `StringLikeIfExists`: si la clave
  falta, `IfExists` da verdadero y bloquea. Ojo: el ejemplo de AWS sí usa `StringLikeIfExists`. **POR VERIFICAR** si
  `UpdateSecret` con `KmsKeyId=""`, que vuelve a la clave de AWS, envía `KmsKeyArn` y activa el deny. (misma fuente ·
  https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html)
- Política del endpoint de VPC: limitar `GetSecretValue` a los ARN que usa la VPC; la política por defecto da acceso
  total. La red del endpoint está en `aws-vpc`.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/vpc-endpoint-overview.html)

## 5. KMS: cuántas CMK de secretos

Lo que dicen las fuentes:
- "For most cases, we recommend using the `aws/secretsmanager` AWS managed key" (sin costo). CMK cuando hace falta
  acceso desde otra cuenta o una política de clave propia.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
- Se puede usar la misma clave o claves distintas por secreto; distintas sirven "to set custom permissions on the keys
  for a group of secrets" o para auditar. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html)
- Cada `GenerateDataKey`/`Decrypt` lleva el contexto `SecretARN` y `SecretVersionId`: sirve de condición y de pista
  en CloudTrail. Las llamadas de validación al asignar la clave llevan `SecretVersionId = RequestToValidateKeyAccess`.
  La página dice que vale "a string condition operator" sobre ese contexto. (misma fuente)
- Aurora permite separar la clave de la base de la de las credenciales, y **no deja cambiar la clave del secreto
  gestionado después**. (https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html)

Lección general (opinión apoyada en las fuentes de arriba):
- Una CMK **dedicada a secretos por cuenta**, separada de la de datos: quien descifra informes o tablas no descifra
  credenciales.
- Con una cuenta por entorno, el aislamiento fuerte lo da la cuenta, no la clave. La separación por componente la pone
  IAM: cada lector con `kms:EncryptionContext:SecretARN` = el ARN exacto de su secreto (`StringEquals`). Ver
  `aws-iam-kms-secrets`.
- Conceder por ruta (`StringLike` con `.../interno/<componente>/*`): la página admite operadores de cadena, pero
  ninguna fuente lo muestra con comodín: **probar en una cuenta de prueba** antes de depender de ello.
- Una CMK por componente cuesta ≈ 1 USD/mes por clave (https://aws.amazon.com/kms/pricing/) sin frontera nueva mientras los componentes compartan cuenta y
  administradores. Revisarlo si un componente pasa a otra cuenta.
- `aws/secretsmanager` no admite política propia y bloquea la réplica entre cuentas.
- Mover el `rds!` a otra clave obliga a apagar y volver a encender `manage_master_user_password` (contraseña nueva):
  hacerlo en una ventana y primero en un entorno de prueba.

## 6. Rotación

- Rotar: un secreto que no cambia en mucho tiempo es más fácil de comprometer; mínimo cada 4 horas.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
- Tipos: **gestionada** (Aurora, RDS, Cognito; sin Lambda), externa de socios y **por Lambda** para lo demás.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotating-secrets.html)
- La gestionada termina en ~1 min; mientras, una conexión nueva puede leer la versión anterior. Recomiendan que la app
  use un usuario propio con mínimo privilegio y no el maestro.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html)
- Por Lambda: cuatro pasos `create_secret`, `set_secret`, `test_secret`, `finish_secret`; si un paso falla, reintenta
  dentro de la ventana. Un cambio manual del valor cuenta como rotación.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_lambda.html)
- **Usuario único**: la más simple, sirve para la mayoría; hay un instante en que la credencial vieja ya no vale:
  reintentar con backoff. **Usuarios alternados**: dos usuarios, alta disponibilidad, pide un superusuario en otro
  secreto. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html)
- Para claves compartidas entre dos partes (un encabezado secreto entre CDN y origen, una clave de API entre dos
  servicios) el equivalente a "alternados" es aceptar `AWSCURRENT` y `AWSPREVIOUS` en quien valida. Revocar un valor
  filtrado exige dos rotaciones, con la espera del paso 5 entre ambas o aceptando un corte breve.
- Orden para rotar a mano una clave compartida (deducción propia: AWS no lo documenta; probarlo antes):
  1. Escribir el valor nuevo solo como pendiente (`put-secret-value --version-stages AWSPENDING`). Quien valida
     acepta `AWSCURRENT`, `AWSPREVIOUS` y, si existe, `AWSPENDING`.
  2. Esperar más que el TTL de caché de quien valida (300 s por defecto en la extensión).
  3. Pasar quien envía al valor nuevo. CloudFront no relee el secreto: hay que actualizar la cabecera de origen y
     esperar a que termine el despliegue.
  4. Promover con `update-secret-version-stage`: mover `AWSCURRENT` a la versión nueva (`--move-to-version-id`)
     indicando la que la tenía (`--remove-from-version-id`); sin ese dato, falla.
  5. Esperar más que el TTL más largo, el de quien valida o el de quien envía, antes de otra rotación.

  Promover antes del paso 3 deja un hueco: el valor viejo pasa a `AWSPREVIOUS`, pero la extensión cachea cada etiqueta
  por separado (deducido; la página no lo dice). Quien valida puede tener ya el nuevo en `AWSCURRENT` y todavía el
  antepenúltimo en `AWSPREVIOUS`, y rechaza el viejo hasta un TTL. Si quien envía lee `AWSCURRENT` y solo cambia al
  promover, quien valida debe refrescar las tres etiquetas juntas, leyendo `AWSCURRENT` antes que `AWSPREVIOUS`: con
  el SDK y caché propia, o con `SECRETS_MANAGER_TTL=0` en la extensión.
  (https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html ·
  https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_UpdateSecretVersionStage.html, 2026-12-22)
- Etiquetas de versión: `AWSCURRENT` (lo que devuelve por defecto), `AWSPREVIOUS`, `AWSPENDING` (durante la rotación).
  Hasta 20 etiquetas; las versiones sin etiqueta se borran pasadas 100 y con más de 24 h.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/whats-in-a-secret.html)
- No escribir el valor (`PutSecretValue`/`UpdateSecret`) más de una vez cada 10 minutos sostenido: se llega al tope de
  100 versiones. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/reference_limits.html)
- Sin rotación automática fallan SecretsManager.1 y .4 (§11); la rotación por Lambda cada 30-90 días los cierra.

## 7. Leer secretos: caché y extensión de Lambda

- Cachear en el cliente y releer solo cuando haga falta.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
- Extensión AWS Parameters and Secrets: HTTP en `localhost:2773`, cabecera `X-Aws-Parameters-Secrets-Token`, caché de
  300 s y 1 000 entradas. Variables: `SECRETS_MANAGER_TTL` (0-300), `SSM_PARAMETER_STORE_TTL` (0-300),
  `PARAMETERS_SECRETS_EXTENSION_CACHE_ENABLED`, `..._CACHE_SIZE` (0-1000), `..._MAX_CONNECTIONS` (3),
  `..._LOG_LEVEL` (INFO), `..._HTTP_PORT`, `SECRETS_MANAGER_TIMEOUT_MILLIS` y `SSM_PARAMETER_STORE_TIMEOUT_MILLIS`
  (0 = sin timeout). Con rotación frecuente, bajar el TTL o pedir `versionStage=AWSCURRENT`.
  (https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html, releída 2026-11-28)
- El ejemplo oficial toma el token de sesión de la cadena de credenciales **dentro del handler**, para que siga
  vigente tras una restauración de SnapStart (misma fuente). Tomarlo de `AWS_SESSION_TOKEN` al arrancar sirve solo
  mientras no se active SnapStart.
- En el cliente: pedir `versionStage` explícito, cortar con un timeout propio y no poner el ARN ni el valor en el
  error. Fijar también `SECRETS_MANAGER_TIMEOUT_MILLIS`: si no, la llamada de la extensión sigue abierta y ocupa una
  de sus 3 conexiones.
- Clientes que cachean una contraseña rotada: TTL corto, o releer al fallar la autenticación (en PostgreSQL, `28P01`).
  La extensión puede devolver hasta 300 s el valor viejo. Detalle en `aws-aurora-serverless`.
- Lambda en VPC: hace falta el endpoint de interfaz de Secrets Manager.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html)
- Reintentar con backoff ante `ThrottlingException` y errores transitorios.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/reference_limits.html) Fuera de la extensión, cliente
  del SDK con timeouts y reintentos acotados.

## 8. Secreto gestionado por RDS (Aurora)

- Aurora genera la contraseña, la guarda como `rds!cluster-...`, la rota cada 7 días por defecto (se puede cambiar el
  calendario) y la borra con el clúster. La nueva contraseña tiene 28 caracteres. Se cobra como secreto.
  (https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html, releída 2026-11-28)
- No sirve con Blue/Green, global database, réplicas de lectura entre regiones ni replicación externa de binlog. Si el
  secreto tiene réplica entre regiones, no se puede apagar la gestión hasta quitarla. Estado `impaired` si RDS pierde
  acceso al secreto o a la clave: se lee pero no rota. (misma fuente)
- Quien crea el clúster necesita `secretsmanager:CreateSecret`, `TagResource` y `kms:DescribeKey`; con CMK, también
  `kms:Decrypt`, `GenerateDataKey` y `CreateGrant`. (misma fuente)
- SCP o política con `rds:ManageMasterUserPassword = false` en deny para impedir contraseñas manuales; sumar
  `rds:ModifyDBCluster` si también se quiere impedir apagarla después. (misma fuente)
- El usuario de app (`aws-iam-kms-secrets`, `aws-aurora-serverless`) lleva su propio secreto en la jerarquía
  `interno` (p. ej. `.../interno/<componente>/db-app`), rotado por Lambda con usuario único.

## 9. Réplica

- Replica valor, etiquetas y política; solo rota la primaria. Se puede leer desde otra región llamando al endpoint de
  la región del secreto, sin replicar. No se borra la primaria con réplicas vivas. Entre cuentas, la réplica exige una
  CMK en la cuenta destino.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/replicate-secrets.html ;
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/manage_delete-secret.html ;
  https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html)
- Con una región por cuenta y sin compartir secretos entre cuentas no hace falta; solo para recuperación ante
  desastre en otra región. Precio de la réplica: **POR VERIFICAR**.

## 10. Borrado y recuperación

- Borrar deja el secreto inaccesible y lo elimina tras 7 a 30 días; sin cargo mientras espera; `restore-secret` lo
  recupera. `--force-delete-without-recovery` es irreversible.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/manage_delete-secret.html)
- En Terraform, `recovery_window_in_days = 0` borra sin ventana. Si llega por variable, ponerle una `validation` que
  acepte solo 0 o 7-30: un 1-6 falla recién al borrar.
- Alarma si alguien pide un secreto en espera de borrado: filtro de métrica sobre CloudTrail
  `{ $.eventName = "GetSecretValue" && $.errorMessage = "*secret because it was marked for deletion*" }`.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/monitoring_cloudwatch_deleted-secrets.html)
- Condición `secretsmanager:ForceDeleteWithoutRecovery` y `secretsmanager:RecoveryWindowInDays` para impedir
  borrados inmediatos fuera de los entornos desechables (por ejemplo, en una SCP).
  (https://docs.aws.amazon.com/service-authorization/latest/reference/list_awssecretsmanager.html)

## 11. Monitoreo y cumplimiento

- CloudTrail registra todas las llamadas como eventos de gestión.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/monitoring-cloudtrail.html)
- EventBridge: evento nativo `Secret Label Updated` con `labelUpdated = AWSCURRENT` para saber que cambió el valor;
  por CloudTrail, `PutResourcePolicy`, `DeleteResourcePolicy`, `RotationSucceeded`, etc. El ARN puede venir como `arn`
  o `aRN`. (https://docs.aws.amazon.com/secretsmanager/latest/userguide/monitoring-eventbridge.html)
- Config: `secretsmanager-secret-unused`, `secretsmanager-using-cmk`, `secretsmanager-rotation-enabled-check`,
  `secretsmanager-scheduled-rotation-success-check`, `secretsmanager-secret-periodic-rotation`.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/configuring-awsconfig-rules.html)
- Security Hub CSPM: SecretsManager.1 rotación automática (Media); .2 rotó bien (Media); .3 sin uso en 90 días
  (Media); .4 rotado en 90 días (Media); .5 etiquetado (Baja).
  (https://docs.aws.amazon.com/securityhub/latest/userguide/secretsmanager-controls.html)
- Costos: alarma de facturación y Cost Anomaly Detection.
  (https://docs.aws.amazon.com/secretsmanager/latest/userguide/monitor-secretsmanager-costs.html)

## 12. Patrón público / interno por componente

Principios (opinión apoyada en §1, §2 y §5):
1. **Una cuenta por entorno**: el secreto de prod vive solo en la cuenta de prod. El entorno también va en el nombre
   para que un ARN pegado en el lugar equivocado se note y para que las SCP puedan filtrar por prefijo.
2. **Público** = lo que el navegador del usuario recibe igual. No es secreto, pero conviene una sola fuente:
   Parameter Store `String`, Standard (gratis), en `/<app>/<entorno>/publico/<componente>/<nombre>`. El navegador no
   lee Parameter Store: un paso de CI hace `GetParametersByPath` sobre esa ruta y publica un `config.json` junto al
   frontend. Prohibido `SecureString` bajo `publico`.
3. **Interno** = secreto de verdad. Secrets Manager `<app>/<entorno>/interno/<componente>/<nombre>`, con el mismo
   valor de componente que la etiqueta de componente de los recursos, etiqueta de visibilidad `interno` y la CMK de
   secretos de la cuenta.
4. **Configuración interna no secreta** (nombres de tablas, colas, URL entre servicios) viaja por variables de
   entorno. Solo si otro repo la necesita, Parameter Store `String` en `/<app>/<entorno>/interno/<componente>/...`.
5. **Dueño y lector**: el componente dueño es quien define el valor; los que lo leen reciben `GetSecretValue` sobre
   ese ARN exacto, no sobre la ruta del otro componente.

**Cómo agregar un secreto.** En el módulo del dueño: `aws_secretsmanager_secret` con el nombre de la jerarquía,
`kms_key_id` = la CMK de secretos, las etiquetas obligatorias y `recovery_window_in_days` por variable validada.
Salida con el ARN; cada lector recibe el ARN por variable y su permiso según `aws-iam-kms-secrets`. El valor: fuera de
Terraform, o write-only (§13). Conviene una prueba que revise nombre, etiquetas y CMK de todo secreto bajo el prefijo.

**Cómo agregar un valor público.** Un módulo que reciba un mapa `<componente>/<nombre> → valor` y cree un
`aws_ssm_parameter` `String` por entrada, con una `validation` que rechace componentes desconocidos.

Para personas, el rol que crea secretos lleva un deny de `CreateSecret` si falta `aws:RequestTag/<visibilidad>` o si
`secretsmanager:Name` no empieza por `<app>/<entorno>/` (§3). No aplicarlo al rol que crea clusters con
`manage_master_user_password`: necesita `CreateSecret` y el secreto se llama `rds!…`.

## 13. Terraform y el estado

- `aws_secretsmanager_secret_version` acepta `secret_string`, `secret_binary` o `secret_string_wo` (write-only, con
  `secret_string_wo_version` para forzar el cambio; Terraform ≥ 1.11). Con `version_stages` explícito, incluir
  `AWSCURRENT` en la versión actual o habrá diferencia perpetua.
  (https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/secretsmanager_secret_version.html.markdown)
- Write-only no saca el valor del estado si el mismo valor va a otro recurso sin argumento write-only (p. ej.
  `custom_header` de CloudFront): en ese caso, aceptarlo por escrito y cifrar el backend del estado.
- Un secreto cuyo valor se carga fuera de Terraform (sin `aws_secretsmanager_secret_version`) nunca pasa por el
  estado; el lector debe tolerar que aún no tenga valor.
- Para un secreto nuevo que Terraform genere y que nadie más necesite en el plan: `ephemeral "random_password"` +
  `secret_string_wo`. Detalle general en `terraform-aws`.
