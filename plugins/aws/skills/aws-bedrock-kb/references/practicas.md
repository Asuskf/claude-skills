# Prácticas detalladas: Bedrock, Knowledge Bases y S3 Vectors

Base: `https://docs.aws.amazon.com/bedrock/latest/userguide/` (abreviado `br/`) y
`https://docs.aws.amazon.com/AmazonS3/latest/userguide/` (abreviado `s3/`). Leído el 2026-11-20/21; ciclo de vida,
modelos, caché, cuotas, permisos de la KB y límites de S3 Vectors revalidados el 2026-11-27.
Formato: regla · porqué · fuente. Esquema Terraform: proveedor AWS 6.73.0 (`terraform providers schema -json`).

## 1. Índice de S3 Vectors

- **Claves no filtrables `AMAZON_BEDROCK_TEXT` y `AMAZON_BEDROCK_METADATA`.** Bedrock guarda el texto del chunk y sus
  metadatos de gestión en esas claves. Si son filtrables cuentan para el límite de metadatos filtrables (2 KB en
  índices CLASSIC). El contexto extra de tablas y figuras también va ahí. En Terraform:
  `metadata_configuration { non_filterable_metadata_keys = [...] }` en `aws_s3vectors_index`. Máximo 10 claves no
  filtrables por índice. (fuente: br/knowledge-base-setup.html, br/kb-chunking.html, s3/s3-vectors-limitations.html)
- **Dimensión y métrica.** Titan v2 admite 1 024 (defecto), 512 o 256. Índice entre 1 y 4 096. Métrica coseno o
  euclídea. Solo float32. (fuente: br/knowledge-base-setup.html, br/titan-embedding-models.html)
- **Un índice por KB.** Mantiene la sincronización consistente. (fuente: s3/s3-vectors-bedrock-kb.html)
- **`s3VectorsConfiguration`: `indexArn` solo, o `vectorBucketArn` + `indexName`.** Pasar `indexArn` e `indexName`
  da `ValidationException`. (fuente: br/knowledge-base-setup.html)
- **Block Public Access siempre activo** en vector buckets; espacio IAM propio `s3vectors`. Si se usa rol propio,
  añadir una política de vector bucket que limite el acceso a ese rol. (fuente: s3/s3-vectors.html,
  s3/s3-vectors-bedrock-kb.html)
- **Escrituras fuertemente consistentes;** consultas sub-segundo en frío, ~100 ms en caliente. Bien para un agente que
  consulta pocas veces por tarea. (fuente: s3/s3-vectors.html)
- **Solo búsqueda semántica** desde la KB (aunque S3 Vectors ya tiene full-text e híbrida en su API propia, la KB no
  la usa). (fuente: s3/s3-vectors-bedrock-kb.html, br/kb-test-config.html)

## 2. Cifrado

- **SSE-S3 por defecto; SSE-KMS opcional, a nivel de bucket o de índice. No se cambia después.** (fuente:
  s3/s3-vectors-data-encryption.html)
- **Clave por ARN completo** (no alias ni ID). **Principal `indexing.s3vectors.amazonaws.com`** con `kms:Decrypt`,
  condicionado por `aws:SourceAccount`, `aws:SourceArn` (`arn:aws:s3vectors:<region>:<cuenta>:bucket/*`) y
  `kms:EncryptionContextKeys`. Los principales IAM que usan vectores necesitan `kms:Decrypt` (y `GenerateDataKey`
  para crear el bucket) vía `s3vectors.<region>.amazonaws.com`. (fuente: s3/s3-vectors-data-encryption.html)
- **Data source S3 con KMS:** el rol de la KB necesita `kms:Decrypt` con `kms:ViaService = s3.<region>.amazonaws.com`.
  (fuente: br/kb-permissions.html, br/encryption-kb.html)
- **Datos transitorios de ingesta:** opcionalmente con CMK (`server_side_encryption_configuration` del data source);
  el rol necesita `kms:GenerateDataKey` y `kms:Decrypt`. (fuente: br/encryption-kb.html)
- Si el corpus es confidencial y el bucket de origen ya usa una CMK, crear también el vector bucket con KMS antes del
  primer apply.

## 3. Rol de servicio de la KB

