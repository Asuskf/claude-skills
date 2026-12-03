# Prácticas de DynamoDB en detalle

`DG/` = `https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/`. Cada práctica: regla, porqué y fuente.
Cómo aplica a un proyecto concreto va en su `docs/skills/aws-dynamodb.md`. Ejemplos con nombres genéricos (`pedidos`,
`eventos`, `usuario_id`).

## 1. Claves de partición y ordenación

**1.1 Reparte la carga entre claves de partición.**
Por qué: cada partición física da como máximo 3 000 unidades de lectura y 1 000 de escritura por segundo. El tamaño del
ítem cuenta: leer un ítem de 20 KB con consistencia fuerte consume 5 RCU. La capacidad adaptativa existe en on-demand
y en provisionado, pero no salta el límite por partición.
Fuente: DG/bp-partition-key-design.html

**1.2 Usa write sharding solo si una clave se calienta.**
Por qué: un sufijo aleatorio (1..N) reparte las escrituras, pero obliga a consultar N claves y unir los resultados. Un
sufijo calculado a partir de un atributo conocido permite además hacer `GetItem` directo.
Fuente: DG/bp-partition-key-sharding.html

**1.3 La clave primaria debe ser única por evento.**
Por qué: `PutItem` reemplaza entero el ítem que tenga la misma clave. `BatchWriteItem` no admite condiciones.
Una SK `"<ts>#<usuario>"` choca si un usuario emite dos eventos con el mismo timestamp, y el segundo borra al primero
sin avisar. Para evitarlo, añade un contador por usuario o usa un ULID: `"<ts>#<usuario>#<seq>"`.
Fuente: DG/Expressions.ConditionExpressions.html

**1.4 Para series temporales de mucho volumen, evalúa una tabla por período y la clase Standard-IA en las viejas.**
Por qué: casi todo el tráfico va al período actual. En las tablas viejas pesa más el almacenamiento, y Standard-IA lo
abarata a cambio de encarecer el throughput.
Fuente: DG/bp-time-series.html

## 2. Índices secundarios

**2.1 Mantén pocos índices, cada uno con una consulta real.**
Por qué: un índice que casi no se usa igual cobra almacenamiento e I/O.
Fuente: DG/bp-indexes-general.html

**2.2 Proyecta solo lo que la consulta necesita.**
Por qué: `ALL` puede duplicar el almacenamiento y las escrituras. Cada cambio en un atributo proyectado también
escribe en el índice. Las entradas de menos de 1 KB se redondean a 1 WCU, así que proyectar poco solo ahorra cuando
la entrada pasaría de 1 KB. Con `INCLUDE`, los `NonKeyAttributes` de todos los índices de la tabla suman como
máximo 100 (repetir un nombre en dos índices cuenta dos veces); `KEYS_ONLY` y `ALL` no cuentan.
Fuente: DG/bp-indexes-general.html, DG/GSI.html, DG/ServiceQuotas.html

**2.3 Un GSI se lee con consistencia eventual y no admite `GetItem`.**
Por qué: la tabla propaga los cambios al índice de forma asíncrona. Suele tardar una fracción de segundo, pero ante
fallos puede tardar más. Para comprobar en el momento si un ítem ya existe, lee la tabla base por su clave, no el GSI.
Fuente: DG/GSI.html, DG/HowItWorks.ReadConsistency.html

**2.4 Índices dispersos.**
Por qué: si a un ítem le falta un atributo clave del GSI, ese ítem no se escribe en el índice ni consume WCU de él.
Fuente: DG/GSI.html

**2.5 Tipos de las claves de índice.**
Por qué: los tipos deben coincidir con los del esquema. Si no, la escritura da `ValidationException`. El tipo String
ordena de forma lexicográfica: una fecha ISO 8601 en UTC ordena bien como S si siempre lleva el mismo formato de zona
(`+00:00` o `Z`); mezclarlos rompe el orden.
Fuente: DG/GSI.html

**2.6 Claves de varios atributos (multi-attribute keys).**
Por qué: un GSI admite hasta 4 atributos HASH y 4 RANGE, sin concatenar strings a mano.
Fuente: DG/GSI.html

