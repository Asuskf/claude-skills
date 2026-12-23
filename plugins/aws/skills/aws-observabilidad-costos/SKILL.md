---
name: aws-observabilidad-costos
description: Especialista en observabilidad y control de costos en AWS. Úsala al agregar o revisar alarmas de CloudWatch (Lambda, API, SQS, Pipe, DynamoDB, Aurora, GameLift), el tema SNS de alertas, su cifrado KMS y sus correos, la retención de logs, AWS Budgets (general y por grupo), la facturación por producto (etiqueta de costo, Cost Category, split charge), Cost Anomaly Detection o el plan de AWS Backup (vault, Vault Lock, copia entre regiones, DynamoDB y Aurora). Frases que la disparan "agrega una alarma", "no me llegan las alertas", "la alarma no avisa", "treat_missing_data", "alias/aws/sns", "el presupuesto no notifica", "cuánto cuesta esto", "presupuesto por grupo", "activar la etiqueta de costo", "Cost Category en una cuenta miembro", "anomalías de costo", "retención de logs", "respaldo diario", "vault lock", "Backup continuo de Aurora", "copia de backups a otra región", "revisa el módulo de observabilidad".
---

# AWS observabilidad y costos

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-observabilidad-costos.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Índice: lo esencial está aquí; el detalle y el porqué de cada práctica, en `references/practicas.md` (§ indicado en cada
bloque). Fuentes con fecha: `references/fuentes.md` (U-n). Leído el 2026-11-20, contrastado el 2026-11-21 y refinado
el 2026-11-28.

Skills vecinas (enlaza, no copies): métricas propias de cada servicio en `aws-lambda`, `aws-sqs-pipes`,
`aws-dynamodb`, `aws-aurora-serverless`, `aws-gamelift-servers` y `aws-api-gateway-http`; políticas de clave KMS en
`aws-iam-kms-secrets`; hallazgos de GuardDuty hacia SNS en `aws-deteccion`. Si el proyecto tiene su propia tabla de
precios o de costo por unidad de negocio, enlázala en vez de copiar cifras.

## Patrón recomendado

- Un tema SNS de alertas por cuenta, cifrado con una **CMK** que autorice a cada servicio que publica, con su política
  de tema para Budgets (§2.1, §3.2); correos a una lista del equipo, no personales (§2.2).
- Alarmas de la tabla de AWS (§1.1) para cada Lambda, API, cola, Pipe, tabla y base, con `treat_missing_data`
  explícito (§1.2).
- Respaldo por etiqueta (`Backup = "true"`): cada módulo decide qué se respalda (§7.5).
- Facturación por producto: una etiqueta de componente aplicada con `default_tags` del proveedor, activada como
  etiqueta de costo, una Cost Category que reparte lo compartido y un presupuesto por grupo (§3, §5).
- Cada módulo que crea log groups fija `retention_in_days` (§6).

## Buenas prácticas

Alarmas (§1)
- Parte de la tabla de alarmas recomendadas de AWS: Lambda `Errors` 60 s y 3 de 3, `Throttles` 5 de 5, `Duration`
  p90 15 de 15. Evita alertar por un pico aislado (fuente: U1).
- En HTTP API alerta sobre la tasa: `5xx` Average > 0.05, 60 s, 3 de 3; `Latency` p90 >= 2500 ms, 5 de 5. Un conteo
  fijo no escala con el tráfico (fuente: U1).
- En la cola principal alerta por `ApproximateAgeOfOldestMessage` (Maximum, 15 de 15). Detecta un consumidor parado
  antes de que algo llegue a la DLQ (fuente: U1).
- En DynamoDB, `ReadThrottleEvents`/`WriteThrottleEvents` (Sum, 5 de 5) y `SystemErrors` (fuente: U1).
- En una Pipe, `ExecutionFailed` y `TargetStageFailed` (dimensión `PipeName`). Sin DLQ en la Pipe, un fallo se pierde
  sin aviso (fuente: U25; §1.3).
