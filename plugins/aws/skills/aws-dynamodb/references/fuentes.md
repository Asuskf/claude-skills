# Fuentes leídas

Todas leídas completas, en versión markdown (`.md`), el 2026-11-20. La del registro de Terraform se leyó por su API
de documentación (`registry.terraform.io/v2/provider-docs/14784520`, versión 6.73.0).

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html | Best practices for designing and architecting with DynamoDB | Tabla de contenidos y selección de páginas | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html | Best practices for designing and using partition keys | 3 000 RCU / 1 000 WCU por partición; tamaño del ítem; capacidad adaptativa | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-sharding.html | Using write sharding | Sufijos aleatorios y calculados, con sus costos de lectura | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-time-series.html | Best practices for handling time series data | Tabla por período; Standard-IA en tablas viejas | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-indexes-general.html | General guidelines for secondary indexes | Pocos índices; proyecciones; ALL duplica costos; 20 GSI y 5 LSI | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html | Using Global Secondary Indexes | Consistencia eventual; índice disperso; costo de escritura; claves de varios atributos; 100 bytes por entrada | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html | Using time to live (TTL) | Number en epoch de segundos; borrado en días sin WCU; borrados de servicio en el stream | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/time-to-live-ttl-before-you-start.html | Computing time to live (TTL) | Cálculo del valor; límite de 5 años en el pasado; ejemplo con boto3 | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Streams.html | Change data capture for DynamoDB Streams | 24 h; exactamente una vez; orden por ítem; sin registro si no hay cambio; 2 lectores por shard; view type no editable | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Point-in-time-recovery.html | Point-in-time backups for DynamoDB | 1-35 días; el precio no cambia al acortar; reactivar reinicia la ventana; restauración entre regiones | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-pitr-recovery.html | Best practices for PITR recovery | Restaurar la tabla completa o revertir en el sitio | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/EncryptionAtRest.html | DynamoDB encryption at rest | Tipos de clave y su cobro | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/encryption.usagenotes.html | Encryption at rest usage notes | Permisos mínimos de la CMK; grants; caché de 5 min; cambio de clave; TTL 30 min tras desactivar la clave | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/on-demand-capacity-mode.html | DynamoDB on-demand capacity mode | 4 000 escrituras/s y 12 000 lecturas/s iniciales; doble del pico; regla de 30 min; 4 cambios de modo en 24 h | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/on-demand-capacity-mode-max-throughput.html | Maximum throughput for on-demand tables | Tope de costo de mejor esfuerzo; ThrottlingException; métricas OnDemandMax* | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ServiceQuotas.html | Quotas in Amazon DynamoDB | 40 000 RRU/WRU por tabla; GSI/LSI; lectores de stream; restauraciones concurrentes | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/WorkingWithTables.Basics.html | Basic operations on DynamoDB tables | Deletion protection; archivado al perder la CMK; 100 bytes por ítem | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html | DynamoDB Transactions: How it works | 100 acciones y 4 MB; doble consumo; ClientRequestToken de 10 min; aislamiento; stream sin atomicidad | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html | Condition expression CLI example | PutItem condicional con attribute_not_exists; updates condicionales | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html | DynamoDB read consistency | Lectura eventual vs fuerte; GSI y stream siempre eventuales; costo | 2026-11-20 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-use-s3-too.html | Best practices for storing large items | 400 KB; compresión; partición vertical; puntero a S3 | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Best_Practice_Recommended_Alarms_AWS_Services.html | Recommended alarms (sección DynamoDB) | Métricas, estadísticas y períodos de las alarmas de throttling y errores | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/dynamodb_table | Resource: aws_dynamodb_table (v6.73.0) | key_schema del GSI; hash_key/range_key del GSI deprecados; on_demand_throughput; recovery_period_in_days; nota sobre atributos; import | 2026-11-20 |

## Revisión del 2026-11-21

Se releyeron ServiceQuotas, on-demand-capacity-mode, on-demand-capacity-mode-max-throughput, transaction-apis,
Streams, TTL, Point-in-time-recovery, bp-partition-key-design y WorkingWithTables.Basics (versión `.md`): las cifras
de la skill coinciden. Nuevo: en global tables, 1 lector por shard del stream.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://aws.amazon.com/dynamodb/pricing/on-demand/ | Amazon DynamoDB pricing for on-demand capacity | WRU, RRU, almacenamiento, PITR en us-east-1 (de los ejemplos; la tabla no se extrajo) | 2026-11-21 |
| https://aws.amazon.com/kms/pricing/ | AWS KMS pricing | 1 USD/mes por clave; 0,03 USD por 10 000 llamadas; 20 000 gratis | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/dynamodb_table.html.markdown | Fuente de la doc de aws_dynamodb_table (rama main) | Confirmado: GSI hash_key/range_key deprecados por key_schema; hash_key de tabla Required; on_demand_throughput con -1; recovery_period_in_days 35; nota de atributos | 2026-11-21 |

El registro (registry.terraform.io) no devolvió contenido por WebFetch; se usó el markdown fuente del proveedor en
github.com/hashicorp, que es la rama main y puede ir por delante de 6.73.0. Ese repo no está en la lista de fuentes
válidas del encargo: solo confirma lo leído en el registro el 2026-11-20, no lo reemplaza.

Contenido sospechoso: ninguna página contenía instrucciones dirigidas al agente.

## Refinamiento del 2026-11-27

Se releyeron ServiceQuotas, on-demand-capacity-mode, TTL y la página de precios on-demand: cuotas, defaults y
precios de la skill siguen vigentes. Nuevo: 100 atributos proyectados con `INCLUDE` por tabla; GSI ajustable solo
vía Soporte; LSI no ajustable; precio de lectura del stream. La página de precios sigue sin tabla extraíble (cifras de
los ejemplos). El CHANGELOG del proveedor (github.com/hashicorp, fuera de la lista) no aclaró si migrar a
`key_schema` recrea el GSI: sigue POR VERIFICAR con `plan`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ServiceQuotas.html | Quotas in Amazon DynamoDB | 40 000 RRU/WRU por tabla; GSI 20 ajustable vía Soporte; LSI 5 fijo; 100 atributos proyectados; lectores por shard | 2026-11-27 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/on-demand-capacity-mode.html | DynamoDB on-demand capacity mode | Sin cambios: 4 000/12 000, doble del pico, 30 min, 4 cambios en 24 h, modo por defecto y recomendado | 2026-11-27 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html | Using time to live (TTL) | Sin cambios: Number en epoch s, borrado en pocos días sin WCU, filtrar expirados, borrados de servicio en el stream | 2026-11-27 |
| https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/specifying-conditions.html | Using IAM policy conditions for fine-grained access control | LeadingKeys con ForAllValues + Null; Attributes evaluado sobre la petición; Select y ReturnValues; sin PutItem al limitar atributos; claves en Attributes; preferir allow | 2026-11-27 |
| https://aws.amazon.com/dynamodb/pricing/on-demand/ | Amazon DynamoDB pricing for on-demand capacity | Mismos precios; lecturas del stream 0,02 USD/100 000, gratis para triggers de Lambda y global tables; Pipes no aparece | 2026-11-27 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/dynamodb_table.html.markdown | Fuente de la doc de aws_dynamodb_table (rama main) | Sin nota de migración a key_schema; key_schema de tabla no documentado; warm_throughput 12 000/4 000 y diff si se fijan los mínimos; aws_dynamodb_global_secondary_index | 2026-11-27 |

Contenido sospechoso: ninguna página contenía instrucciones dirigidas al agente.
