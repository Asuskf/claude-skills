---
name: aws-dynamodb
description: Especialista en Amazon DynamoDB. Úsala al revisar, cambiar o depurar tablas DynamoDB en Terraform (claves, GSI, stream, TTL, PITR, KMS, deletion protection, on-demand), el código que las lee o escribe, los permisos IAM de grano fino sobre ellas o la migración de hash_key/range_key de un GSI a key_schema. Se dispara con frases como "revisa las tablas DynamoDB", "agrega un GSI", "hash_key is deprecated", "migra a key_schema", "el stream no dispara", "TTL no borra", "throttling en DynamoDB", "partición caliente", "límite de 400 KB", "PITR", "restaurar una tabla", "cifrado con KMS en DynamoDB", "idempotencia", "PutItem pisa otro ítem", "transacciones", "ConsistentRead", "LeadingKeys", "que el rol solo toque sus filas", "contador con TTL", "cuánto cuesta DynamoDB".
---

# DynamoDB

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-dynamodb.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle de cada práctica, con su porqué: `references/practicas.md` (§1 claves, §2 índices,
§3 escrituras e idempotencia, §4 streams, §5 TTL, §6 capacidad y costo, §7 respaldo y cifrado, §8 Terraform,
§9 alarmas, §10 permisos IAM). Léela antes de cambiar un esquema o un rol. Páginas leídas y fechas:
`references/fuentes.md`. Vecinas: EventBridge Pipes y SQS en aws-sqs-pipes, la CMK en aws-iam-kms-secrets, las alarmas y
AWS Backup en aws-observabilidad-costos.
Base de las URLs: `https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/` (abreviada como `DG/`).

## Buenas prácticas

Claves y modelo
- Diseña la PK para repartir la carga; cada partición da como máximo 3 000 RCU y 1 000 WCU por segundo
  (fuente: DG/bp-partition-key-design.html). Un id aleatorio (UUID) reparte bien.
- Si una sola PK recibe más de 1 000 escrituras/s, usa sufijos calculados (write sharding)
  (fuente: DG/bp-partition-key-sharding.html).
- La SK debe ser única por evento: `PutItem` reemplaza el ítem con la misma clave
  (fuente: DG/Expressions.ConditionExpressions.html). `<ts>#<usuario>` choca si un usuario emite 2 eventos en el mismo instante.
- Ítems < 400 KB; lo grande (PDF, logs largos) va a S3 con puntero en el ítem (fuente: DG/bp-use-s3-too.html).

Índices
- Pocos GSI y proyección mínima: `ALL` puede duplicar almacenamiento y escrituras (fuente: DG/bp-indexes-general.html).
- Un GSI es siempre eventualmente consistente y no admite `GetItem`; el código debe tolerar resultados atrasados
  (fuente: DG/GSI.html).
- Un ítem sin los atributos clave del GSI no entra en el índice (índice disperso) (fuente: DG/GSI.html).

Escrituras y lecturas
- Crea con `ConditionExpression="attribute_not_exists(<pk>)"` para no pisar otro ítem
  (fuente: DG/Expressions.ConditionExpressions.html).
- Lee con `ConsistentRead=True` justo después de escribir si el flujo lo necesita; cuesta el doble
  (fuente: DG/HowItWorks.ReadConsistency.html).
- Transacciones solo si hace falta todo-o-nada: máx. 100 acciones y 4 MB, doble consumo, `ClientRequestToken`
  idempotente 10 min (fuente: DG/transaction-apis.html). Para cargas masivas, `BatchWriteItem`.
- Reintentos de SQS/Pipe son al menos una vez: `PutItem` con clave determinista (p. ej. `usuario_id`+`pedido_id`) es
  idempotente por diseño (fuente: DG/transaction-apis.html, sección idempotencia).
- Un contador por ventana (límite de uso) es un `UpdateItem` con `ADD` + condición y su `expires_at`; necesita
  TTL activo en su tabla. Detalle en `references/practicas.md` 3.7.