- En GameLift, `PercentAvailableGameSessions` solo admite `Average` (fuente: U24; §1.4).
- En el tema, `NumberOfNotificationsFailed` (Sum, 5 de 5): avisa si las alertas no salen (fuente: U1).
- `treat_missing_data = "notBreaching"` en métricas que solo existen con error. El defecto es `missing`; las de
  `AWS/DynamoDB` ignoran datos faltantes (fuente: U2; §1.2).
- Cada alarma estándar cuesta 0,10 USD/mes; las 10 primeras son gratis (fuente: U23). Diez alarmas más ≈ 1 USD/mes.

SNS (§2)
- Si el tema está cifrado, usa una **CMK** que dé `kms:GenerateDataKey*` y `kms:Decrypt` a
  `cloudwatch.amazonaws.com`. Con `alias/aws/sns` las alarmas no pueden publicar (fuente: U4).
- En esas sentencias, `aws:SourceAccount` y `aws:SourceArn` (evitan el confused deputy). La política de la
  **clave** no las admite si quien publica es EventBridge (fuente: U4).
- La suscripción de correo no recibe nada hasta confirmarse; las pendientes se borran a las 48 h (fuente: U5).
- Exige autenticación para darse de baja si el correo es una lista (fuente: U5).
- La lista de correos de alerta debe ser del equipo, no correos personales en un `.tfvars` commiteado: un correo de
  persona es dato personal (§2.2).

Presupuestos y costos (§3-§5)
- Budgets necesita una política del tema con `SNS:Publish` para `budgets.amazonaws.com`, `aws:SourceAccount` y
  `aws:SourceArn = arn:aws:budgets::<cuenta>:*` (fuente: U8).
- Con tema cifrado, Budgets necesita además permiso en la CMK (fuente: U8).
- ACTUAL avisa una vez por periodo; FORECASTED necesita unas 5 semanas de datos. Pon también ACTUAL al 100 %
  (fuente: U7). Vale también para los presupuestos por grupo.
- Budgets avisa con retraso: no frena el gasto. Para frenar, una Budget action con aprobación manual (fuente: U6, U9).
- Cost Anomaly Detection: no tiene cargo adicional y una cuenta miembro solo puede crear el monitor de servicios
  gestionado por AWS. Las alertas inmediatas exigen SNS con permiso a `costalerts.amazonaws.com` (fuente: U10, U11,
  U26, U27; §4).
- Cost Category y activación de etiquetas: solo la cuenta de administración o una cuenta independiente (fuente: U12,
  U28; §5).
- La etiqueta tarda hasta 24 h en aparecer y otras 24 h en activarse. Por eso su activación va en un segundo apply
  (fuente: U29).

Logs (§6)
- Fija `retention_in_days` en todo log group: por defecto no expira (fuente: U3).
- Una política de retención de cuenta reemplaza a la del log group, aunque sea más larga (fuente: U3).

Backup (§7)
- Vault Lock primero en modo **governance**. Compliance es irreversible tras la gracia (mínimo 3 días) (fuente: U13).
- Con vault lock, nunca puntos con retención "Always" (fuente: U13).
- Para continuidad, `copy_action` a un vault de otra región con su propia clave (fuente: U14).
- Los snapshots de Aurora conservan la clave del clúster, no la del vault (fuente: U16).
- DynamoDB con funciones avanzadas usa la clave del vault. PITR nativo y Backup se cobran aparte (fuente: U15).
- La selección por tag sigue sujeta al opt-in de servicios de la región (fuente: U17).
- Backup continuo de Aurora: Backup toma el control de la retención y de la ventana. Decidir antes de activarlo
  (§7.6) (fuente: U18).

## Cuotas, límites y costos

