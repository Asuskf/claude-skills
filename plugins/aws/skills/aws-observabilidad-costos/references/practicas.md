# Prácticas en detalle: observabilidad y costos

Cada práctica: regla, porqué y fuente. Resumen con palabras propias; leído el 2026-11-20, contrastado el 2026-11-21
y refinado el 2026-11-28. U-n = fila de `fuentes.md`.

## 1. Alarmas de CloudWatch

### 1.1 Tabla de alarmas recomendadas

Fuente: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Best_Practice_Recommended_Alarms_AWS_Services.html

| Servicio | Métrica (dimensión) | Estadística | Umbral | Periodo | Puntos | Operador |
|---|---|---|---|---|---|---|
| Lambda | Errors (FunctionName) | Sum | según el caso | 60 | 3/3 | > |
| Lambda | Throttles (FunctionName) | Sum | según el caso | 60 | 5/5 | >= |
| Lambda | Duration (FunctionName) | p90 | según el caso | 60 | 15/15 | > |
| Lambda | ConcurrentExecutions (FunctionName) | Maximum | según el caso | 60 | 10/10 | > |
| Lambda | ClaimedAccountConcurrency (ninguna) | Maximum | según el caso | 60 | 10/10 | > |
| HTTP API | 5xx (ApiId, Stage) | Average | 0.05 | 60 | 3/3 | > |
| HTTP API | 4xx (ApiId, Stage) | Average | 0.05 | 60 | 5/5 | > |
| HTTP API | Latency (ApiId, Stage) | p90 | 2500 ms | 60 | 5/5 | >= |
| SQS | ApproximateAgeOfOldestMessage (QueueName) | Maximum | según el caso | 60 | 15/15 | >= |
| SQS | ApproximateNumberOfMessagesVisible (QueueName) | Average | según el caso | 60 | 15/15 | >= |
| SQS | NumberOfMessagesSent (QueueName) | Sum | 0 | 60 | 15/15 | <= |
| DynamoDB | Read/WriteThrottleEvents (TableName y GSI) | Sum | según el caso | 60 | 5/5 | > |
| DynamoDB | SystemErrors (TableName) | Sum | según el caso | 60 | 15/15 | > |
| DynamoDB | UserErrors (ninguna) | Sum | 0 o tolerancia | 60 | 10/10 | > |
| RDS/Aurora | CPUUtilization (DBInstanceIdentifier) | Average | 90 | 60 | 5/5 | > |
| RDS/Aurora | DatabaseConnections | Average | según el caso | 60 | 5/5 | > |
| RDS/Aurora | FreeableMemory | Average | según el caso | 60 | 15/15 | < |
| SNS | NumberOfNotificationsFailed (TopicName) | Sum | según el caso | 60 | 5/5 | > |
| CloudFront | 5xxErrorRate (DistributionId, Region=Global) | Average | > 0 según el caso | 60 | 5/5 | > |
| CloudFront | OriginLatency | p90 | ~80 % del timeout del origen | 60 | 5/5 | > |

Notas generales:
- La métrica `5xx` de HTTP API toma 0/1 por petición: el promedio es la proporción de errores. Por eso la guía usa
  tasa con Average y no un conteo.
- La alarma de una DLQ es simple (cualquier mensaje es un fallo), pero no basta: si el consumidor deja de leer, los
  mensajes envejecen en la cola principal y no pasan a la DLQ. Alarma de antigüedad en la cola principal.
- `NumberOfMessagesSent` <= 0 no sirve si el tráfico de la cola no es continuo.
- `EBSByteBalance%` no se recomienda para Aurora PostgreSQL y `EBSIOBalance%` no para Aurora: no crearlas.
- Para Aurora Serverless v2 con pausa a 0 ACU, las métricas desaparecen cuando está pausada: usar `notBreaching`.
  Métricas propias de ACU (`ACUUtilization`, `ServerlessDatabaseCapacity`): siguen fuera de esta guía (releída el
  2026-11-28). Qué significan y cuándo valen 0: skill `aws-aurora-serverless` (practicas.md, monitoreo). Umbral:
  criterio propio, p. ej. `ACUUtilization` cerca de 100 = subir el máximo.