Permisos (IAM de grano fino)
- Acota cada rol a sus filas con `dynamodb:LeadingKeys` (`ForAllValues` + `Null = false`) y a sus atributos con
  `dynamodb:Attributes`, limitando además `ReturnValues` y `Select`; si limitas atributos, no des `PutItem`
  (fuente: DG/specifying-conditions.html). Ejemplos en `references/practicas.md` §10.

Streams
- Un `PutItem`/`UpdateItem` que no cambia datos no genera registro; los registros viven 24 h
  (fuente: DG/Streams.html). Si el consumidor falla más de 24 h se pierden registros.
- Orden garantizado solo por ítem; máximo 2 lectores simultáneos por shard (1 en global tables)
  (fuente: DG/Streams.html, DG/ServiceQuotas.html).
- `StreamViewType` no se puede editar: cambiarlo es apagar y crear otro stream (nuevo ARN → actualizar el consumidor)
  (fuente: DG/Streams.html).

TTL
- El atributo debe ser **Number** en epoch **segundos**; cualquier otro tipo se ignora. Borra en pocos días, sin
  consumir escrituras, y emite un borrado de servicio al stream (fuente: DG/TTL.html, DG/time-to-live-ttl-before-you-start.html).
- Filtra expirados en `Query` (`expires_at > :now`) porque pueden seguir días (fuente: DG/TTL.html).

Capacidad y costo
- On-demand es el modo recomendado; tabla nueva aguanta 4 000 escrituras/s y 12 000 lecturas/s, y se duplica el pico
  previo (fuente: DG/on-demand-capacity-mode.html).
- Fija `on_demand_throughput` como tope de costo ante código desbocado; es best-effort (fuente:
  DG/on-demand-capacity-mode-max-throughput.html).

Protección de datos
- PITR: hasta 35 días con granularidad de segundo; acortar el período no baja el precio; restaurar crea otra tabla
  (fuente: DG/Point-in-time-recovery.html).
- Deletion protection activada fuera de local; viene apagada por defecto y no la heredan tablas restauradas
  (fuente: DG/WorkingWithTables.Basics.html).
- CMK: simétrica; quien llama necesita `kms:Decrypt` (y `GenerateDataKey` para escribir). Si DynamoDB pierde acceso a la
  clave, **archiva la tabla** (fuente: DG/encryption.usagenotes.html, DG/WorkingWithTables.Basics.html).
- Al rotar a otra CMK, deja la anterior activa hasta `SSEDescription.Status = ENABLED` (fuente: DG/encryption.usagenotes.html).

Terraform
- En el proveedor 6.73.0 lo deprecado es `hash_key`/`range_key` **dentro de `global_secondary_index`**; se reemplaza por bloques
  `key_schema { attribute_name, key_type = "HASH"|"RANGE" }`. El `hash_key` de la tabla sigue documentado como
  Required (fuente: registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/dynamodb_table).
- Define en `attribute` solo los atributos clave de tabla o índices; otros causan un plan infinito (misma fuente).

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| Ítem | 400 KB | DG/bp-use-s3-too.html |
| Partición | 3 000 RCU / 1 000 WCU por s | DG/bp-partition-key-design.html |
| Tabla on-demand (cuota por defecto) | 40 000 RRU y 40 000 WRU por s, ajustable | DG/ServiceQuotas.html |
| GSI por tabla | 20 (ajustable vía Soporte); LSI 5 (fijo) | DG/ServiceQuotas.html |
| Atributos proyectados con `INCLUDE` | 100 sumando todos los índices de la tabla | DG/ServiceQuotas.html |
| Stream | 24 h; 2 lectores por shard (1 en global tables) | DG/Streams.html, DG/ServiceQuotas.html |
| Lecturas del stream | 0,02 USD por 100 000; gratis para triggers de Lambda y global tables. Pipes no se menciona: **POR VERIFICAR** | aws.amazon.com/dynamodb/pricing/on-demand/ |
| Transacción | 100 acciones, 4 MB, 2× consumo | DG/transaction-apis.html |
| Query | 1 MB por respuesta | DG/GSI.html |
| PITR | 1-35 días; precio por tamaño de tabla + LSI | DG/Point-in-time-recovery.html |
| Sobrecosto de almacenamiento | 100 bytes por ítem e ítem de índice | DG/WorkingWithTables.Basics.html, DG/GSI.html |
| Precios us-east-1, Standard, on-demand | 0,625 USD/M WRU; 0,125 USD/M RRU; 0,25 USD/GB-mes (25 GB gratis); PITR 0,20 USD/GB-mes. Tomados de los ejemplos de la página (releídos 2026-11-27, sin cambios) | aws.amazon.com/dynamodb/pricing/on-demand/ |
| KMS con la CMK | 1 USD/mes por la clave (compartida, no por tabla) + 0,03 USD por 10 000 llamadas; 20 000 gratis/mes. DynamoDB cachea la clave de tabla 5 min por llamante | aws.amazon.com/kms/pricing/, DG/encryption.usagenotes.html |