## 3. Escrituras, lecturas e idempotencia

**3.1 Creación condicional.**
Usa `ConditionExpression="attribute_not_exists(<pk>)"` al crear el ítem. Si la condición falla, DynamoDB
devuelve "The conditional request failed". Con UUID4 la probabilidad de choque es mínima. Aun así, la condición
documenta la intención y protege si algún día el id llega del cliente.
Fuente: DG/Expressions.ConditionExpressions.html

**3.2 Orden de efectos externos.**
Si el código llama a otro servicio (p. ej. crea un recurso externo) y después escribe en DynamoDB, un fallo de la
escritura deja el recurso externo sin fila. Opciones: escribir antes un estado inicial (`CREADO`) y marcar `ERROR` si
la llamada externa falla, o reintentar la escritura. No hay transacciones entre DynamoDB y otro servicio.
Fuente: DG/transaction-apis.html (alcance: solo tablas DynamoDB de la misma cuenta y región)

**3.3 Consistencia de lectura.**
Por qué: la lectura eventual es la opción por defecto y cuesta la mitad. La lectura fuerte (`ConsistentRead=True`)
refleja todas las escrituras previas y solo existe en la tabla y en los LSI.
Fuente: DG/HowItWorks.ReadConsistency.html

**3.4 Transacciones solo si hace falta todo o nada.**
Límites: hasta 100 acciones y 4 MB. Cada ítem consume dos lecturas o escrituras (preparar y confirmar), incluso
cuando la transacción se cancela. `ClientRequestToken` hace idempotente `TransactWriteItems` durante 10 minutos, y
reusarlo con otros parámetros da `IdempotentParameterMismatch`. El stream no garantiza que los registros de una
transacción lleguen juntos ni en orden. No uses transacciones para cargas masivas: para eso está `BatchWriteItem`.
Fuente: DG/transaction-apis.html

**3.5 Idempotencia frente a reintentos de SQS y de la Pipe.**
Por qué: la entrega es al menos una vez. Un `PutItem` con clave determinista (`usuario_id` + `pedido_id`) produce el
mismo resultado si se repite. En cambio, un `UpdateItem` con `ADD` o con contadores no es idempotente.
Fuente: DG/transaction-apis.html (idempotencia), DG/Expressions.ConditionExpressions.html

**3.6 Ítems grandes.**
Límite: 400 KB por ítem. Si se supera, la escritura da `ValidationException`. Para vigilar el tamaño, usa
`ReturnConsumedCapacity`. Alternativas: comprimir el atributo y guardarlo como Binary, partir el ítem en varios con la
misma PK, o subirlo a S3 y guardar el puntero. Si usas S3, recuerda que no hay transacción entre S3 y DynamoDB y que
hay que limpiar los objetos huérfanos.
Fuente: DG/bp-use-s3-too.html

**3.7 Contador por ventana con TTL (límite de uso).**
Cómo: un ítem por usuario (y otro por tenant) y ventana, con `UpdateItem` + `ADD usos :uno` + condición
`attribute_not_exists(usos) OR usos < :max`; si la condición falla, la API responde 429. El ítem lleva
`expires_at` (Number, epoch s) para que TTL lo limpie.
Ojo:
- `ADD` no es idempotente (3.5): un reintento cuenta dos veces. Para un límite de abuso es aceptable.
- El contador necesita TTL activo en su tabla: o se activa en la tabla donde vive, o va en una tabla propia.
- Si el contador vive en una tabla con stream, su ítem entra al stream (el consumidor debe descartarlo) y no entra en
  un GSI mientras no tenga sus atributos clave (índice disperso, 2.4).
- Los expirados pueden seguir días: la condición debe ignorar ventanas vencidas, no fiarse del borrado.
Fuente: DG/Expressions.ConditionExpressions.html, DG/TTL.html, DG/GSI.html, DG/Streams.html

## 4. DynamoDB Streams

**4.1 Garantías.** Cada registro aparece una sola vez, y los cambios de un mismo ítem llegan en orden. No hay orden
entre ítems distintos. Fuente: DG/Streams.html

