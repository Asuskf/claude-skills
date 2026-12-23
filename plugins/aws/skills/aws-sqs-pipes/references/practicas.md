# Prácticas detalladas: SQS + EventBridge Pipes

Cada práctica: regla, porqué y fuente. Leídas el 2026-11-20; releídas el 2026-11-28.

## A. Filtro de la pipe sobre DynamoDB JSON

### A1. Filtrar dentro de `dynamodb`, con el descriptor de tipo
- Regla: los patrones sobre el stream van bajo `dynamodb` → `Keys` / `NewImage` / `OldImage` → atributo → tipo
  (`S`, `N`, `BOOL`...) → lista de valores.
- Porqué: el registro llega en DynamoDB JSON. El ESM de Lambda solo admite filtrar en la clave `dynamodb`; Pipes
  filtra igual que el ESM, con la diferencia del campo `eventSourceKey`.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/with-ddb-filtering.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-filtering.html

### A2. `eventName` no es fiable en un filtro de Pipes
- Regla: no depender de `eventName` (ni de `eventSource`, `eventID`, `awsRegion`...). Expresar el tipo de cambio con
  las imágenes.
- Porqué: la página de filtrado de Pipes lista `eventName` entre los campos que "can't be used in event patterns"
  (junto a `eventSource`, `eventID`, `awsRegion`, `eventSourceKey`...): son campos que añade el sondeo, no la API de
  origen. El tutorial oficial DynamoDB → SQS sí filtra por `eventName`. Contradicción vigente el 2026-11-28.
- Nota: si el filtro exige `NewImage` y `OldImage`, solo puede ocurrir en MODIFY (INSERT no trae OldImage; REMOVE
  no trae NewImage): quitar `eventName = ["MODIFY"]` no cambia el resultado y quita el riesgo de que la pipe rechace
  o ignore el patrón.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-filtering.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/pipes-tutorial-create-dynamodb-sqs.html

### A3. `anything-but` admitido solo en su forma simple
- Regla: en Pipes vale `[{"anything-but": "x"}]` y `[{"anything-but": ["x","y"]}]`. No valen las variantes con
  `prefix`, `suffix`, `wildcard` ni `equals-ignore-case` (columna "Pipe support: No").
- Porqué: la tabla de operadores separa soporte de event bus y de pipe.
- Matiz: si `OldImage` no tiene `estado`, el comportamiento de anything-but con campo ausente no está explícito en
  la página de operadores (releída el 2026-11-28: sigue **POR VERIFICAR**). Lo seguro es que el atributo siempre
  exista desde que se crea el ítem.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html

### A4. Otras reglas de patrones
- `exists` solo funciona en hojas: usar `NewImage.estado.S`, no `NewImage.estado`.
- DynamoDB no admite comparaciones numéricas en filtros (los números llegan como string).
- Si una clave se repite en el patrón, solo cuenta la última aparición.
- Los filtros se combinan con OR; dentro de un patrón, AND. Terraform admite hasta 5 patrones.
- Solo se cobra lo que pasa el filtro; lo filtrado avanza el iterador y no se borra a mano.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/with-ddb-filtering.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/invocation-eventfiltering.html ·
  https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/pipes_pipe

## B. Input template

### B1. Comillas en variables string
- Regla: no poner comillas a variables que son objetos o arrays. Para strings, la doc dice tres cosas: una nota pide
  poner comillas a variables de ruta JSON; una viñeta dice "For Strings, quotes are required"; otra, que no son
  necesarias porque Pipes las añade, aunque se permiten (releída el 2026-11-28).
- Nota: una plantilla sin comillas en strings es válida según la viñeta más detallada. Validar en una cuenta real
  leyendo el cuerpo de un mensaje de la cola; un emulador sin Pipes no lo prueba.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-input-transformation.html

### B2. Rutas inexistentes y escapes
- Una ruta que no existe se sustituye por `""` y la clave se mantiene. Pipes no valida las rutas al crear la pipe.
- Pipes no escapa los valores extraídos.
- La plantilla se aplica a cada registro, no al lote.
- Variables reservadas útiles: `<aws.pipes.event.ingestion-time>`, `<aws.pipes.pipe-arn>`.
- Nota: si un campo de la plantilla falta, llega `""`; el consumidor final debe validarlo.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-input-transformation.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-batching-concurrency.html

## C. Origen DynamoDB de la pipe

