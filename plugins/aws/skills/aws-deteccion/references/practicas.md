# Prácticas de detección en detalle

Cada práctica: regla, porqué y fuente. Lectura: 2026-11-20; revisión de hechos: 2026-11-21; refinamiento (precios,
Config.1, Terraform): 2026-11-28. Cómo aplica a un proyecto concreto va en su `docs/skills/aws-deteccion.md`.

## CloudTrail

### C1. Trail multirregión con gestión de lectura y escritura
- Regla: al menos un trail multirregión que registre eventos de gestión `ALL` (lectura y escritura) y eventos
  globales (IAM, STS).
- Porqué: el historial de eventos de la consola dura 90 días y no es registro permanente. Un trail multirregión
  detecta actividad en regiones que no usamos, típico de credenciales robadas.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html y
  https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html

### C2. Validación de integridad y su uso
- Regla: `enable_log_file_validation = true` y validar con `aws cloudtrail validate-logs` en auditorías.
- Porqué: CloudTrail crea cada hora un digest firmado (SHA-256 y RSA) que encadena el anterior. Permite probar
  que un log no cambió, que se borró o que no hubo entregas en un periodo. Los digests van en otra carpeta del
  mismo bucket; se puede dar una política más estricta a esa carpeta.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html

### C3. SSE-KMS con CMK propia
- Regla: dar al trail `kms_key_id`. La clave va en la misma región que el bucket.
- Porqué: sin clave el trail cifra con SSE-S3. Con SSE-KMS leer un log exige dos permisos (S3 y `kms:Decrypt`),
  y el descifrado es transparente para quien tiene ambos. Falla CloudTrail.2 (severidad media) sin clave.