| Dato | Valor | Fuente |
|---|---|---|
| Destinos por alerta de Budgets y de anomalías | 10 correos y 1 tema SNS | U7, U26 |
| Refresco de Budgets | hasta 3 veces al día (best practices: al menos 1) | U6, U7 |
| Historia para pronóstico | unas 5 semanas | U7 |
| Precio de Budgets | gratis; 2 presupuestos con acciones gratis, luego 0,10 USD/día cada uno | U19 |
| Alarma estándar de CloudWatch | 0,10 USD/mes por métrica; 10 gratis | U23 |
| Correo SNS | > 10 mensajes/s suspende la suscripción; rebote = 7 días suprimido | U5 |
| Reuso de data key en SNS | hasta 5 min; llamadas KMS = B/D·2·P por tema | U4 |
| Borrado tras retención de logs | hasta 72 h | U3 |
| Políticas de retención de cuenta | 20 por región, mínimo 30 días | U3 |
| Cost Anomaly Detection | sin cargo adicional; 1 monitor de servicios + 500 propios; ~3 corridas al día, hasta 24 h de retraso; monitor nuevo: 10 días de historia | U26, U27 |
| Cost Category | aplica desde el inicio del mes; hasta 24 h en procesar | U28 |
| Vault Lock | sin costo extra; gracia 3 a 36 500 días | U13 |
| PITR de Backup | máx. 35 días; un continuo por recurso | U18 |
| Selección de Backup | 500 ARN, 30 con comodín, 30 condiciones, 30 tags | U17 |
| Backup de DynamoDB (us-east-1) | caliente 0,10 USD/GB-mes; frío 0,03; restaurar 0,15 USD/GB; copia a us-east-2/us-west-2 0,04 USD/GB | U30 |
| Snapshots de Aurora en el vault | **POR VERIFICAR** (la Price List de Backup solo trae Aurora en vault air-gapped) | U30 |
| KMS | ver `aws-iam-kms-secrets` | — |

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| Cifrar el tema con `alias/aws/sns` y creer que alarmas y Budgets entregan | CMK con sentencias para cada servicio que publica (§2.1) |
| Dejar la lista de correos de alerta vacía o sin confirmar | Lista del equipo por entorno y revisar `PendingConfirmation` tras el apply |
| Umbral en conteo absoluto en la API | Tasa con `Average` (§1.1) |
| Solo alarma en la DLQ | Sumar `ApproximateAgeOfOldestMessage` en la cola y fallos de la Pipe |
| Vault Lock en compliance en un entorno de prueba | Governance sin `changeable_for_days` |
| Creer que el presupuesto corta el gasto | Budget action con aprobación manual, o una alarma propia |
| Confiar en `default_tags` sin activarlos en Billing | Activar la etiqueta de costo en un segundo apply, en la cuenta que paga |
| Crear la Cost Category en una cuenta miembro | Crearla en la cuenta de administración (§5) |
| Solo FORECASTED en un presupuesto nuevo | Sumar ACTUAL: el pronóstico tarda ~5 semanas |

## Checklist de revisión

- [ ] `kms_master_key_id` del tema es una CMK cuya política nombra `cloudwatch.amazonaws.com`, `budgets.amazonaws.com`
      (y `costalerts`/`events` si se usan), con `aws:SourceAccount`, salvo la sentencia de `events.amazonaws.com`,
      que no la admite.
- [ ] Existe `aws_sns_topic_policy` con `SNS:Publish` para `budgets.amazonaws.com` (y `costalerts.amazonaws.com`).
- [ ] En entornos reales, la lista de correos no está vacía y `aws sns list-subscriptions-by-topic` no muestra `PendingConfirmation`.
- [ ] Toda alarma nueva tiene `treat_missing_data` explícito y periodo/puntos de la tabla de §1.1.
- [ ] Toda Lambda (incluidos los autorizadores) tiene su alarma de errores.
- [ ] Cada `aws_budgets_budget` tiene una `notification` ACTUAL además de FORECASTED.
- [ ] Todo `aws_cloudwatch_log_group` nuevo tiene `retention_in_days`.
- [ ] Recurso nuevo con datos lleva la etiqueta de respaldo (y la de componente).
- [ ] Vault lock, si existe, sin `changeable_for_days`, salvo decisión escrita.
- [ ] En una cuenta miembro, sin Cost Category ni activación de etiquetas.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