## Antipatrones y qué hacer en su lugar
- `PutItem` sin condición en una creación → sobrescritura silenciosa. En su lugar: `attribute_not_exists(<pk>)`.
- SK de eventos basada solo en timestamp → se pierden eventos simultáneos (`BatchWriteItem` no admite condiciones).
  En su lugar: `"<ts>#<usuario>#<seq>"` o un ULID.
- TTL escrito como string ISO o en milisegundos → nunca expira. En su lugar: `int(time.time()) + N` (Number).
- Leer un GSI para decidir algo justo después de escribir → dato viejo. En su lugar: `GetItem` con
  `ConsistentRead=True` en la tabla base.
- Proyección `ALL` por costumbre en tablas de muchas escrituras. En su lugar: `KEYS_ONLY` o `INCLUDE` con lo que
  pide la consulta.
- Cambiar `stream_view_type` en Terraform sin más → nuevo ARN y consumidor roto. En su lugar: cambiar tabla y consumidor en el
  mismo apply y revisar el `plan`.
- Programar el borrado o desactivar una CMK compartida → tablas archivadas. En su lugar: inventariar sus usos
  (skill aws-iam-kms-secrets) antes de tocarla.
- Añadir `attribute {}` para campos no clave → plan que nunca converge. En su lugar: declarar solo claves de tabla
  e índices.
- Dar `PutItem` a un rol que solo debe cambiar algunos atributos → puede reescribir la fila entera. En su lugar:
  solo `UpdateItem` con `dynamodb:Attributes` y `ReturnValues` acotados.

## Checklist de revisión
- [ ] Toda PK nueva reparte carga; ninguna recibe > 1 000 escrituras/s.
- [ ] Las creaciones usan `attribute_not_exists`; las SK de eventos son únicas (contador o ULID).
- [ ] El atributo de TTL es Number en epoch segundos en todo productor.
- [ ] Cada GSI tiene consulta real y proyección justificada (`KEYS_ONLY`/`INCLUDE` si basta).
- [ ] Lecturas tras escritura con `ConsistentRead=True` donde el flujo lo exige.
- [ ] `deletion_protection = true` y PITR activo en entornos reales; la CMK no se puede borrar sin revisión.
- [ ] Hay alarmas de `WriteThrottleEvents`/`ReadThrottleEvents` (tabla y GSI) y `SystemErrors` (cómo se crean:
      skill aws-observabilidad-costos).
- [ ] Cada rol con acceso a una tabla tiene solo las acciones que usa; los que escriben atributos ajenos a su
      componente llevan `dynamodb:Attributes` + `ReturnValues`, y ninguno tiene `Scan` sin necesidad.
- [ ] `on_demand_throughput` definido o decidido no usarlo (decisión escrita).
- [ ] Cambios a claves o `stream_view_type`: `plan` revisado buscando `forces replacement`.
- [ ] La verificación del proyecto pasa y el `plan` no muestra avisos de deprecación (`hash_key is deprecated`).

## Probar sin AWS
- Un emulador puede crear y releer tablas, stream, PITR, GSI, TTL y KMS, pero no prueba el borrado real por TTL, el
  throttling por partición, el archivado por pérdida de la CMK, la restauración PITR ni los costos: eso va en una
  cuenta real.