- Opciones: reutilizar la CMK de datos (hay que añadir statements de CloudTrail a su política) o crear una CMK
  solo para auditoría (separación de funciones; 1,00 USD al mes más solicitudes, https://aws.amazon.com/kms/pricing/).
  La decisión es de `aws-iam-kms-secrets`. Una CMK reservada a secretos no debería cifrar también el trail.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/encrypting-cloudtrail-log-files-with-aws-kms.html

### C4. Política de la clave para CloudTrail
- Regla: tres statements mínimos para `cloudtrail.amazonaws.com`:
  1. `kms:GenerateDataKey*` con `StringEquals aws:SourceArn = <ARN del trail>` y
     `StringLike kms:EncryptionContext:aws:cloudtrail:arn = arn:aws:cloudtrail:*:<cuenta>:trail/*`.
  2. `kms:DescribeKey` con `aws:SourceArn`.
  3. `kms:Decrypt` para los lectores, con condición `Null kms:EncryptionContext:aws:cloudtrail:arn = false`.
- Porqué: `aws:SourceArn` evita que otro trail use la clave. `aws:SourceAccount` se admite pero no se recomienda.
  Si la clave se deshabilita o la política está mal, CloudTrail no entrega logs. Con Bucket Keys, CloudTrail
  necesita también `kms:Decrypt` para crear o actualizar el trail.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-kms-key-policy-for-cloudtrail.html

### C5. Política del bucket con `aws:SourceArn`
- Regla: añadir `aws:SourceArn = arn:<partición>:cloudtrail:<región>:<cuenta>:trail/<name>` a `GetBucketAcl` y
  a `PutObject`. Mantener `s3:x-amz-acl = bucket-owner-full-control` y el prefijo `AWSLogs/<cuenta>/*`.
- Porqué: sin la condición, cualquier trail de cualquier cuenta podría escribir en el bucket si conoce el nombre.
- Terraform: armar el ARN con `data.aws_partition`, `data.aws_region` y `var.name`; usar
  `aws_cloudtrail.this.arn` crearía un ciclo con `depends_on`.
- Extra (de la guía de S3 y control S3.5): denegar `aws:SecureTransport = false`. Detalle en
  `aws-s3` (vale para todos los buckets).
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html

### C6. Bucket dedicado y protegido
- Regla: bucket solo para el trail, Block Public Access completo, acceso mínimo, versionado, sin Requester Pays.
- Porqué: el log es prueba forense; su integridad y disponibilidad importan. CloudTrail no entrega a buckets con
  Requester Pays. Lo ideal es una cuenta de archivo de logs aparte.
- Con un trail de organización, el bucket pasa a la cuenta log-archive y su política cambia.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html

### C7. Lifecycle frente a MFA delete
- Regla: elegir uno. S3 no admite lifecycle en buckets con MFA delete.
- Porqué: con retención por lifecycle no cabe MFA delete. Si auditoría pide inmutabilidad, evaluar Object
  Lock (ver skill `aws-s3`) en vez de MFA delete.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html

### C8. Si el bucket exige SSE-KMS, permitir AES256
- Regla: una política que niega todo lo que no sea `aws:kms` rompe el trail con validación; incluir `AES256`.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html

### C9. Data events con selectores avanzados
- Regla: no se registran por defecto y todas sus copias se pagan. Si se necesitan (p. ej. quién descargó un PDF
  de un bucket con datos personales), usar `advanced_event_selector` con `eventCategory = Data`, `resources.type = AWS::S3::Object`,
  `resources.ARN StartsWith arn:aws:s3:::<bucket>/` y quizá `readOnly`.
- Porqué: los selectores avanzados filtran por `eventName`, `resources.ARN`, `readOnly`, `userIdentity.arn`.
  Al aplicarlos se sobrescriben los básicos. Nunca registrar el bucket del trail: bucle recursivo de entregas.
  La página ofrece dos salidas: `RecursiveLogging = false` en el trail o entregar a un bucket de otra cuenta.
  En Terraform el argumento es `recursive_logging` de `aws_cloudtrail`; vale `true` si no se declara (doc del
  proveedor, leída el 2026-11-28; comprobar que la versión fijada en el lock lo tenga).
- Aviso de la página (releído el 2026-12-22; la fecha pasó del 21-12-2026 al 18-01-2027): los trails que ya registran
  data events de S3 recibirán dos tipos nuevos, eventos de lifecycle y fallos de autenticación, a la tarifa normal.
  Para no pagarlos, antes de esa fecha: `eventSource` `NotEquals` [`s3lifecycle.amazonaws.com`,
  `s3-authn-errors.amazonaws.com`] (`not_equals` en `field_selector`). Los selectores básicos no pueden filtrarlo.
  (https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-s3-data-events-governance.html)
- Auditoría frente a detección: los data events responden "quién descargó qué objeto". GuardDuty S3 Protection
  (G4) detecta abuso sin data events, pero no deja ese registro por objeto. Se complementan; no se reemplazan.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/logging-data-events-with-cloudtrail.html

### C10. Costos del trail
- Regla: un solo trail de gestión. La primera copia por región es gratis; una segunda copia se paga.
- Porqué: SSE-KMS en buckets genera muchos eventos de gestión de KMS. Se pueden excluir eventos de KMS o de RDS
  Data API en trails adicionales.
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html y
  https://aws.amazon.com/cloudtrail/pricing/

### C11. CloudWatch Logs para alarmas
- Regla: `cloud_watch_logs_group_arn` (con el sufijo `:*`, lo exige CloudTrail) + `cloud_watch_logs_role_arn`.
  El rol confía en `cloudtrail.amazonaws.com`
  y solo puede `logs:CreateLogStream` y `logs:PutLogEvents` sobre `log-stream:<cuenta>_CloudTrail_<región>*`.
- Porqué: permite filtros de métricas y alarmas (login fallido en consola, cambios de IAM). Entrega media de
  unos 5 minutos, sin garantía. Eventos de más de 256 KB no se envían. El log group tiene costo de ingesta y
  retención (ver skill `aws-observabilidad-costos`).
- CloudTrail.5 (FSBP, severidad media) falla si `CloudWatchLogsLogGroupArn` está vacío. La página del control
  dice que su recomendación "does not preclude the use of a different solution".
- Fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/send-cloudtrail-events-to-cloudwatch-logs.html
  y https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html

## GuardDuty

### G1. Fuentes base y planes
- Al activarse, GuardDuty procesa sin configurar nada: Flow Logs de VPC, logs DNS y eventos de gestión de
  CloudTrail (flujos independientes; no necesita un trail propio). Los planes extra son `features`.
- Desde marzo de 2023 los planes nuevos solo existen como `features`; `dataSources` está obsoleto. No se mezclan
  ambos en una petición.
- Nombres: `S3_DATA_EVENTS`, `EKS_AUDIT_LOGS`, `EBS_MALWARE_PROTECTION`, `RDS_LOGIN_EVENTS`,
  `EKS_RUNTIME_MONITORING`, `RUNTIME_MONITORING` (con `EC2_AGENT_MANAGEMENT`, `ECS_FARGATE_AGENT_MANAGEMENT`,
  `EKS_ADDON_MANAGEMENT`), `LAMBDA_NETWORK_LOGS`. El proveedor 6.x admite además `AI_PROTECTION` y `AI_ANALYST`.
- `RDS_LOGIN_EVENTS` lleva la configuración adicional `RDS_DATA_RISK` (actividad de datos).
- Terraform: quitar un `aws_guardduty_detector_feature` no apaga el plan; solo lo saca del estado. Para apagarlo,
  `status = "DISABLED"` y aplicar.
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-features-activation-model.html y
  https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-feature-object-api-changes-march2023.html

### G2. RDS Protection para Aurora PostgreSQL 16
- Login: Aurora PostgreSQL 16.1 o superior. Datos: lista hasta 15.2+ y "versiones mayores siguientes", lo que
  cubre la serie 16. Los datos se activan con
  `RDS_DATA_RISK` y tienen su propia prueba de 30 días. Tabla releída el 2026-11-28 sin cambios para Aurora
  PostgreSQL.
- Al activar GuardDuty por primera vez en una región, RDS Protection se enciende con la prueba gratis. Si no se
  declaran, los planes quedan en el estado que elija AWS y no en el código.
- Detecta fuerza bruta, actores nuevos, lecturas anómalas de filas, borrados y acceso desde IP de Tor.
- Sin infraestructura extra y sin impacto en rendimiento. Aprendizaje de hasta dos semanas.
- Costo Serverless v2: 0,25 USD por ACU al mes en us-east-1, prorrateado por tiempo monitoreado. Con escala a 0 ACU el costo
  sigue al uso. Esa cifra sale del ejemplo de login; la página no da tarifa por ACU para la actividad de datos
  (para instancias aprovisionadas: 1,00 USD login y 3,00 USD datos por vCPU). Tarifa de datos en Serverless v2:
  **POR VERIFICAR** (2026-11-28).
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/rds-protection.html y
  https://aws.amazon.com/guardduty/pricing/

### G3. Lambda Protection
- Mira los logs de red de todas las funciones, en VPC o no, sin activar Flow Logs en las ENI de Lambda.
- Cobra por GB analizado tras filtros inteligentes.
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/lambda-protection.html

### G4. S3 Protection
- Analiza data events de S3 (`GetObject`, `PutObject`, `ListObjects`, `DeleteObject`) de todos los buckets de la
  región, sin activarlos en CloudTrail. Ignora accesos no autenticados.
- Clave para buckets con datos personales. Extended Threat Detection viene activado y recomienda
  S3 Protection para secuencias de ataque sobre datos.
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/s3-protection.html

### G5. Hallazgos a EventBridge y SNS
- Regla EventBridge en el bus `default`: `source = ["aws.guardduty"]`, `detail-type = ["GuardDuty Finding"]` y,
  si se quiere, filtro de `detail.severity` (media, alta y crítica empiezan en 4).
- Destino: el tema SNS de alertas. Su política debe permitir `sns:Publish` a
  `events.amazonaws.com`. Si además se puede acotar con `aws:SourceArn` de la regla es **POR VERIFICAR**: los ejemplos
  de EventBridge van sin `Condition`; probar que la alerta llega.
- Cifrado del tema (2026-11-28): un tema con `alias/aws/sns` no sirve. Para que un
  servicio publique en un tema cifrado, SNS pide una clave gestionada por el cliente que dé
  `kms:GenerateDataKey*` y `kms:Decrypt` al principal del servicio. En la política de KMS no se admiten
  `aws:SourceAccount`, `aws:SourceArn` ni `aws:SourceOrgID` cuando quien publica es EventBridge. Con
  `alias/aws/sns`, la regla no entrega. Se arregla en el tema (`aws-observabilidad-costos`, `aws-iam-kms-secrets`),
  una vez para alarmas, Budgets y EventBridge.
  (fuente: https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html)
- Input transformer: plantilla JSON de una sola línea con la clave `message`; si no, la descripción con saltos
  de línea rompe el JSON y EventBridge descarta el evento.
- Frecuencia: hallazgos nuevos casi en tiempo real; repeticiones agregadas cada 6 h por defecto (15 min o 1 h
  con `finding_publishing_frequency`). Hallazgos archivados por reglas de supresión no se envían.
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html

### G6. Retención de hallazgos
- GuardDuty guarda 90 días. Para más, exportar a S3 (`aws_guardduty_publishing_destination`, con CMK) o guardar
  desde EventBridge.
- Terraform (doc del proveedor, 2026-11-28): `detector_id`, `destination_arn` (bucket con prefijo opcional; por
  defecto `AWSLogs/<cuenta>/GuardDuty/<región>/`), `kms_key_arn` obligatorio y `destination_type = "S3"`. El
  bucket debe dar a `guardduty.amazonaws.com` `s3:PutObject` y `s3:GetBucketLocation`; la clave,
  `kms:GenerateDataKey`. Sin esos permisos la creación falla. El ejemplo del proveedor es demasiado amplio para
  producción (lo dice la propia página).
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html y
  https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/guardduty_publishing_destination.html.markdown

### G7. Costos y prueba
- 30 días gratis por cuenta y región para base, S3, RDS, Lambda y otros; también para cada plan nuevo que no se
  haya usado. Al terminar no se apagan. Malware Protection for S3 no tiene prueba sino capa gratis (1 000
  solicitudes y 1 GB al mes).
- Tramos de us-east-1 (releídos el 2026-11-28): Flow Logs y DNS 1,00 / 0,50 / 0,25 USD por GB (primeros 500 GB,
  siguientes 2 000, resto); S3 Protection 0,80 USD por millón los primeros 500 M y 0,40 los siguientes 500 M.
  La página no menciona costo propio de Extended Threat Detection.
- Métricas horarias en `AWS/GuardDuty` (`AnalyzedCount`, `AnalyzedBytes`, `MonitoredAcuHours`). Llevarlas a la
  calculadora antes de que acabe la prueba.
- Los filtros del trail no reducen lo que GuardDuty analiza.
- Fuente: https://docs.aws.amazon.com/guardduty/latest/ug/monitoring_costs.html

### G8. Todas las regiones
- GuardDuty.1 recomienda activarlo en todas las regiones soportadas, incluso sin uso. Con un solo proveedor en
  Terraform solo se activa en `var.region`. Para otras regiones se necesita un alias de proveedor por región o
  el argumento `region` por recurso del proveedor 6.x (ver skill `terraform-aws`). El precio es por volumen
  analizado, pero la página no dice cuánto cuesta una región sin actividad: **POR VERIFICAR** (2026-11-28).
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/guardduty-controls.html

## Security Hub CSPM

### S1. Nombre y alcance
- Lo que activa `aws_securityhub_account` es **Security Hub CSPM**: controles, estándares, formato
  ASFF, recibe hallazgos de GuardDuty. El "nuevo Security Hub" es otro producto con planes por recurso.
- Solo ve hallazgos posteriores a su activación y solo en la región donde se activa.
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html

### S2. AWS Config es requisito
- Sin el nuevo Security Hub, hay que encender AWS Config a mano (grabador, canal de entrega, rol) en cada región
  donde esté Security Hub CSPM, y antes de activar estándares.
- Si falta, Security Hub reintenta crear reglas el día 0, 1, 3, 7 y luego cada 7 días. Config.1 da `FAILED` y
  los controles `WARNING`.
- Recursos globales (IAM) en una sola región. Grabación diaria es más barata pero retrasa hasta 24 h los
  controles por cambio.
- No grabar `AWS::Config::ResourceCompliance` si Config es solo para Security Hub.
- Las reglas vinculadas al servicio no cuentan en la cuota de reglas gestionadas de Config.
- Config.1 (severidad **crítica**, 2026-11-28) pide tres cosas: Config encendido en la región, grabación de
  todos los tipos de recurso que usan los controles activos, y el rol vinculado `AWSServiceRoleForConfig`. Con un
  rol propio falla, salvo que el parámetro `includeConfigServiceLinkedRoleCheck` (por defecto `true`) se ponga en
  `false`. Daily o continuo no cambia su resultado.
- Terraform: el ejemplo de `aws_config_configuration_recorder` usa un rol propio. Para Config.1, usar
  `role_arn` = ARN de `aws_iam_service_linked_role` con `aws_service_name = "config.amazonaws.com"`. Además hacen
  falta `aws_config_delivery_channel` (bucket) y `aws_config_configuration_recorder_status`: el grabador no
  arranca solo. Todos admiten `region`.
- Costo de Config (us-east-1): 0,003 USD por elemento de configuración en grabación continua, 0,012 USD por
  elemento en grabación diaria (uno por recurso y día con cambios) y 0,001 USD por evaluación de regla en los
  primeros 100 000. La página de Config no dice si las reglas vinculadas de Security Hub se cobran (S5).
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html,
  https://docs.aws.amazon.com/securityhub/latest/userguide/config-controls.html,
  https://aws.amazon.com/config/pricing/ y
  https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/config_configuration_recorder.html.markdown

### S3. FSBP y controles a revisar
- FSBP v1.0.0 incluye, entre otros (lista releída el 2026-11-28): Config.1, CloudTrail.1/.2/.4/.5,
  GuardDuty.1/.5-.13, S3.1/.2/.3/.5/.6/.8/.9/.12/.13, DynamoDB.2/.6, RDS.*, Lambda.1/.2/.5, Cognito.3/.5/.6,
  CloudFront.*, APIGateway.8/.9, SQS.1, SNS.4, KMS.3, SecretsManager.1-.4, BedrockAgentCore.1, Inspector.1-.4 y
  Macie.1/.2.
- No son de FSBP (no saldrán con este estándar): CloudTrail.3/.6/.7 y S3.22/.23 (de CIS u otros marcos) y
  CloudTrail.9, GuardDuty.4 (etiquetado).
- Controles de EKS, ECS, EC2 Runtime y Malware EC2 (GuardDuty.5/.7/.8/.11/.12/.13) fallarán sin aportar:
  desactivarlos con `aws_securityhub_standards_control` (`control_status = "DISABLED"` y `disabled_reason`
  obligatorio) o con la configuración central, con la razón escrita.
- Inspector.1-.4 y Macie.1/.2 también fallarán mientras no se activen esos servicios. No son de este módulo ni
  tienen skill: decidir si se activan (Inspector.3/.4 escanean Lambda; Macie busca datos personales) o se desactivan con razón. Sin cifra de costo leída: **POR VERIFICAR**.
- `enable_default_standards = false` evita CIS automático: correcto. En Terraform su valor por defecto es `true`.
- `auto_enable_controls` vale `true`: los controles nuevos se activan solos. Con Config a mano, Config.1 puede
  pasar a `FAILED` cuando un control nuevo pida un tipo de recurso que no se graba (lo advierte la página de
  Config.1). Decidirlo explícito en el código.
- Con el "nuevo Security Hub" también activo, CSPM crea un grabador de Config vinculado al servicio y Config.1
  pasa siempre. Sin él, Config se enciende a mano (S2).
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html,
  https://docs.aws.amazon.com/securityhub/latest/userguide/guardduty-controls.html y
  https://docs.aws.amazon.com/securityhub/latest/userguide/config-controls.html

### S4. EventBridge
- Cada hallazgo nuevo o actualizado sale como `Security Hub Findings - Imported`. Como Security Hub ya agrega
  GuardDuty, una sola regla sobre Security Hub puede reemplazar la de GuardDuty (filtrar por severidad y
  `Workflow.Status = NEW` para no notificar actualizaciones). Mientras Security Hub esté apagado, usar la de
  GuardDuty.
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-cwe-integration-types.html

### S5. Prueba y precio
- 30 días gratis al activarlo; durante la prueba sí se paga AWS Config. Las reglas de Config activadas solo por
  estándares de Security Hub no se cobran.
- La página de precios ya no publica precio por check ni por ingesta de hallazgos de CSPM (releída el
  2026-11-28; sigue **POR VERIFICAR** cuánto cuesta CSPM solo, sin el plan). El plan Essentials, base de todo
  Security Hub, incluye CSPM con checks e ingesta ilimitados y cobra por unidad de recurso: los ejemplos usan
  3,75 USD por unidad al mes. Pesos publicados: instancia EC2 = 1, función Lambda = 1/12, imagen de ECR = 1/18,
  usuario o rol de IAM = 1/125. Prueba de 30 días por cuenta y región, sin los complementos.
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub.html y
  https://aws.amazon.com/security-hub/pricing/

### S6. Security Hub "nuevo" o CSPM + Config a mano (pregunta)
- Opción 1: CSPM solo (`aws_securityhub_account` sin el plan). Exige Config a mano (S2): grabador, canal, rol vinculado y
  su costo por elemento. Precio de CSPM solo: **POR VERIFICAR**.
- Opción 2: activar también Security Hub (Essentials). CSPM crea el grabador vinculado
  `AWSConfigurationRecorderForSecurityHubCSPM`, Config.1 pasa siempre y no hay que mantener Config. Se paga por
  unidad de recurso. La página solo da pesos para 4 tipos y no dice si otros cuentan: medir con la calculadora
  antes de decidir.
- La elección va al registro de decisiones con su porqué, idealmente con el costo de la prueba de 30 días.
- Fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-setup-prereqs.html y
  https://aws.amazon.com/security-hub/pricing/

## Terraform (proveedor 6.x)

Verificado el 2026-11-21 en la documentación del proveedor (repo `hashicorp/terraform-provider-aws`, origen de
las páginas del registro):
- `aws_guardduty_detector`: `datasources` obsoleto ("use `aws_guardduty_detector_feature`").
  `finding_publishing_frequency` admite `FIFTEEN_MINUTES`, `ONE_HOUR`, `SIX_HOURS` (defecto).
- `aws_guardduty_detector_feature`: `detector_id`, `name`, `status` (`ENABLED`/`DISABLED`),
  `additional_configuration` y `region` opcional. Destruirlo no apaga el plan.
- `aws_cloudtrail`: `kms_key_id` es un ARN; `cloud_watch_logs_group_arn` con `:*`; `event_selector` y
  `advanced_event_selector` son excluyentes. Por defecto `is_multi_region_trail = false` y
  `enable_log_file_validation = false`: hay que declararlos. `include_global_service_events`
  y `enable_logging` valen `true`; `recursive_logging` vale `true` (2026-11-28).
- `aws_securityhub_account`: `enable_default_standards` y `auto_enable_controls` valen `true` por defecto.

Verificado el 2026-11-28 (mismo origen):
- `aws_securityhub_standards_control`: `standards_control_arn` y `control_status` (`ENABLED`/`DISABLED`)
  obligatorios; `disabled_reason` obligatorio si se desactiva (ponerlo ya fija `DISABLED`); `region` opcional. La
  página no lo marca como obsoleto.
- `aws_config_configuration_recorder`: `name`, `role_arn` (obligatorio), `recording_group`, `recording_mode`,
  `region`. Necesita `aws_config_delivery_channel` y `aws_config_configuration_recorder_status` para grabar. La
  página no habla del rol vinculado; ver S2.
- `aws_guardduty_publishing_destination`: ver G6.
