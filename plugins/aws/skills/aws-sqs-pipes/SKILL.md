---
name: aws-sqs-pipes
description: Especialista en la cadena stream de DynamoDB → EventBridge Pipe con filtro → SQS + DLQ → Lambda consumidora. Úsala al revisar, cambiar o depurar aws_sqs_queue, aws_pipes_pipe, el rol de la pipe, la redrive policy, el event source mapping, el handler consumidor o la alarma de la DLQ. Se dispara con frases como "la pipe no entrega", "no llega el mensaje a SQS", "filtro anything-but", "eventName en el filtro", "input_template de la pipe", "un campo llega vacío", "mensajes en la DLQ", "llegó a la DLQ sin error", "redrive de la DLQ", "visibility timeout", "subo el timeout del consumidor", "maxReceiveCount", "SQS con KMS", "reintentos de la pipe", "dead_letter_config", "starting position LATEST o TRIM_HORIZON", "procesamiento duplicado", "logs de EventBridge Pipes", "cuánto cuesta la pipe".
---

# SQS + EventBridge Pipes

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-sqs-pipes.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle, porqué y fuente de cada práctica: `references/practicas.md` (§A filtro sobre DynamoDB JSON, §B
`input_template`, §C origen DynamoDB: reintentos, DLQ, posición, logs; §D cola y DLQ: visibilidad, redrive, KMS,
métricas; §E consumidor Lambda). Léela antes de tocar el filtro, la plantilla o la `redrive_policy`. Páginas leídas y
fechas: `references/fuentes.md`.

Vecinas (enlaza, no copies): la función, su timeout, `maximum_concurrency` y `batchItemFailures` en `aws-lambda`;
duración de un trabajo de agente, síncrono o asíncrono e idempotencia en `aws-bedrock-agentcore` (§3 de su
practicas.md); el stream y la tabla en `aws-dynamodb`; la CMK en `aws-iam-kms-secrets`; alarmas en
`aws-observabilidad-costos`.

## Patrón recomendado

Un cambio de estado en una tabla (p. ej. `estado = FINALIZADA`) dispara trabajo asíncrono:

1. Stream de DynamoDB con `NEW_AND_OLD_IMAGES`.
2. Pipe con filtro de **transición**: `NewImage.<attr>.S = X` y `OldImage.<attr>.S` anything-but X, para no
   reprocesar si la fila se toca otra vez (§A). `batch_size = 1` si cada evento es independiente.
3. `input_template` que manda solo lo que el consumidor necesita (§B).
4. SQS estándar + DLQ con retención mayor; el consumidor Lambda con concurrencia acotada y `ReportBatchItemFailures`.
5. Alarma de la DLQ visible > 0 y de antigüedad en la cola (§D5).

Validación de patrones y plantillas (releído 2026-11-28):

- **anything-but: válido** en su forma simple (`"S": [{"anything-but": ["X"]}]`, fila "Not" de los operadores). Las
  variantes con prefix, suffix, wildcard o equals-ignore-case **no** valen en Pipes.
- **`eventName`: sobra.** La página de filtrado de Pipes lo lista entre los campos que no se pueden usar en patrones;
  el tutorial oficial sí lo usa. Exigir `OldImage` y `NewImage` ya implica MODIFY.
- **input_template: la doc se contradice en tres sitios** (comillas obligatorias, ponerlas en variables de ruta, y
  "no son necesarias; Pipes las añade"). Sin comillas es válida según la viñeta más detallada; confirmar con un
  mensaje real de la cola en una cuenta real.
- Si falta un atributo, Pipes deja la clave con `""`: un campo ausente llega vacío, no da error.

## Buenas prácticas