**4.2 Retención de 24 h.** Pasado ese plazo, los registros se pueden recortar en cualquier momento. Si el consumidor
está caído más de 24 h, se pierden registros. Por eso conviene alarmarlo; si es una Pipe, su configuración va en la
skill aws-sqs-pipes. Fuente: DG/Streams.html

**4.3 Las escrituras que no cambian nada no generan registro.** Repetir el mismo valor de `estado` no dispara
otro procesamiento. Un filtro `anything-but` en el consumidor lo refuerza. Fuente: DG/Streams.html

**4.4 `StreamViewType` no se puede editar.** Para cambiarlo hay que apagar el stream y crear otro, que tendrá otro ARN.
Terraform lo verá como un cambio en `stream_arn`, y el consumidor (p. ej. una Pipe) tendrá que actualizarse. Al
desactivar el stream, los datos siguen legibles 24 h. Fuente: DG/Streams.html

**4.5 Lectores por shard.** Diseña para un máximo de 2 procesos simultáneos por shard (1 si la tabla es global);
con más, hay throttling. No añadas un segundo consumidor sin revisar esto.
Fuente: DG/Streams.html, DG/ServiceQuotas.html

**4.6 Cifrado.** El stream se cifra con la clave de la tabla. Quien lo lee necesita `kms:Decrypt` sobre la CMK. Fuente: DG/Streams.html, DG/encryption.usagenotes.html

**4.7 Costo de leer el stream.** DynamoDB cobra las lecturas del stream: 0,02 USD por 100 000 en us-east-1. Son
gratis las de los triggers de Lambda (salvo Lambda Managed Instances) y las de global tables. La página no menciona
EventBridge Pipes. **POR VERIFICAR** si la Pipe paga como lector normal: sondea el shard 4 veces por segundo (skill
aws-sqs-pipes), así que sería del orden de 10 M de lecturas al mes por shard.
Fuente: https://aws.amazon.com/dynamodb/pricing/on-demand/

## 5. TTL

**5.1 Formato.** El atributo es Number, en epoch de segundos. Si es de otro tipo, TTL lo ignora. Si la fecha es de más
de 5 años en el pasado, tampoco se considera. No hay duración mínima.
Fuente: DG/TTL.html, DG/time-to-live-ttl-before-you-start.html

**5.2 Momento del borrado.** Los ítems expirados se borran normalmente en pocos días, sin consumir WCU. Mientras
tanto siguen apareciendo en `Query`, así que hay que filtrarlos. Se borran también de los GSI. En el stream aparecen
como borrados de servicio, no de usuario.
Fuente: DG/TTL.html

**5.3 Actualizar un ítem expirado.** Usa una condición para no revivir un ítem que ya se borró.
Fuente: DG/TTL.html

## 6. Capacidad y costo

**6.1 On-demand.** Es el modo por defecto y el recomendado. Una tabla nueva aguanta 4 000 escrituras/s y 12 000
lecturas/s, y absorbe al instante hasta el doble del pico anterior. Si el tráfico supera el doble del pico en menos de
30 min, puede haber throttling. Sin tráfico, no se cobra throughput. Se puede pasar de provisionado a on-demand hasta
4 veces en 24 h.
Fuente: DG/on-demand-capacity-mode.html

**6.2 Tope por tabla (`on_demand_throughput`).** Acota el costo y protege de código desbocado. Es un objetivo de
"mejor esfuerzo": el burst capacity puede superarlo un rato. El mínimo es 1 unidad/s y debe ser menor que la cuota por
tabla. Al superarlo, DynamoDB responde `ThrottlingException`. Las métricas son `OnDemandMaxReadRequestUnits` y
`OnDemandMaxWriteRequestUnits`.
En Terraform: `on_demand_throughput { max_read_request_units, max_write_request_units }`, con `-1` para quitarlo.
Fuente: DG/on-demand-capacity-mode-max-throughput.html, registry dynamodb_table

**6.3 Cuota por defecto.** 40 000 RRU y 40 000 WRU por tabla en on-demand. Se puede ajustar.
Fuente: DG/ServiceQuotas.html