- **Trust:** `bedrock.amazonaws.com`, `aws:SourceAccount` y `ArnLike aws:SourceArn`
  `arn:aws:bedrock:<region>:<cuenta>:knowledge-base/*`; cambiar `*` por el ID cuando exista. Evita el "confused
  deputy". (fuente: br/kb-permissions.html)
- **Modelo de embeddings:** `bedrock:InvokeModel` sobre `foundation-model/amazon.titan-embed-text-v2:0` en la región.
  (fuente: br/kb-permissions.html)
- **S3:** `s3:ListBucket` sobre el bucket y `s3:GetObject` sobre los objetos, con `aws:ResourceAccount`. Acotar al
  prefijo del corpus (y `s3:prefix` en ListBucket) porque la ingesta lee todo lo que el rol puede leer. (fuente:
  br/kb-permissions.html)
- **S3 Vectors:** `s3vectors:PutVectors`, `GetVectors`, `DeleteVectors`, `QueryVectors`, `GetIndex` sobre
  `arn:aws:s3vectors:<region>:<cuenta>:bucket/<bucket>/index/<índice>`. (fuente: br/kb-permissions.html)
- **Una política no se comparte entre roles** cuando se usa como rol de servicio. (fuente: br/kb-permissions.html)
- **Acciones de data source son privilegiadas:** `CreateDataSource`, `UpdateDataSource` y `StartIngestionJob` no
  pasan rol (no hay `iam:PassRole`). (fuente: br/kb-permissions.html)
- **Todo lo sincronizado es visible para quien tenga `bedrock:Retrieve`** sobre la KB. No subir al prefijo del corpus
  nada con datos de usuarios. (fuente: br/s3-data-source-connector.html)

## 4. Chunking, metadatos e ingesta

- **Estrategias:** default (~300 tokens, respeta frases), fixed-size (`max_tokens`, `overlap_percentage`),
  hierarchical (padre/hijo + `overlap_tokens`), semantic (`max_token`, `buffer_size`,
  `breakpoint_percentile_threshold`; cuesta un modelo extra) y none. (fuente: br/kb-chunking.html; nombres de
  campo del esquema 6.73.0)
- **No se cambia tras crear el data source.** Elegir ya: para un corpus de entradas cortas (p. ej. un diccionario),
  fixed-size ~300-500 tokens con 10-20 % de solape o "none" si cada archivo es una entrada. Los valores exactos
  son decisión del equipo (POR VERIFICAR con pruebas de recuperación). (fuente: br/s3-data-source-connector.html)
- **Hierarchical no recomendado con S3 Vectors** (metadatos de padre/hijo; con > 8 000 tokens se pasa el límite).
  (fuente: br/kb-chunking.html)
- **Con "none" no hay número de página** en citas ni filtro `x-amz-bedrock-kb-document-page-number`. (fuente:
  br/kb-chunking.html)
- **Metadatos:** `<archivo>.<ext>.metadata.json` junto al archivo, ≤ 10 KB. `includeForEmbedding: true` concatena
  `clave: valor` al chunk antes del embedding (sube la relevancia si la consulta nombra ese valor). Con S3
  Vectors: ≤ 1 KB y 35 claves propias por vector; si se excede, la ingesta lanza excepción. (fuente:
  br/s3-data-source-connector.html, br/knowledge-base-setup.html)
- **Sync incremental:** sin cambios se salta; cambio de contenido o metadatos reingiere; borrado elimina del índice.
  Cambiar solo `.metadata.json` actualiza sin re-embeber (salvo CSV o Lambda de transformación). Tras `COMPLETE` puede
  tardar unos minutos en verse. (fuente: br/kb-data-source-sync-ingest.html)
- **Bucket en la misma región que la KB;** solo buckets de uso general. (fuente: br/s3-data-source-connector.html)
- **`data_deletion_policy`:** `DELETE` (defecto) borra los vectores al borrar KB o data source; `RETAIN` los deja.
  (fuente: s3/s3-vectors-bedrock-kb.html)