1. **Retry policy y DLQ en la pipe.** Por omisión reintentos y edad máxima valen -1 (infinito): un error de cliente
   (permisos, KMS) se reintenta hasta que el registro caduca a las 24 h del stream y se pierde. AWS sugiere una edad
   máxima menor que la retención del stream. Poner `maximum_retry_attempts`, `maximum_record_age_in_seconds` < 86 400
   y `dead_letter_config` a una SQS estándar propia, con alarma: su mensaje trae metadatos y no el registro, así que
   no sirve hacer redrive; hay que recuperar el registro del stream antes de 24 h. (§C1; fuente: API_PipeSourceDynamoDBStreamParameters, eb-pipes-dynamodb, https://docs.aws.amazon.com/solutions/latest/constructs/aws_dynamodbstreams_pipes_stepfunctions.html)
2. **`TRIM_HORIZON` si no se puede perder ningún evento.** Crear o actualizar la pipe tarda minutos en empezar a leer;
   con `LATEST` se pierden los eventos de ese hueco. Exige consumidor idempotente. (§C2; fuente: eb-pipes-dynamodb)
3. **Logs de la pipe a nivel ERROR**, sin `include_execution_data` (el payload va sin redactar). (§C6; fuente: eb-pipes-logs)
4. **Filtrar solo dentro de `dynamodb`** (Keys, NewImage, OldImage) con el tipo (`S`, `N`). Si una clave se repite en
   el patrón, solo cuenta la última. (§A1, §A4; fuente: with-ddb-filtering, eb-create-pattern-operators)
5. **Consumidor idempotente.** Pipe → SQS es al menos una vez y la cola estándar puede duplicar. La deduplicación va en
   el servicio que hace el trabajo (`aws-bedrock-agentcore` si es un agente), no en la cola. (§D1; fuente:
   eb-pipes-dynamodb, standard-queues)
6. **Visibilidad ≥ 6 × timeout de la Lambda** (+ ventana de lote). Sube la visibilidad **antes** que el timeout:
   Lambda no lo comprueba al cambiar el timeout. Máximo 12 h. (§D2; fuente: services-sqs-configure, configuration-timeout)
7. **La visibilidad sigue a la decisión síncrono/asíncrono del consumidor.** 900 s solo admite un timeout de hasta
   150 s. Con invocación síncrona de hasta 15 min, timeout 900 s ⇒ visibilidad ≥ 5 400 s, y cada reintento espera
   90 min. Con asíncrona, la Lambda sigue corta y 360-900 s bastan. (§D2; cálculo con services-sqs-configure)
8. **`maxReceiveCount` ≥ 5 con Lambda.** Un valor bajo manda a la DLQ por un fallo puntual o un estrangulamiento. Con
   más de 3, SQS mueve al final de la cola lo recibido 3 o más veces. (§D3; fuente: services-sqs-configure, sqs-dead-letter-queues)
9. **Concurrencia del consumidor: ver `aws-lambda`** (`maximum_concurrency` ≤ reservada). Sin eso, el estrangulamiento
   consume recepciones y alimenta la DLQ. (§E2)
10. **DLQ con retención mayor que la cola** (estándar: cuenta desde el envío original) y **`redrive_allow_policy`**
    `byQueue`. (§D3; fuente: sqs-dead-letter-queues)
11. **SQS con CMK: permisos al productor y al consumidor.** Pipe: `kms:GenerateDataKey` + `kms:Decrypt`; Lambda:
    `kms:Decrypt`. La clave `aws/sqs` no admite cambiar su política. (§D4; fuente: sqs-key-management)
12. **CMK en el origen = `kms:Decrypt` en el rol de la pipe** y en la política de la clave. (§C5; fuente: eb-pipes-error-troubleshooting)
13. **No deshabilitar el stream.** Al reactivarlo cambia de ARN y hay que recrear la pipe. (§C4; fuente: eb-pipes-dynamodb)
14. **Alarmar la DLQ con `ApproximateNumberOfMessagesVisible`** (el redrive no suma en `NumberOfMessagesSent`) y la
    cola con `ApproximateAgeOfOldestMessage`. (§D5; fuente: sqs-available-cloudwatch-metrics)

## Cuotas, límites y costos

| Dato | Valor | Fuente |
|---|---|---|
| Retención del stream de DynamoDB | 24 h | Streams.html |
| Sondeo del stream por la pipe | 4 veces por segundo por shard | eb-pipes-dynamodb.html |
| Lote a SQS como destino | máx. 10 | eb-pipes-batching-concurrency.html |
| Ejecución de una pipe | máx. 5 min, no ampliable | eb-pipes-batching-concurrency.html |
| Pipes por cuenta | 1000 | eb-quota.html |
| Ejecuciones concurrentes por cuenta | 1000 (3000 en us-east-1, us-west-2, eu-west-1) | eb-quota.html |
| Reintentos / edad máx. de registro (origen DynamoDB) | -1 a 10 000 / -1 a 604 800 s; -1 = infinito (por omisión) | API_PipeSourceDynamoDBStreamParameters |
| Filtros por pipe (Terraform) | 5 patrones, 4096 caracteres cada uno | registry pipes_pipe |
| `input_template` | máx. 8192 caracteres | registry pipes_pipe |
| Mensaje SQS | máx. 1 MiB; retención 60 s a 14 días, por omisión 4 | quotas-messages.html |
| Visibilidad | por omisión 30 s, máx. 12 h | quotas-messages.html |
| Timeout de Lambda | por omisión 3 s, máx. 1 800 s | configuration-timeout.html |
| En vuelo (estándar) | ~120 000 | sqs-visibility-timeout.html |
| Reutilización de data key (SSE-KMS) | 60 s a 24 h, por omisión 300 s | sqs-server-side-encryption.html |
| Redrive de DLQ | hasta 500 msg/s, 36 h por tarea | sqs-configure-dead-letter-queue-redrive.html |
| Precio Pipes | 0,40 USD por millón; cobra solo lo que pasa el filtro (del ejemplo de la página) | https://aws.amazon.com/eventbridge/pricing/ |
| Precio SQS estándar | 0,40 USD por millón (primer tramo, anuncio oficial; la tabla de precios no renderizó) | https://aws.amazon.com/about-aws/whats-new/2016/11/amazon-sqs-introduces-fifo-queues-with-exactly-once-processing-and-lower-prices-for-standard-queues/ |
| Precio KMS (si se pasa a CMK) | ver `aws-iam-kms-secrets` | https://aws.amazon.com/kms/pricing/ |
| Lecturas del stream por la pipe | la página de precios de DynamoDB no menciona Pipes: **POR VERIFICAR** | aws.amazon.com/dynamodb/pricing/on-demand/ |

## Antipatrones y qué hacer en su lugar

- Pipe sin DLQ ni reintentos finitos → un fallo persistente bloquea el shard hasta 24 h y descarta. En su lugar:
  reintentos finitos, edad < 86 400 s y `dead_letter_config`.
- Comillas en variables que son objetos o arrays en `input_template` → JSON roto. En su lugar: sin comillas, y
  probar con un mensaje real en una cuenta real.
- `anything-but` con `prefix`/`suffix`/`wildcard`/`equals-ignore-case` en Pipes → no soportado. En su lugar: la forma
  simple con lista de valores.
- `exists` en un nodo intermedio (`NewImage.estado`) → no filtra. En su lugar: la hoja (`NewImage.estado.S`).
- `TRIM_HORIZON` sin consumidor idempotente → al crear reprocesa hasta 24 h de transiciones. En su lugar: primero la
  idempotencia, luego `TRIM_HORIZON`.
- Subir el timeout del consumidor sin subir antes la visibilidad → el mensaje reaparece mientras se procesa y se
  procesa dos veces. En su lugar: visibilidad ≥ 6 × timeout nuevo en el mismo cambio.
- `maxReceiveCount` bajo con concurrencia reservada y sin `maximum_concurrency` → mensajes sanos en la DLQ. En su
  lugar: `maxReceiveCount` ≥ 5 y el tope del ESM de `aws-lambda`.
- Cambiar la CMK de la cola y borrar la vieja con mensajes cifrados con ella. En su lugar: conservarla hasta vaciar.
- Logs con `include_execution_data = ["ALL"]` → payload sin redactar. En su lugar: nivel ERROR sin execution data.

## Checklist de revisión

- [ ] `grep -n eventName` sobre el módulo de la pipe no imprime nada; el filtro solo usa claves bajo `dynamodb`.
- [ ] Un mensaje real leído de la cola en una cuenta real trae todos los campos de la plantilla no vacíos.
- [ ] `plan` muestra `dynamodb_stream_parameters` con `maximum_retry_attempts`, `maximum_record_age_in_seconds`
      (< 86400) y `dead_letter_config`; la política de la pipe tiene `sqs:SendMessage` sobre esa DLQ.
- [ ] `starting_position` decidido por escrito (y consumidor idempotente si es `TRIM_HORIZON`).
- [ ] `log_configuration { level = "ERROR" }` con log group con `retention_in_days`.
- [ ] `visibility_timeout_seconds` ≥ 6 × `timeout` del consumidor.
- [ ] `maxReceiveCount` ≥ 5 en la `redrive_policy`, y el texto de la alarma de la DLQ dice el mismo número.
- [ ] `scaling_config.maximum_concurrency` ≤ `reserved_concurrent_executions` (casilla de `aws-lambda`).
- [ ] DLQ con `message_retention_seconds` > cola y `redrive_allow_policy` `byQueue`.
- [ ] Si la cola usa CMK: `kms:GenerateDataKey` + `kms:Decrypt` en la pipe y `kms:Decrypt` en la Lambda.
- [ ] Alarmas: DLQ visible > 0 y `ApproximateAgeOfOldestMessage` de la cola.
- [ ] El log de fallo del consumidor lleva el id de negocio (y el Correlation ID), no solo `messageId`.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