**6.4 Almacenamiento.** Se suman 100 bytes por ítem y por cada entrada de índice.
Fuente: DG/WorkingWithTables.Basics.html, DG/GSI.html

**6.5 Precios (us-east-1, clase Standard, on-demand).** 0,625 USD por millón de WRU, 0,125 USD por millón de RRU,
0,25 USD por GB-mes (los primeros 25 GB entran en la capa gratuita) y PITR a 0,20 USD por GB-mes. Las cifras salen de
los ejemplos de la página, no de su tabla; revísalas antes de un presupuesto formal.
KMS suma 1 USD/mes por la CMK y 0,03 USD por 10 000 llamadas (20 000 gratis al mes); la caché de 5 min de la clave
de tabla reduce las llamadas.
Fuente: https://aws.amazon.com/dynamodb/pricing/on-demand/, https://aws.amazon.com/kms/pricing/

## 7. Respaldo, borrado y cifrado

**7.1 PITR.** Guarda hasta 35 días con granularidad de segundo. `RecoveryPeriodInDays` va de 1 a 35, y acortarlo no
cambia el precio, que depende del tamaño de la tabla y de sus LSI. Si se desactiva y se vuelve a activar, la ventana
se reinicia. Restaurar crea una tabla nueva, también en otra región si se quiere. Para deshacer escrituras erróneas
hay dos caminos: restaurar la tabla completa o revertir en el sitio solo los ítems afectados.
Fuente: DG/Point-in-time-recovery.html, DG/bp-pitr-recovery.html

**7.2 Deletion protection.** Viene apagada por defecto, también en las tablas restauradas. Con ella activa, nadie puede
borrar la tabla. Si DynamoDB pierde acceso a la CMK, igual archiva la tabla: hace un backup y borra la original.
Fuente: DG/WorkingWithTables.Basics.html

**7.3 Cifrado con una CMK.** Todo se cifra siempre en reposo, y la clave se puede cambiar sin corte. Requisitos:
- La clave debe ser simétrica.
- DynamoDB necesita `Encrypt`, `Decrypt`, `ReEncrypt*`, `GenerateDataKey*`, `DescribeKey` y `CreateGrant` en nombre
  de quien crea la tabla.
- La clave de la tabla se cachea 5 minutos por llamante.
- Al pasar a otra CMK, la anterior debe seguir activa hasta que la nueva aparezca en `SSEDescription`.
- Los backups bajo demanda conservan la clave con la que se crearon.
- Si se desactiva la CMK, los borrados por TTL siguen 30 minutos.
- Nunca programes el borrado de una CMK compartida sin inventariar las tablas que cifra: quedarían archivadas.

Fuente: DG/EncryptionAtRest.html, DG/encryption.usagenotes.html

## 8. Terraform (`aws_dynamodb_table`, proveedor 6.73.0)

**8.1 Qué está deprecado en los GSI.** La documentación marca como Deprecated `hash_key` y `range_key` **dentro de
`global_secondary_index`**. El `hash_key` de la tabla sigue como "Required, Forces new resource". Migración del GSI:

```hcl
global_secondary_index {
  name            = global_secondary_index.value.name
  projection_type = "ALL"
  key_schema {
    attribute_name = global_secondary_index.value.hash
    key_type       = "HASH"
  }
  key_schema {
    attribute_name = global_secondary_index.value.range
    key_type       = "RANGE"
  }
}
```

**POR VERIFICAR** con un `plan`: que el cambio no reemplace el GSI ni la tabla, y que el aviso venga solo del GSI. Si el `range` del GSI pudiera ser nulo, genera los bloques con un `dynamic "key_schema"`.
Fuente: registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/dynamodb_table

**8.2 Atributos.** Declara en `attribute` solo los atributos clave de la tabla, los GSI y los LSI. Otros atributos
provocan un plan que nunca converge. Con `for_each`, un `compact` + `toset` de las claves lo cumple. Misma fuente.

**8.3 Argumentos útiles que aún no se usan:**
- `point_in_time_recovery.recovery_period_in_days`, por defecto 35.
- `on_demand_throughput`, también por GSI. Mínimo 1; `-1` lo quita.
- `table_class` (`STANDARD` o `STANDARD_INFREQUENT_ACCESS`).
- `warm_throughput`: mínimos 12 000 lecturas/s y 4 000 escrituras/s. Escribir esos mínimos a mano da diferencias en
  cada `plan`, y en la tabla base no se puede bajar.
