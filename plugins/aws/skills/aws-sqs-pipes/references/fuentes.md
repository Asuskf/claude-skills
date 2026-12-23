# Fuentes leídas

Todas leídas completas el 2026-11-20 (versión .md de docs.aws.amazon.com cuando existía). El 2026-11-21 se
releyeron PipeSourceDynamoDBStreamParameters, eb-pipes-event-filtering, eb-pipes-input-transformation, eb-pipes-logs,
eb-pipes-dynamodb, eb-pipes-batching-concurrency, eb-quota, quotas-messages, sqs-configure-dead-letter-queue-redrive,
sqs-key-management, sqs-available-cloudwatch-metrics, services-sqs-scaling y pipes_pipe (raw de GitHub).
El 2026-11-28 (refinamiento) se releyeron services-sqs-configure, eb-pipes-event-filtering,
eb-pipes-input-transformation, API_PipeSourceDynamoDBStreamParameters, eb-create-pattern-operators, eb-quota,
eb-pipes-dynamodb, sqs-dead-letter-queues y quotas-messages: sin cambios en los datos de la skill. Se añadieron las dos
filas del final.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes.html | Amazon EventBridge Pipes | Etapas; solo se cobra lo que pasa el filtro | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-dynamodb.html | DynamoDB stream as a source | Evento de ejemplo, sondeo, LATEST vs TRIM_HORIZON, at-least-once, stream deshabilitado | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-filtering.html | Event filtering in Pipes | Campos no filtrables (incluye eventName), reglas para DynamoDB | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-input-transformation.html | Pipes input transformation | Comillas, rutas inexistentes, variables reservadas, sin escape | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-pattern-operators.html | Comparison operators | Soporte de anything-but y variantes en Pipes; exists en hojas; clave repetida | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-error-troubleshooting.html | Pipes error handling | Errores internos vs de cliente, DLQ de streams, CMK en origen, StateReason | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-batching-concurrency.html | Pipes batching and concurrency | Lote máx. 10 a SQS, 5 min por ejecución, plantilla por registro | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-logs.html | Logging Pipes | Niveles, OFF por defecto, execution data sin redactar, 256 KB | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-permissions.html | Event source permissions | Acciones del rol para DynamoDB y sqs:SendMessage para la DLQ | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-target.html | Pipes targets | Invocación síncrona con orígenes ordenados, payload 6 MB, parámetros dinámicos | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-encryption-pipes-cmkey.html | Encrypting Pipes data with KMS | Qué cifra kms_key_identifier, contexto de cifrado, logs | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/pipes-tutorial-create-dynamodb-sqs.html | Tutorial DynamoDB → SQS con filtro | Patrón con eventName (contradice la página de filtrado) | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-quota.html | EventBridge quotas | Pipes por cuenta, ejecuciones concurrentes | 2026-11-20 |
| https://docs.aws.amazon.com/eventbridge/latest/pipes-reference/API_PipeSourceDynamoDBStreamParameters.html | PipeSourceDynamoDBStreamParameters | Rangos y valores por defecto (-1 = infinito) | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-ddb-filtering.html | Event filtering with DynamoDB | Filtros en NewImage/OldImage, AND, exists, sin numéricos | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/invocation-eventfiltering.html | Control which events Lambda sends | Sintaxis, OR entre filtros, registros descartados | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html | Using Lambda with SQS | At-least-once, idempotencia, sondeo | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html | Scaling behavior for SQS ESM | maximum_concurrency 2-1000 vs reservada | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html | Handling errors for SQS | Backoff, condiciones de éxito/fallo de batchItemFailures, métricas | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html | Standard queues | At-least-once, orden de mejor esfuerzo | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html | Visibility timeout | Por defecto 30 s, 12 h, en vuelo ~120 000 | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/best-practices-processing-messages-timely-manner.html | Processing messages in a timely manner | Latido de visibilidad | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html | Using dead-letter queues | maxReceiveCount, redrive allow policy, retención | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-dead-letter-queue-redrive.html | DLQ redrive | StartMessageMoveTask, velocidad, permisos con KMS | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/capturing-problematic-messages.html | Capturing problematic messages | DLQ y poison pill | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-best-practices.html | SQS best practices (índice) | Mapa de subpáginas | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-key-management.html | SQS key management | Permisos de productor y consumidor, reutilización de data key, costo | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-server-side-encryption.html | Encryption at rest | Alcance de SSE, DLQ y cifrado, rango de reutilización | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-available-cloudwatch-metrics.html | Available CloudWatch metrics | Métrica para DLQ, edad del mensaje más viejo | 2026-11-20 |
| https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html | Message quotas | 1 MiB, retención, visibilidad, lote 10 | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Streams.html | Change data capture for DynamoDB Streams | 24 h, orden por ítem, StreamViewType no editable | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html | Creating and configuring an SQS ESM | Visibilidad ≥ 6 × timeout, maxReceiveCount ≥ 5, reservada mínimo 5 | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/pipes_pipe | aws_pipes_pipe (leído desde github.com/hashicorp/terraform-provider-aws, website/docs/r/pipes_pipe.html.markdown) | Argumentos y defaults de dynamodb_stream_parameters, log_configuration, límites | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html | Configure Lambda function timeout | Por omisión 3 s, máx. 1 800 s; subir la visibilidad antes que el timeout | 2026-11-28 |
| https://aws.amazon.com/dynamodb/pricing/on-demand/ | DynamoDB on-demand pricing | Lecturas del stream 0,02 USD/100 000; gratis para triggers de Lambda y global tables; no menciona Pipes | 2026-11-28 |
| https://docs.aws.amazon.com/solutions/latest/constructs/aws_dynamodbstreams_pipes_stepfunctions.html | aws-dynamodbstreams-pipes-stepfunctions | La DLQ de la fuente lleva solo metadatos, no el registro | 2026-12-22 |

Nota: el registro de Terraform no devolvió contenido por WebFetch; se leyó el mismo documento en el repositorio
fuente del proveedor (raw.githubusercontent.com).