- GameLift, EventBridge Pipes y WAF siguen sin aparecer en esta guía (2026-11-28). Para GameLift y la Pipe, ver §1.3
  y §1.4 (métricas de la documentación de cada servicio).
- Releído el 2026-11-28 sin cambios: Lambda `Errors` (Sum, 60, 3/3, >), `Throttles` (Sum, 60, 5/5, >=), `Duration`
  (p90, 60, 15/15, >), HTTP API `5xx` (Average, 0.05, 60, 3/3) y `Latency` (p90, 2500, 60, 5/5), SQS
  `ApproximateAgeOfOldestMessage` (Maximum, 60, 15/15, >=), SNS `NumberOfNotificationsFailed` (Sum, 60, 5/5, >).

### 1.3 EventBridge Pipes

Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-monitoring.html (U25)

- La Pipe publica cada minuto `ExecutionFailed`, `ExecutionPartiallyFailed`, `ExecutionTimeout`, `TargetStageFailed`,
  `ExecutionThrottled` (dimensión `PipeName`; `ExecutionThrottled` también `AwsAccountId`) y valen 0 sin fallos.
- Las métricas se entregan "best-effort": puede faltar un punto. Por eso `treat_missing_data = "notBreaching"`.
- Espacio de nombres: `AWS/EventBridge/Pipes`. (fuente:
  https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/SupportedMetricsForResourceTagsForTelemetry.html, 2026-12-22)

Nota: una Pipe sin DLQ pierde los fallos sin aviso. Mientras no tenga DLQ, una alarma `ExecutionFailed` +
`TargetStageFailed` Sum > 0 es la única señal; cuando la tenga, sumarle una alarma igual a la de cualquier DLQ.

### 1.4 GameLift

Fuente: https://docs.aws.amazon.com/gameliftservers/latest/developerguide/monitoring-cloudwatch.html (U24)

- `PercentAvailableGameSessions`: única estadística relevante `Average`. `Minimum` no está listada.
- `PlacementsTimedOut` y `PlacementsFailed` (cola; Sum) y `ServerProcessAbnormalTerminations` (fleet; Sum) son las
  señales de "un jugador no pudo entrar" y "el servidor se cae".
- Las métricas llegan cada minuto.

Nota: una alarma con `Minimum` sobre `PercentAvailableGameSessions` usa una estadística no listada; cambiarla a
`Average` junto con el target tracking (usa la misma métrica).

### 1.5 Costo de las alarmas

Fuente: https://aws.amazon.com/cloudwatch/pricing/ (U23; cifras de los ejemplos, que dicen us-east-1)

- Alarma estándar: 0,10 USD por métrica al mes. Las 10 primeras son gratis (solo estándar y sin Metrics Insights).
- Alarma compuesta: 0,50 USD al mes.

Nota: unas 10 alarmas más cuestan ~1 USD/mes. No es razón para no crearlas.

### 1.2 Datos faltantes

Fuente: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html

- Cuatro modos: `notBreaching` (bueno), `breaching` (malo), `ignore` (mantiene el estado), `missing` (si todo el
  rango falta, pasa a INSUFFICIENT_DATA). El valor por defecto es `missing`.
- Para métricas que solo se publican con error (throttling, Errors) se recomienda `notBreaching`.
- Las alarmas sobre `AWS/DynamoDB` ignoran los datos faltantes por defecto.
- CloudWatch pide más puntos que los periodos de evaluación (el "rango de evaluación"). Solo rellena con el modo
  elegido si faltan puntos reales.
- Hay lógica anti falsa alarma: con datos intermitentes puede ir a ALARM aunque haya menos de M puntos, si el punto
  malo más antiguo es suficientemente viejo y el resto falta.
- Si la métrica deja de llegar, la alarma puede reevaluar los últimos puntos y repetir acciones. Mitigación:
  periodos cortos.

Nota: `notBreaching` es correcto para Errors, 5xx y DLQ; también para la capacidad de una fleet de GameLift (sin
fleet no hay métrica).

## 2. SNS

### 2.1 Cifrado y servicios que publican

Fuente: https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html