### C1. Retry policy finita y DLQ
- Regla: fijar `maximum_retry_attempts`, `maximum_record_age_in_seconds` menor que la retención del stream (24 h) y
  `dead_letter_config` (SQS estándar o SNS; FIFO no). El rol necesita `sqs:SendMessage` sobre la DLQ.
- **Ojo:** el mensaje de esta DLQ trae metadatos (shard, ARN del stream), no el registro: no sirve hacer redrive a la
  cola. Hay que leer el registro del stream antes de 24 h o reconstruirlo desde la tabla. Usa una DLQ distinta de la de
  la cola, con alarma propia. (fuente, un patrón de AWS Solutions; la guía de Pipes no detalla el mensaje:
  https://docs.aws.amazon.com/solutions/latest/constructs/aws_dynamodbstreams_pipes_stepfunctions.html, 2026-12-22)
- Porqué: por defecto ambos valen -1 (infinito). Rangos: reintentos -1 a 10 000; edad -1 a 604 800 s. Los errores
  del cliente (permisos, recurso ausente) se reintentan hasta caducar en el origen. La página del origen DynamoDB lo
  recomienda: entrega a SQS al menos una vez y sugiere una edad máxima menor que la retención del stream. Ante 4xx casi continuos la pipe puede deshabilitarse sola (`StateReason`). Un registro
  más viejo que la edad máxima va directo a la DLQ sin intentarse.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/pipes-reference/API_PipeSourceDynamoDBStreamParameters.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-error-troubleshooting.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-permissions.html

### C2. Posición de inicio
- Regla: `TRIM_HORIZON` si no se puede perder ningún evento.
- Porqué: crear o actualizar la configuración de sondeo tarda minutos (consistencia eventual); con `LATEST` se
  pierden los eventos de ese hueco.
- Contrapartida: al crear, `TRIM_HORIZON` reprocesa hasta 24 h de registros; solo pasan los
  de ese periodo que cumplan el filtro. Requiere consumidor idempotente.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-dynamodb.html

### C3. Lotes, paralelismo y orden
- Sondeo 4 veces por segundo por shard. Ventana de lote hasta 300 s; lote máximo 6 MB.
- Con destino SQS el lote máximo es 10. `ParallelizationFactor` 1 a 10 (por defecto 1); el orden se mantiene por
  clave.
- Ejecución de pipe: máximo 5 minutos.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-dynamodb.html ·
  https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-batching-concurrency.html

### C4. El stream no se apaga
- Deshabilitar el stream deja la pipe inservible: al reactivarlo cambia el ARN y la pipe no admite cambiar el origen.
- Nota: cualquier cambio en `stream_enabled` o `stream_view_type` de la tabla obliga a recrear la pipe.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-dynamodb.html ·
  https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Streams.html

### C5. CMK en el origen
- Si el stream está cifrado con CMK, el rol de la pipe necesita `kms:Decrypt` y la política de la clave debe
  permitirlo (con la política por defecto, la cuenta delega en IAM y basta el permiso del rol).
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-error-troubleshooting.html

### C6. Logs de la pipe
- Niveles OFF (por defecto), ERROR, INFO, TRACE. Destinos: CloudWatch Logs, Firehose, S3. Registro hasta 256 KB.
- `include_execution_data` añade payload, request y response sin redactar: no activarlo con datos personales.
- Terraform: `log_configuration { level = "ERROR" cloudwatch_logs_log_destination { log_group_arn = ... } }` con un
  log group con retención.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-logs.html

### C7. Cifrado de la definición de la pipe
- Con `kms_key_identifier`, la CMK cifra patrones y plantillas en reposo; los eventos nunca se guardan. Sin él, clave
  propiedad de AWS. Opcional si el patrón no lleva datos sensibles.
- Fuente: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-encryption-pipes-cmkey.html

## D. Cola SQS y DLQ

### D1. Estándar es lo correcto, con idempotencia
- Estándar: al menos una vez, orden de mejor esfuerzo. La pipe también entrega al menos una vez.
- Nota: FIFO no aporta si cada mensaje es independiente. El consumidor debe tolerar duplicados: escrituras por
  clave y sobrescribir un archivo son idempotentes; un POST a otro servicio puede no serlo.
- Fuente: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html

### D2. Visibilidad
- Por defecto 30 s, máximo 12 h desde el `ReceiveMessage`. Ajustarla al tiempo real; si varía, latido de 2 min cada
  minuto con `ChangeMessageVisibility`.
- Con Lambda: visibilidad al menos 6 veces el timeout de la función, más `MaximumBatchingWindowInSeconds` si se usa.
  Lambda rechaza crear el mapping si el timeout supera la visibilidad, pero no lo comprueba al subir el timeout después.
- Subir la visibilidad **antes** que el timeout: si el timeout supera la visibilidad, el mensaje vuelve a ser visible
  mientras la función lo procesa y se procesa dos veces. Timeout de Lambda: máximo 1 800 s.
- Nota (cálculo propio con la regla de 6×): si el consumidor espera de forma síncrona un trabajo largo (p. ej. hasta
  15 min), timeout 900 s ⇒ visibilidad ≥ 5 400 s; con `maxReceiveCount = 5`, un mensaje que siempre falla tarda
  ~5 × 90 min = 7,5 h en llegar a la DLQ (la retención por defecto de 4 días lo cubre). Si lo lanza de forma
  asíncrona, timeout corto y visibilidad de 360-900 s, y los fallos los registra el servicio invocado. Cambiar
  visibilidad, timeout y `maxReceiveCount` en el mismo commit.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html ·
  https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html ·
  https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/best-practices-processing-messages-timely-manner.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html

### D3. DLQ y redrive
- `maxReceiveCount` alto como para absorber fallos puntuales; con Lambda de consumidor, al menos 5. Con más de 3,
  SQS manda al final de la cola los mensajes recibidos 3 o más veces, y `ApproximateAgeOfOldestMessage` deja de
  contarlos. Al cambiarlo, actualizar el texto de la alarma de la DLQ si nombra el número.
- DLQ en la misma cuenta y región, mismo tipo. Retención mayor que la de origen (estándar: cuenta desde el envío
  original).
- `redrive_allow_policy` con `byQueue` (hasta 10 colas) o `denyAll`; por defecto permite todas.
- Redrive con `StartMessageMoveTask`: hasta 500 msg/s, 36 h por tarea, 100 tareas activas por cuenta; los mensajes
  reciben nuevo id y la retención se reinicia; no se filtran ni editan.
- Fuente: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html ·
  https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-dead-letter-queue-redrive.html ·
  https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/capturing-problematic-messages.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html

### D4. Cifrado con productores
- SSE cifra el cuerpo, no los metadatos ni atributos. Mover a una DLQ no cambia el cifrado del mensaje.
- Con SSE-KMS: productor (pipe) `kms:GenerateDataKey` + `kms:Decrypt`; consumidor (Lambda) `kms:Decrypt`; quien haga
  redrive, ambos. La clave `aws/sqs` no admite editar su política. Reutilización de data key 60 s a 24 h (300 s por
  defecto); más largo = menos llamadas a KMS.
- Al cambiar de CMK, conservar la vieja hasta vaciar los mensajes cifrados con ella.
- Fuente: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-key-management.html ·
  https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-server-side-encryption.html

### D5. Métricas
- DLQ: `ApproximateNumberOfMessagesVisible` (lo que entra por redrive no suma en `NumberOfMessagesSent`).
- Cola: `ApproximateAgeOfOldestMessage` para atascos; excluye los poison pill que se reciben y no se borran.
- `ApproximateNumberOfMessagesNotVisible` puede dar un falso no-cero momentáneo: evaluar varios puntos.
- Partial batch: si `NumberOfMessagesDeleted` cae a 0 la respuesta de fallos está mal.
- Fuente: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-available-cloudwatch-metrics.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html

## E. Consumidor Lambda

### E1. Respuesta de fallos parciales
- Con `ReportBatchItemFailures`, devolver `batchItemFailures` con `itemIdentifier = messageId`. Lista vacía o nula =
  éxito; id vacío, nulo o inexistente = fallo de todo el lote. Si la función lanza excepción, falla todo el lote.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html

### E2. Concurrencia
- `maximum_concurrency` (2 a 1000) limita las invocaciones por mapping; no debe superar la reservada. Si la reservada
  es menor, Lambda estrangula. Ante estrangulamiento Lambda reduce concurrencia y reintenta.
- Nota: `scaling_config { maximum_concurrency = ... }` en el mapping y reservada ≥ ese valor (ver `aws-lambda`).
  Importa por su efecto en la DLQ: el estrangulamiento consume recepciones.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html