- `restore_*` para restaurar desde Terraform.

La doc de la rama `main` del proveedor cita además un recurso `aws_dynamodb_global_secondary_index` para GSI
gestionados fuera de la tabla. **POR VERIFICAR** que exista en 6.73.0 antes de usarlo; la migración a `key_schema` no lo necesita.

Ojo: un LSI solo se puede crear junto con la tabla (Forces new resource). Misma fuente.

**8.4 Import.** Se importa por `name`, con un bloque `import { to = ..., id = "<tabla>" }`. Misma fuente.

## 9. Monitoreo

Alarmas que CloudWatch recomienda para DynamoDB:

| Métrica | Dimensión | Estadística | Período / datapoints |
|---|---|---|---|
| `WriteThrottleEvents` | tabla y GSI | Sum | 60 s, 5/5 |
| `ReadThrottleEvents` | tabla y GSI | Sum | 60 s, 5/5 |
| `SystemErrors` | tabla | Sum | 60 s, 15/15 |
| `SuccessfulRequestLatency` | tabla + operación | Average | 60 s, 10/10 |
| `UserErrors` | cuenta | Sum | 60 s, 10/10 |

Los umbrales dependen del tráfico y se fijan con datos históricos. Las alarmas de capacidad de cuenta solo aplican en
modo provisionado. Con `on_demand_throughput` definido, vigila también `OnDemandMaxReadRequestUnits` y
`OnDemandMaxWriteRequestUnits` (6.2).
Fuente: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Best_Practice_Recommended_Alarms_AWS_Services.html

Dónde van y cómo se configuran (tema SNS, datos faltantes, convención de nombres): skill aws-observabilidad-costos.

## 10. Permisos de grano fino (IAM)

**10.1 Condiciones que ofrece DynamoDB.**
- `dynamodb:LeadingKeys`: valor de la clave de partición. Exige `ForAllValues`. Como `ForAllValues` es verdadero si
  la clave no viene (por ejemplo en `Scan`), agrega `"Null": {"dynamodb:LeadingKeys": "false"}`.
- `dynamodb:Attributes`: atributos de primer nivel que nombra la petición. Se evalúa sobre la petición, no sobre la
  respuesta: una lectura sin `ProjectionExpression` devuelve todo.
- Por eso, al limitar atributos, limita también `dynamodb:Select` (`SPECIFIC_ATTRIBUTES`) en lecturas y
  `dynamodb:ReturnValues` (`NONE`, `UPDATED_OLD`, `UPDATED_NEW`) en escrituras, con `StringEqualsIfExists`.
- `PutItem`, `DeleteItem` y `BatchWriteItem` reemplazan el ítem entero: no los des a un rol limitado por atributos.
- Con `dynamodb:Attributes` hay que listar las claves de la tabla y de los índices que estén en `Resource`.
- Prefiere políticas de permitir; la doc desaconseja las de denegar para DynamoDB.
Fuente: DG/specifying-conditions.html

**10.2 Rol que solo cambia algunos atributos.**
Ejemplo: un proceso que solo actualiza `estado` de un ítem de `pedidos`. Dale solo `UpdateItem`, con
`dynamodb:Attributes` = la clave y los atributos que escribe de verdad, y `ReturnValues` acotado; así no puede tocar
el tenant ni otros atributos. Quita `GetItem` o exige `Select = SPECIFIC_ATTRIBUTES`.
`LeadingKeys` solo sirve si el rol conoce el valor de la clave: un rol compartido por muchas instancias no lo conoce,
salvo que llegue como session tag (`${aws:PrincipalTag/...}`) al asumir el rol.

**10.3 Rol que trabaja sobre una sola partición.**
`LeadingKeys` = el valor de la PK tomado de una session tag. Si en otra tabla esa clave no es la PK, `LeadingKeys`
no la protege; un GSI que la tenga como PK sí.
Fuente: DG/specifying-conditions.html