- Para que un servicio de AWS publique en un tema cifrado hay que usar una clave gestionada por el cliente y dar al
  principal del servicio `kms:GenerateDataKey*` y `kms:Decrypt` en la política de la clave.
- CloudWatch es `cloudwatch.amazonaws.com`; EventBridge es `events.amazonaws.com`.
- Recomiendan `aws:SourceAccount` y `aws:SourceArn` en esas sentencias. Excepción: en la política de la clave no
  se admiten (tampoco `aws:SourceOrgID`) cuando publica EventBridge; la página no habla de la política del tema.
- Quien publica (persona o rol) necesita los mismos dos permisos KMS más `sns:Publish`.
- Costo KMS por tema: R = B / D × (2 × P), con reuso de data key de hasta 5 min. Con 1 publicador en 31 días son
  17 856 llamadas. A 0,03 USD por 10 000 y con 20 000 gratis al mes (precio de KMS en `aws-iam-kms-secrets`), un tema con
  pocos publicadores queda dentro de la capa gratuita. La CMK cuesta 1 USD/mes.

Nota: la política de una clave gestionada por AWS (`alias/aws/sns`) no se puede editar, así que CloudWatch y Budgets
no pueden publicar en un tema cifrado con ella. Opciones:
- Una CMK solo de alertas (~1 USD/mes): separa quién descifra qué.
- Reutilizar la CMK de datos con sentencias de servicio: sin costo extra, pero suma `cloudwatch`, `budgets`,
  `costalerts` y `events` a la clave de los datos (ver `aws-iam-kms-secrets`).
- Tema sin cifrar: lo sugiere la página de Budgets (U8) como arreglo; si la política de seguridad pide cifrado, solo
  con decisión escrita.

### 2.2 Suscripciones de correo

Fuente: https://docs.aws.amazon.com/sns/latest/dg/sns-email-notifications.html

- El correo debe confirmarse antes de recibir mensajes. Terraform crea la suscripción en "pending confirmation".
- Las suscripciones no confirmadas se borran a las 48 h.
- Más de 10 mensajes por segundo a un correo suspende la suscripción (vuelve a pendiente 30 días y luego se borra).
- Un rebote suprime la dirección 7 días.
- El correo es para alertas internas, no se personaliza, y solo en temas estándar.
- Existe una configuración para exigir autenticación al darse de baja: útil si el correo es una lista.

Nota: después del `apply`, alguien debe confirmar cada correo. Conviene un paso de verificación que liste
suscripciones `PendingConfirmation` (`aws sns list-subscriptions-by-topic --topic-arn <arn_del_tema>`).

Datos personales: un correo de persona es dato personal. Usa una lista o alias del equipo, o pasa la lista de correos
por `TF_VAR_<variable>` en el CI de cada entorno, en vez de un `.tfvars` commiteado. El endpoint queda igual en el
estado de Terraform, que no debe commitearse. Criterio propio.

## 3. AWS Budgets

### 3.1 Funcionamiento
Fuentes: https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html ·
https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-best-practices.html

- Tipos: costo, uso, utilización y cobertura de RI y Savings Plans.
- Precio: el seguimiento y las alertas son gratis; los 2 primeros presupuestos con acciones también, cada uno más
  cuesta 0,10 USD/día; un reporte de Budgets por correo, 0,01 USD (fuente: https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/).
- Los datos se actualizan hasta tres veces al día (la página de buenas prácticas dice al menos una vez al día).
- Hay retraso entre el gasto y la alerta: se puede pasar el umbral antes de que avise.
- Cada alerta admite 10 correos y 1 tema SNS.
- ACTUAL avisa una vez por periodo; FORECASTED puede avisar varias veces si el pronóstico sube y baja.
- El pronóstico necesita unas 5 semanas de uso. En una cuenta nueva, la alerta FORECASTED no dispara al principio.
- Recomiendan presupuestos recurrentes (no de periodo fijo) para no quedarse sin alertas.
- Los tags del presupuesto sirven para control de acceso, no para asignación de costos.

### 3.2 Permiso de Budgets sobre el tema
Fuente: https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-sns-policy.html