- **Archivos dentro del límite de archivos y MB por archivo** que se rastrean. La guía remite a las cuotas de KB en
  la General Reference: 5 000 000 archivos y 100 GB por job, 50 MB por archivo de texto, 1 job a la vez por KB. (fuente:
  https://docs.aws.amazon.com/general/latest/gr/bedrock.html, 2026-12-22; br/s3-data-source-connector.html, br/quotas.html)
- **Managed Knowledge Base (alternativa recomendada por AWS).** Bedrock gestiona almacén, ingesta, embeddings y
  reranking con modelos propios "at no extra cost"; búsqueda híbrida y agéntica; 7 conectores; chunking por defecto o
  fixed-size. Si se trae embedding propio debe ser float32 de 1 024 dimensiones (Titan v2 encaja). La
  Customer-managed deja elegir y gestionar el vector store. Pasar de una a otra es decisión de arquitectura. La
  Managed cuesta 5,00 USD/GB-mes y 1,00 USD/1 000 Retrieve, y está en us-east-1 y us-west-2, entre otras (2026-12-22);
  recurso Terraform POR VERIFICAR. (fuente: https://aws.amazon.com/bedrock/pricing/, br/kb-managed-regions.html,
  br/kb-build-managed.html, br/s3-data-source-connector.html)

## 5. Consulta (Retrieve) y reranking

- **`numberOfResults`** por defecto 5; puede volver menos (tablas o hierarchical agrupan). (fuente: br/kb-test-config.html)
- **Filtros** `equals`, `notEquals`, `greaterThan(OrEquals)`, `lessThan(OrEquals)`, `in`, `notIn`, `listContains`;
  combinar con `andAll`/`orAll` (hasta 5). Con S3 Vectors no van `startsWith` ni `stringContains`. Útil para pedir
  solo la categoría que necesita cada llamada. (fuente: br/kb-test-config.html)
- **Filtro implícito** generado por un modelo Claude desde un esquema de metadatos (`implicitFilterConfiguration`).
  (fuente: br/kb-test-config.html)
- **Reranking** solo texto; mejora relevancia y deja pasar menos chunks al modelo (menos tokens). Modelos:
  `amazon.rerank-v1:0` (ap-northeast-1, ca-central-1, eu-central-1, us-west-2) y `cohere.rerank-v3-5:0` (también
  us-east-1). Cohere exige `aws-marketplace:ViewSubscriptions` y `Subscribe`. (fuente: br/rerank.html,
  br/rerank-supported.html, br/rerank-prereq.html)
- **Permisos de rerank en Retrieve:** el que llama necesita `bedrock:Retrieve`; el rol de servicio de la KB,
  `bedrock:Rerank` y `bedrock:InvokeModel` del reranker. En `RetrieveAndGenerate`, esos dos también los necesita quien
  llama. (fuente: br/rerank-prereq.html)

## 6. Modelos, IDs y cross-Region inference

- **Ciclo de vida:** Active → Legacy → EOL. Hay dos políticas. Modelos lanzados antes del 2026-09-07: Legacy ≥ 6
  meses y, tras ≥ 3 meses, acceso extendido público con precio que puede subir. Modelos lanzados desde el 2026-09-07:
  la model card trae "EOL no sooner than" y un Legacy de 6 meses o 45 días. En ambos, clientes nuevos no pueden
  adoptar un Legacy y los existentes pierden acceso tras 15 días sin uso. La migración no es automática. El estado
  puede variar por región: leer `modelLifecycle` con `GetFoundationModel` en la región de uso. (fuente:
  br/model-lifecycle.html, br/model-lifecycle-legacy.html, revalidadas 2026-11-27)
- **Claude Sonnet 4.5** (`anthropic.claude-sonnet-4-5-20250929-v1:0`): Legacy 2026-10-08, acceso extendido
  2027-01-08, EOL 2027-04-08 (regiones comerciales, incluida us-east-1). (fuente: br/model-lifecycle-legacy.html)
- **Claude Opus 4.5** (`anthropic.claude-opus-4-5-20251101-v1:0`): **Legacy desde 2026-11-23**, acceso extendido
  2027-02-23, EOL 2027-05-23 (regiones comerciales, incluida us-east-1). (fuente: br/model-lifecycle-legacy.html,
  leída 2026-11-27)
- **Reemplazos Active:** Claude Opus 5.5 (lanzado 2026-09-22, EOL no antes de 2027-09-22) y Sonnet 5.5 (2026-09-28,
  EOL no antes de 2027-09-28), ambos con Legacy de 6 meses, 1M de contexto y 128K de salida. En us-east-1 no hay
  inferencia in-region: solo `us.anthropic.claude-opus-5-5` / `us.anthropic.claude-sonnet-5-5` (destinos us-east-1,
  us-east-2, us-west-2) o `global.`. El ID base ya no lleva fecha ni `-v1:0` (`anthropic.claude-opus-5-5`), así que
  `foundation-model/anthropic.*` lo cubre. Opus 5.5 piensa siempre (adaptive thinking; effort por defecto medium);
  Sonnet 5.5, effort por defecto high. Elegir y medir costo es decisión del equipo. (fuente:
  br/model-card-anthropic-claude-opus-5-5.html, br/model-card-anthropic-claude-sonnet-5-5.html)
- **Opus 5.6 y Sonnet 5.6** (lanzados 2026-12-21, EOL no antes de 2027-12-21): `us.anthropic.claude-opus-5-6` y
  `us.anthropic.claude-sonnet-5-6`; burndown 10x; `temperature` 1.0 o `top_p` 0.99, o ninguno; admiten batch. Opus 5.6 exige retención
  `aws_review` (hasta 30 días) salvo ZDR: revisarlo si hay datos personales. (fuente:
  br/model-card-anthropic-claude-opus-5-6.html, br/model-card-anthropic-claude-sonnet-5-6.html, 2026-12-22)
- **Pedir aumento de cuota no sirve para modelos Legacy.** (fuente: br/quotas-runtime.html)
- **Geográfico vs global:** geográfico (`us.`) mantiene datos en la geografía; global ruta a cualquier región
  comercial y cuesta ≈ 10 % menos. Sin costo extra por enrutar; el precio es el de la región origen. CloudTrail
  registra en la región origen con `additionalEventData.inferenceRegion`. (fuente: br/cross-region-inference.html)
- **IAM de un profile geográfico:** `bedrock:InvokeModel` sobre `arn:aws:bedrock:<origen>:<cuenta>:inference-profile/
  us.<modelo>` y sobre `arn:aws:bedrock:<cada región destino>::foundation-model/<modelo>` con condición
  `bedrock:InferenceProfileArn`. (fuente: br/geographic-cross-region-inference.html)
- **SCP de regiones:** permitir las regiones destino o una excepción con `bedrock:InferenceProfileArn`. Para un
  profile `global.`, permitir `"aws:RequestedRegion": "unspecified"`. (fuente: br/geographic-cross-region-inference.html,
  br/cross-region-inference.html)
- **Profiles con selección limitada:** algunos in-region y el geográfico de Canadá pueden no recibir modelos nuevos.
  El `us.` no está en esa lista. (fuente: br/inference-profiles-limited-model-selection.html)

## 7. Converse vs InvokeModel

- **Converse** da una interfaz igual para todos los modelos, `system`, `inferenceConfig` (`maxTokens`, `temperature`,
  `topP`, `stopSequences`), `additionalModelRequestFields`, `toolConfig`, `guardrailConfig`, `cachePoint`,
  `requestMetadata` (etiquetas que salen en el log) y `serviceTier` (`reserved`, `priority`, `default`, `flex`).
  Ojo: la model card de Opus 5.5 y Sonnet 5.5 solo marca Standard (ni Priority ni Flex ni Batch). (fuente:
  br/conversation-inference.html, model cards de Opus 5.5 y Sonnet 5.5)
- **Permisos:** Converse = `bedrock:InvokeModel`; ConverseStream = `bedrock:InvokeModelWithResponseStream`. (fuente:
  br/conversation-inference.html)
- **Salida estructurada** de un juez (JSON con una puntuación por criterio): usar structured outputs y validar
  con esquema; en Opus y Sonnet 5.5 y 5.6 no se puede forzar una tool (`tool_choice` solo `auto` o `none`). Revisar
  `stopReason` (`max_tokens` = respuesta cortada). (fuente: br/conversation-inference.html, br/batch-inference.html,
  br/model-card-anthropic-claude-opus-5-5.html, 2026-12-22)
- **El campo `name` de un documento admite prompt injection;** usar nombres neutros. La entrada del usuario también
  es no confiable. (fuente: br/conversation-inference.html)

## 8. Cuotas, throttling y reintentos

- **bedrock-runtime:** TPM por modelo y región (entrada + salida juntas), separado para on-demand y cross-region;
  RPM solo en algunos modelos; "Cross-Model Max Tokens Per Day" por cuenta. Compartidas entre InvokeModel, Converse,
  Responses y Chat Completions. `bedrock-runtime` y `bedrock-mantle` llevan cuotas separadas. (fuente:
  br/quotas-runtime.html, br/quotas.html)
- **Valores por defecto de TPM/RPM:** no hay una cifra fija que copiar: AWS puede asignar a la cuenta menos que el
  default según región, antigüedad o historial. Leer el valor aplicado en Service Quotas (Amazon Bedrock) de la
  cuenta antes de fijar la concurrencia de quien llama. (fuente: br/quotas.html)
- **Burndown de salida:** 1 token de salida consume 5 de cuota en Claude ≤ 4.7 (Opus 4.5, Sonnet 4.5), 10 en Opus y
  Sonnet 5, 5.5 y 5.6, 15 en Claude 4.8 (5.5 y 5.6, según su model card, 2026-12-22). Al empezar se descuenta `entrada + max_tokens`; al final, `InputTokenCount + CacheWriteInputTokenCount +
  OutputTokenCount × burndown`. Las lecturas de caché no cuentan. Solo se factura lo usado. (fuente:
  br/quotas-token-burndown.html)
- **Embeddings se limitan por RPM**, no TPM: la duración de la ingesta de un corpus depende de la RPM de Titan v2.
  (fuente: br/titan-embedding-models.html)
- **429** = no admitido (ThrottlingException o ModelNotReady); **503/529** = capacidad. Backoff exponencial con jitter,
  respetar `Retry-After`, presupuesto acotado (p. ej. 6 intentos: boto3 `Config(retries={"total_max_attempts": 6,
  "mode": "standard"})`). Timeouts de lectura más largos que la inferencia válida. (fuente:
  br/scaling-throughput-best-practices.html)
- **Concurrencia acotada y colas:** concurrencia reservada en la Lambda que llama al agente y una cola SQS delante.
  (fuente: br/scaling-throughput-best-practices.html)
- **`max_tokens` justo:** sobredimensionarlo reserva cuota al inicio de cada petición y baja la concurrencia real.
  Medirlo con `OutputTokenCount` en CloudWatch. (fuente: br/scaling-throughput-best-practices.html,
  br/quotas-token-burndown.html)
- **Subir tráfico por escalones** y validar cada modelo y región. (fuente: br/scaling-throughput-best-practices.html)
- Aumento de cuota: pedir "Cross-Region InvokeModel tokens per minute for <modelo>"; se prioriza a quien ya consume
  su cuota. (fuente: br/quotas-runtime.html)

## 9. Prompt caching

- **Claude usa caché explícito:** sin controles no se cachea. `cachePoint` en Converse, `cache_control` en InvokeModel,
  o caché automático con un `cache_control` de nivel superior (Haiku 4.5, Sonnet 4.6, Opus 4.7, 4.8, 5 y 5.5, Sonnet
  5 y 5.5, Haiku 5.5; **no listado para Opus 4.5**, que da `ValidationException`). (fuente: br/prompt-caching.html,
  revalidada 2026-11-27)
- **Mínimo por checkpoint:** Opus 4.5, 4.6, 4.7 y Haiku 4.5: 4 096 tokens; Sonnet 4.6, Sonnet 5 y Opus 4.8: 1 024;
  Opus 5, Opus 5.5, Sonnet 5.5 y Haiku 5.5: 512. El mínimo es acumulado sobre todo el prefijo. Máximo 4 checkpoints;
  TTL 5 min (se renueva con cada acierto) o 1 h (`"ttl": "1h"`); el de 1 h va antes que los de 5 min.
  (fuente: br/prompt-caching.html)
- **El acierto no está garantizado:** la entrada vive en el servidor que la escribió; con cross-region pueden subir
  las escrituras. Revisar los campos de uso en cada respuesta. (fuente: br/prompt-caching.html)
- **Orden y estabilidad:** `tools → system → messages`; cambiar algo anterior invalida lo posterior. Poner la rúbrica
  y los extractos del corpus antes de la entrada variable del usuario. Si varias llamadas con el mismo prefijo corren
  en pocos minutos, el TTL de 5 min encaja. (fuente: br/prompt-caching.html)
- **Medir:** `cacheReadInputTokens`, `cacheWriteInputTokens`; total = `inputTokens` + ambos. Las escrituras cuestan
  más que la entrada normal; las lecturas menos (tarifas por modelo: POR VERIFICAR en la página de precios). Las
  lecturas de caché no descuentan cuota (`CacheReadInputTokenCount` queda fuera del cálculo). (fuente:
  br/prompt-caching.html, br/quotas-token-burndown.html)
- **No disponible en batch inference.** (fuente: br/prompt-caching.html)

## 10. Batch inference

- Asíncrono: JSONL en S3, salida en S3; formato InvokeModel o Converse. Con Converse no admite tool calling (usar
  InvokeModel nativo). Eventos de estado por EventBridge. Uso típico: reprocesar un histórico (p. ej. si cambia una
  rúbrica), no para peticiones en vivo. (fuente: br/batch-inference.html)
- **Disponibilidad por modelo:** Opus 5.5 y Sonnet 5.5 no admiten batch; Opus 5.6 y Sonnet 5.6 sí. Con los 5.5, el
  reprocesado masivo va on-demand con concurrencia baja. (fuente: model cards de Opus y Sonnet 5.5 y 5.6, 2026-12-22)
- **Descuento y cuotas de batch** por modelo: POR VERIFICAR en la página de precios.

## 11. Guardrails

- Filtros: contenido (incluye **Prompt Attack**), temas denegados, palabras, información sensible (PII, regex),
  contextual grounding y Automated Reasoning. Se aplican con `guardrailConfig` en Converse o con `ApplyGuardrail`
  sin modelo; se puede evaluar solo una parte del prompt con etiquetas. Versionado de guardrails. (fuente:
  br/guardrails.html)
- Aplicación típica: un guardrail de Prompt Attack sobre el bloque de entrada del usuario ayuda contra intentos de
  manipular a un modelo juez; PII en la salida protege los informes generados. Costo: POR VERIFICAR. Terraform:
  `aws_bedrock_guardrail` y `aws_bedrock_guardrail_version` (esquema 6.73.0).

## 12. Logging de invocaciones

- **Apagado por defecto;** se configura por cuenta y región; destinos en la misma cuenta y región. Registra
  Converse, ConverseStream, InvokeModel e InvokeModelWithResponseStream de `bedrock-runtime`. Cuerpos > 100 KB y
  binarios solo a S3. (fuente: br/model-invocation-logging.html)
- **S3:** política de bucket para `bedrock.amazonaws.com` con `aws:SourceAccount` y `aws:SourceArn`, prefijo
  `AWSLogs/<cuenta>/BedrockModelInvocationLogs/*`, ACL desactivadas; con SSE-KMS, `kms:GenerateDataKey` al servicio.
  **CloudWatch:** rol con trust a `bedrock.amazonaws.com` y `logs:CreateLogStream`/`PutLogEvents` sobre el stream
  `aws/bedrock/modelinvocations`. (fuente: br/model-invocation-logging.html)
- **Privacidad:** el log incluye el prompt completo (entrada de usuarios, nombres si los hay). Cifrar con una CMK y
  fijar retención. `identity.arn` y `requestMetadata` permiten sumar tokens por tarea u organización.
  Terraform: `aws_bedrock_model_invocation_logging_configuration`. (fuente: br/model-invocation-logging.html)

## 13. Titan Text Embeddings V2

- ID `amazon.titan-embed-text-v2:0`; hasta 8 192 tokens o 50 000 caracteres; 1 024/512/256 dimensiones; optimizado
  para inglés con español entre los idiomas multilingües (las consultas entre idiomas distintos rinden peor: corpus y
  consultas en el mismo idioma). Segmentar por párrafos o secciones. (fuente: br/titan-embedding-models.html)