- El tema debe estar en la misma cuenta.
- Política del tema: `Allow` a `budgets.amazonaws.com`, acción `SNS:Publish`, con `aws:SourceAccount` = cuenta y
  `aws:SourceArn` like `arn:aws:budgets::<cuenta>:*`.
- Error "Invalid SNS topic": falta esa política. Error "The SNS topic is encrypted": falta permiso en la clave.
- Para tema cifrado: crear una CMK y darle permiso a Budgets. La sentencia exacta sigue sin mostrarse: la página
  dice "agrega el siguiente texto" sin texto debajo (releída en `.html` y `.md` el 2026-11-28). **POR VERIFICAR**;
  por analogía con 2.1 sería `kms:GenerateDataKey*` y `kms:Decrypt` para `budgets.amazonaws.com`. Probarlo en una cuenta de pruebas con
  un presupuesto de 1 USD antes de darlo por resuelto.

Nota: la política del tema cubre a la vez todos los presupuestos de la cuenta (general y por grupo): todos publican
como `budgets.amazonaws.com`.

### 3.3 Budget actions
Fuente: https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html

- Acciones: aplicar política IAM, aplicar SCP, o actuar sobre instancias EC2 o RDS concretas.
- Se ejecutan automáticamente o tras aprobación manual. Requieren un rol que Budgets pueda asumir.
- Varias acciones pueden colgar del mismo umbral.
- Desde buenas prácticas: detener instancias de un Auto Scaling group no sirve sin quitar también permisos.

Nota: para una fleet de GameLift no hay acción directa (no es EC2 propio). Una política IAM de denegación sobre el
rol que crea sesiones, o sobre `bedrock:InvokeModel*` en el rol que más gasta, aplicada por una Budget action en
aprobación manual, puede frenar el gasto. Criterio propio; probar en una cuenta de pruebas.

## 4. Cost Anomaly Detection
Fuentes: https://docs.aws.amazon.com/cost-management/latest/userguide/getting-started-ad.html ·
https://docs.aws.amazon.com/cost-management/latest/userguide/ad-SNS.html

- Hace falta al menos un monitor y una suscripción de alertas.
- Monitor gestionado por AWS de servicios: cubre todos los servicios y se adapta solo. Disponible en cuentas
  miembro. Los de cuenta vinculada, tag y categoría solo en la cuenta de administración.
- Frecuencias: alertas individuales (exigen SNS), resumen diario o semanal (correo).
- Umbrales absolutos o en porcentaje, combinables con AND/OR.
- Las alertas pueden empezar a llegar dentro de 24 h.
- Monitor del cliente: hasta 10 valores. Monitor gestionado: hasta 5 000 valores.
- El tema necesita `SNS:Publish` para `costalerts.amazonaws.com` (opcionalmente con `aws:SourceAccount`). Si está
  cifrado, la CMK debe dar `kms:GenerateDataKey*` y `kms:Decrypt` a ese principal.
- Precio (resuelto 2026-11-28): sin cargo adicional. El anuncio de 2025-11 lo dice "at no additional charge" (U27).
  La página del producto y la FAQ no publican tarifa (U22, U26). SNS se paga aparte.
- FAQ (U26): una cuenta tiene 1 monitor de servicios y hasta 500 propios. CAD corre ~3 veces al día; con la latencia
  de Cost Explorer, una anomalía tarda hasta 24 h. Un monitor nuevo necesita 24 h y al menos 10 días de historia.
- Cuenta miembro: solo el monitor de servicios gestionado por AWS. La de administración suma un monitor gestionado
  por cuenta vinculada, etiqueta o Cost Category (U26).
- Desde 2023-03, los nuevos usuarios de Cost Explorer en cuentas independientes o de administración reciben un monitor
  de servicios con resumen diario al correo raíz (> 100 USD y > 40 % sobre lo esperado). En cuentas miembro no se
  crea (U31).

Nota: en Terraform, `aws_ce_anomaly_monitor` (`monitor_type = "DIMENSIONAL"`, `monitor_dimension = "SERVICE"`) y
`aws_ce_anomaly_subscription` (`frequency = "IMMEDIATE"` exige SNS; `DAILY` admite correo), con
`threshold_expression` (fuente: registry del proveedor, U32). En una cuenta miembro es el único tipo de monitor posible.

## 5. Tags de asignación de costos
Fuente: https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-alloc-tags.html

- Hay tags generados por AWS y tags definidos por el usuario; ambos se activan por separado en Billing.
- Una etiqueta tarda hasta 24 h en aparecer para activarse, y luego hasta 24 h más en activarse (U29).
- Solo la cuenta de administración (o una cuenta independiente) gestiona los tags de costo.
- No guardar datos sensibles en tags.

Cost Categories (U28, https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/manage-cost-categories.html):
- "Only the management account in AWS Organizations or individual accounts" las crean.
- Un cambio aplica desde el inicio del mes en curso y tarda hasta 24 h en procesarse.
- Sirven como dimensión en Cost Explorer, Budgets, CUR y Cost Anomaly Detection.

Nota: `aws_ce_cost_allocation_tag` (`tag_key`, `status`; U20) activa una etiqueta. Con una cuenta por entorno, las
cuentas de entorno son miembro: la activación de etiquetas y las Cost Categories van en la configuración de la cuenta
de administración; los presupuestos que filtran por la etiqueta sí pueden quedarse en cada cuenta. Un presupuesto con
`cost_filter` `TagKeyValue` = `user:<Etiqueta>$<valor>` no tiene datos hasta activar la etiqueta, y su FORECASTED no
avisa las primeras ~5 semanas (U7): sumarle ACTUAL.

## 6. CloudWatch Logs
Fuente: https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html

- Por defecto los logs no expiran.
- Al vencer la retención, el borrado tarda hasta 72 h, pero ya no cuenta para el costo de archivo.
- Políticas de retención de cuenta: hasta 20 por región, mínimo 30 días, valores fijos (30, 60, 90...), modo
  `RETROACTIVE` o `NEW_ONLY`, efecto a las 24 h. Reemplazan la retención del log group aunque sea más larga.
- Un log group no se renombra. Máximo 50 tags por log group.
- Hay protección contra borrado de log groups (página aparte, no leída).

Nota: una política de cuenta reemplaza la retención del log group: con 30 días (el mínimo), un log group de 7 días
pasaría a 30 y subiría el costo. Si se usa, acotarla por prefijo y probar antes con `--dry-run`.

## 7. AWS Backup

### 7.1 Vault Lock
Fuente: https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html

- Sin costo extra; el almacenamiento sí se cobra y no se puede borrar antes de tiempo.
- Governance: se quita con permisos IAM. Compliance: inmutable tras el periodo de gracia (`ChangeableForDays`, 3 a
  36 500 días).
- `MinRetentionDays` y `MaxRetentionDays` hacen fallar los jobs fuera de rango; no afectan puntos ya guardados.
- Nunca puntos con retención "Always" en un vault en compliance.
- Al cerrar la cuenta, AWS borra el vault tras 90 días aunque esté bloqueado.

Terraform: `aws_backup_vault_lock_configuration` (`backup_vault_name`, `min_retention_days`, `max_retention_days`);
sin `changeable_for_days` queda en governance (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/backup_vault_lock_configuration).

### 7.2 Copia entre regiones
Fuente: https://docs.aws.amazon.com/aws-backup/latest/devguide/cross-region-backup.html

- La primera copia es completa; luego incremental si el servicio lo permite.
- La copia se re-cifra con la clave del vault destino.
- No hay copia entre regiones desde cold storage.
- RDS: no copia el option group personalizado; hay que crearlo en destino.

### 7.3 Cifrado
Fuente: https://docs.aws.amazon.com/aws-backup/latest/devguide/encryption.html

- DynamoDB con funciones avanzadas: cifrado con la clave del vault. Sin ellas: con la clave de la tabla.
- Aurora y RDS: el snapshot conserva la clave del clúster.
- La política de la CMK debe permitir `kms:CreateGrant`, `kms:GenerateDataKey` y `kms:Decrypt` al rol de Backup.
- Copia entre cuentas: el vault destino necesita CMK; `aws/backup` falla.

Nota: si vault y datos usan la misma CMK y esa clave se borra, se pierden datos y respaldos. Para copias fuera de la
región hace falta una clave en la región destino (salvo CMK multi-región).

### 7.4 DynamoDB avanzado
Fuente: https://docs.aws.amazon.com/aws-backup/latest/devguide/advanced-ddb-backup.html

- Activado por defecto para clientes que crearon su primer vault después de noviembre de 2021; un plan también hace
  el opt-in automático.
- Da backups incrementales, cold storage, tags de costo, copia entre regiones y cuentas.
- El cargo aparece como "Backup" en la factura.
- PITR nativo de DynamoDB y Backup se cobran ambos: es protección complementaria. Si basta el snapshot, se puede
  quitar PITR.
- Los roles propios necesitan `AWSBackupServiceRolePolicyForBackup` y `...ForRestores`.

### 7.5 Asignación de recursos
Fuente: https://docs.aws.amazon.com/aws-backup/latest/devguide/assigning-resources.html

- Primero opt-in del servicio en la región; luego la selección del plan.
- Si solo se asigna por tag, el opt-in sigue mandando.
- Límites por selección: 500 ARN sin comodín, 30 con comodín, 30 condiciones, 30 tags.

Nota: comprobar con `describe-region-settings` que los servicios están en opt-in, o gestionarlo con
`aws_backup_region_settings`.

### 7.6 Backup continuo (PITR)
Fuente: https://docs.aws.amazon.com/aws-backup/latest/devguide/point-in-time-recovery.html

- Máximo 35 días; snapshots hasta 100 años. Recomiendan combinar ambos.
- Un recurso solo tiene un backup continuo.
- En Aurora, AWS Backup llama a `ModifyDBCluster` y puede cambiar la ventana de backup; también puede aplicar cambios
  pendientes de mantenimiento.
- Aurora continuo funciona con Vault Lock; no con vaults air-gapped.
- RDS/Aurora hacen un snapshot por día aunque el plan pida otra frecuencia.

Releída el 2026-11-28 (U18), lo nuevo para RDS/Aurora:
- Backup toma la ventana de backup automático. No se configura mientras Backup gestione el continuo.
- Los ajustes del continuo ya no se cambian desde RDS: solo desde Backup.
- El continuo de RDS no se copia (no copia los logs de transacciones). Backup copia un snapshot con la frecuencia del
  plan.
- Un job de snapshot que choque con la ventana de mantenimiento falla. Programar el plan fuera de ella
  (`aws-aurora-serverless`, practicas §6.2 y §10).
- Para devolver el control a RDS: borrar los planes con continuo y el punto de recuperación, o
  `DisassociateRecoveryPoint`.

Nota: si la base ya tiene PITR nativo y un snapshot diario en el vault, el continuo de Backup daría PITR hasta
35 días con Vault Lock, pero cambia la retención con `ModifyDBCluster` (Terraform vería drift en
`backup_retention_period`: criterio propio, **POR VERIFICAR**; la salida sería `ignore_changes`), puede aplicar en el
acto cambios pendientes de mantenimiento y no aporta copia a otra región (eso lo da `copy_action` del snapshot).

## 8. Costos de observabilidad y respaldo

Fuentes: U19, U23, U30

- Backup de DynamoDB en us-east-1 (Price List `AWSBackup`, publicada 2026-11-25, U30): caliente 0,10 USD/GB-mes, frío
  0,03 USD/GB-mes (solo con funciones avanzadas), restaurar 0,15 USD/GB (desde frío 0,20), copia a us-east-2 o
  us-west-2 0,04 USD/GB. Con tablas de pocos GB, unos centavos al mes.
- Una tabla con PITR nativo y además Backup diario se paga dos veces (ver `aws-dynamodb`).
- Snapshots de Aurora en un vault normal: la Price List de Backup solo trae Aurora en vault air-gapped (0,0242
  USD/GB-mes). Tarifa del vault normal: **POR VERIFICAR** (puede facturarse como almacenamiento de backup de Aurora).
- Alarmas: §1.5. Budgets: gratis salvo acciones y reportes (§3.1, U19). Cost Anomaly Detection: §4.
