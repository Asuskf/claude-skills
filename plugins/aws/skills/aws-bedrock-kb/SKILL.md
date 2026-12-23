---
name: aws-bedrock-kb
description: Especialista en Amazon Bedrock y en Knowledge Bases sobre S3 Vectors. Úsala al revisar, cambiar o depurar una KB, su data source, el índice de S3 Vectors, el rol de la KB o los permisos Bedrock de un agente en Terraform; al elegir modelo, ID e inference profile para un LLM juez o evaluador; o al planear cuotas, caché y costo de tokens. Se dispara con frases como "revisa la knowledge base", "la ingesta falla", "metadata too large", "AMAZON_BEDROCK_TEXT", "sincroniza la KB", "StartIngestionJob", "Retrieve no devuelve nada", "chunking de la KB", "reranking", "¿qué modelo uso para el juez?", "modelo Legacy", "Opus 5.5", "inference profile us. o global.", "AccessDenied en InvokeModel", "ThrottlingException de Bedrock", "cuota de tokens", "burndown", "prompt caching", "Converse o InvokeModel", "batch inference", "Guardrails", "logging de invocaciones", "Managed Knowledge Base", "Titan v2 1024", "cuánto cuesta Bedrock".
---

# Bedrock, Knowledge Base y S3 Vectors

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-bedrock-kb.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

- [references/practicas.md](references/practicas.md): léela al aplicar una práctica o si necesitas el detalle (política
  de clave, IAM de un profile, tabla de caché por modelo, formato del log).
- [references/fuentes.md](references/fuentes.md): páginas leídas y fecha. Leído 2026-11-20/21; revalidado 2026-11-27.
- Vecinas: runtime y rol del agente en `aws-bedrock-agentcore`; convenciones de trust y KMS en `aws-iam-kms-secrets`;
  bucket del corpus en `aws-s3`; despachador y concurrencia en `aws-lambda` y `aws-sqs-pipes`; alarmas y costo en
  `aws-observabilidad-costos`.
- Por qué S3 Vectors: es el almacén vectorial más barato para un corpus chico y de consulta poco frecuente.

## Buenas prácticas
**Índice y KB**
- Crear el índice con `non_filterable_metadata_keys = ["AMAZON_BEDROCK_TEXT", "AMAZON_BEDROCK_METADATA"]`. Bedrock
  guarda ahí el texto del chunk; si queda filtrable choca con el límite de metadatos filtrables.
  (fuente: bedrock/latest/userguide/knowledge-base-setup.html, kb-chunking.html)
- Dimensión del índice = dimensión del modelo (Titan v2: 1 024, 512 o 256). Fijarla también en la KB con
  `bedrock_embedding_model_configuration.dimensions`. (fuente: knowledge-base-setup.html)
- Solo float32: S3 Vectors no admite embeddings binarios. (fuente: AmazonS3/latest/userguide/s3-vectors-bedrock-kb.html)
- Un vector store por KB, para que la sincronización no se mezcle. (fuente: s3-vectors-bedrock-kb.html)
- El cifrado del vector bucket y del índice **no se cambia después**: decidir SSE-KMS antes del primer apply.
  Con CMK, la política de clave debe permitir `kms:Decrypt` a `indexing.s3vectors.amazonaws.com`.
  (fuente: AmazonS3/latest/userguide/s3-vectors-data-encryption.html)
- AWS recomienda ahora la **Managed Knowledge Base** (Bedrock gestiona almacén, embeddings y reranking). Cambiar a
  ella es decisión de arquitectura, no cambio directo. Detalle en practicas.md §4. (fuente: kb-build-managed.html)

**Chunking e ingesta**
- Fijar el chunking explícito: **no se puede cambiar** tras crear el data source. Default ≈ 300 tokens; fixed-size o
  semantic. Evitar hierarchical con S3 Vectors (metadatos > límite sobre ~8 000 tokens). (fuente: kb-chunking.html,
  s3-data-source-connector.html)
- Metadatos por documento en `<archivo>.metadata.json`, mismo prefijo, ≤ 10 KB; con S3 Vectors ≤ 1 KB y 35 claves de
  metadatos propios por vector. Útil: claves por las que se filtra (p. ej. `categoria`). (fuente:
  s3-data-source-connector.html, s3-vectors-bedrock-kb.html)
- Terraform no ingesta: tras subir o cambiar documentos hay que llamar `StartIngestionJob` y esperar `COMPLETE`.
  La sync es incremental. (fuente: kb-data-source-sync-ingest.html)

**Rol de la KB (mínimo privilegio)**
- Trust con `aws:SourceAccount` **y** `ArnLike aws:SourceArn` (`arn:aws:bedrock:<region>:<cuenta>:knowledge-base/*`,
  luego el ID).
- S3 limitado al prefijo del corpus y con `aws:ResourceAccount`; KMS con `kms:ViaService = s3.<region>.amazonaws.com`.
- S3 Vectors: solo `PutVectors`, `GetVectors`, `DeleteVectors`, `QueryVectors`, `GetIndex` sobre el ARN del índice.
- Quien gestiona data sources puede ingerir todo lo que el rol lee: tratar esas acciones como privilegiadas.
  (fuente: kb-permissions.html, revalidada 2026-11-27)

**Consulta**
- `Retrieve` devuelve 5 resultados por defecto (`numberOfResults`). Con S3 Vectors solo hay búsqueda semántica (no
  híbrida) y no hay filtros `startsWith`/`stringContains`. (fuente: kb-test-config.html, s3-vectors-bedrock-kb.html)
- Reranking: `cohere.rerank-v3-5:0` (us-east-1 sí) o `amazon.rerank-v1:0` (no en us-east-1). Quien llama
  a `Retrieve` solo necesita `bedrock:Retrieve`; `bedrock:Rerank` y `bedrock:InvokeModel` van en el rol de servicio de
  la KB. Con `RetrieveAndGenerate`, quien llama también necesita esos dos. (fuente: rerank-supported.html,
  rerank-prereq.html)

**Modelos e inferencia**
- Usar solo modelos **Active**: en Legacy las cuentas nuevas no pueden adoptarlos y las existentes pierden acceso tras
  15 días sin uso. Comprobar con `GetFoundationModel` → `modelLifecycle` en la región. (fuente:
  model-lifecycle-legacy.html, model-lifecycle.html)
- Activos a 2026-11-27: Claude Opus 5.5 y Sonnet 5.5 (EOL no antes de 2027-09-22 y 2027-09-28; Legacy de 6 meses).
  En us-east-1 **solo** por profile: `us.anthropic.claude-opus-5-5`, `us.anthropic.claude-sonnet-5-5` o `global.`.
  Desde el 2026-12-21 también Opus 5.6 y Sonnet 5.6 (`us.anthropic.claude-opus-5-6`, `us.anthropic.claude-sonnet-5-6`;
  EOL no antes de 2027-12-21; `temperature` 1.0 o `top_p` 0.99, o ninguno). Opus 5.6 exige retención `aws_review` (hasta 30 días) salvo ZDR:
  revisarlo si hay datos personales. Opus 4.5 y Sonnet 4.5 ya están en Legacy. (fuente:
  model-card-anthropic-claude-{opus,sonnet}-5-5.html, model-card-anthropic-claude-{opus,sonnet}-5-6.html,
  model-lifecycle-legacy.html)
- Con un profile `us.` el IAM necesita el `inference-profile` en la región origen y el `foundation-model` en **todas**
  las regiones destino; acotar con `bedrock:InferenceProfileArn`. Un SCP debe permitir los destinos; con `global.`,
  `aws:RequestedRegion = "unspecified"`. (fuente: geographic-cross-region-inference.html, cross-region-inference.html)
- Preferir **Converse** (interfaz única, `cachePoint`, `guardrailConfig`, `requestMetadata`). Converse pide
  `bedrock:InvokeModel`; ConverseStream pide `InvokeModelWithResponseStream`. (fuente: conversation-inference.html)
- Prompt caching: lo estable (rúbrica, extractos del corpus) antes de la entrada variable del usuario. Mínimo por
  checkpoint según modelo: 4 096 en Opus 4.5, 512 en Opus 5.5 y Sonnet 5.5. Máx. 4 checkpoints, TTL 5 min o 1 h, orden
  `tools → system → messages`. Las lecturas de caché no descuentan cuota. (fuente: prompt-caching.html,
  quotas-token-burndown.html)
- Cuota: al empezar se reserva `entrada + max_tokens`; al final cuenta la salida por su burndown (5x en Claude ≤ 4.7,
  10x en Opus y Sonnet 5.5 y 5.6). `max_tokens` justo y reintentos con backoff, jitter y tope (boto3 `mode=standard`,
  `total_max_attempts`). (fuente: quotas-token-burndown.html, scaling-throughput-best-practices.html)
- Batch inference para reevaluaciones masivas: no admite prompt caching. Opus 5.5 y Sonnet 5.5 no admiten
  batch; Opus 5.6 y Sonnet 5.6 sí (2026-12-22). (fuente: batch-inference.html, prompt-caching.html, model cards)
- Activar logging de invocaciones (apagado por defecto) a CloudWatch y/o S3 cifrado, con `requestMetadata`
  (ids de trabajo o de cliente) para atribuir costo. Ojo: guarda prompts con datos de usuarios. (fuente:
  model-invocation-logging.html)

## Cuotas, límites y costos
| Qué | Valor | Fuente |
|---|---|---|
| Vectores por índice / índices por bucket | 2 000 M / 10 000 | s3-vectors-limitations |
| Dimensión | 1 a 4 096 | s3-vectors-limitations |
| Metadatos filtrables por vector | 2 KB (CLASSIC) / 40 KB (ENHANCED) | s3-vectors-limitations |
| Claves no filtrables por índice | 10 | s3-vectors-limitations |
| Metadatos totales / claves por vector (sin KB) | 40 KB CLASSIC, 100 KB ENHANCED / 50 | s3-vectors-limitations |
| Metadatos propios por vector con KB | 1 KB, 35 claves | s3-vectors-bedrock-kb |
| Archivo `.metadata.json` | 10 KB | s3-data-source-connector |
| Tamaño y número de archivos por ingesta | 5 000 000 archivos y 100 GB por job; 50 MB por archivo de texto; 1 job a la vez por KB (2026-12-22) | https://docs.aws.amazon.com/general/latest/gr/bedrock.html |
| Titan v2 | 8 192 tokens o 50 000 caracteres; cuota por RPM | titan-embedding-models |
| Contexto de tablas/figuras | solo si ≤ 10 000 caracteres | kb-chunking |
| Cuotas bedrock-runtime | TPM por modelo (entrada+salida), RPM en algunos, tokens/día por cuenta | quotas-runtime |
| TPM/RPM por defecto | Sin cifra fija: dependen de la cuenta; leerlos en Service Quotas | quotas |
| Burndown de salida | 5x Claude ≤ 4.7 (Opus/Sonnet 4.5); 10x Opus y Sonnet 5.5 y 5.6 | quotas-token-burndown, model cards |
| Global CRIS | ≈ 10 % más barato que geográfico | cross-region-inference |
| S3 Vectors | 0,06 USD/GB-mes; PUT 0,20 USD/GB; 2,50 USD/millón de consultas más datos procesados (2026-12-22) | https://aws.amazon.com/s3/pricing/ |
| Rerank y Guardrails | Cohere Rerank 2,00 USD/1 000 consultas; Guardrails 0,15 (contenido, temas) y 0,10 (PII) por 1 000 unidades (2026-12-22) | https://aws.amazon.com/bedrock/pricing/ |
| Managed Knowledge Base | 5,00 USD/GB-mes y 1,00 USD/1 000 Retrieve (2026-12-22) | https://aws.amazon.com/bedrock/pricing/ |
| Precios por token de Claude y Titan | **POR VERIFICAR** en la página de precios de Bedrock | — |

## Antipatrones y errores frecuentes
- Índice sin claves no filtrables → la ingesta falla por tamaño. En su lugar: declararlas al crear el índice.
- Dejar chunking o cifrado "para después" → obliga a recrear y reingerir. En su lugar: fijarlos antes del primer apply.
- `s3vectors:*` o `Resource = "*"` en el rol de la KB. En su lugar: 5 acciones sobre el ARN del índice.
- Creer que `terraform apply` deja la KB lista. En su lugar: `StartIngestionJob` y esperar `COMPLETE`.
- Pedir `hybrid` con S3 Vectors: no está soportado. En su lugar: semántica + filtros de metadatos o reranking.
- Fijar un modelo y olvidarlo hasta que pase a Legacy. En su lugar: revisar `modelLifecycle` en cada release.
- Reintentos sin tope en 429/503. En su lugar: backoff con jitter y presupuesto de intentos.
- `max_tokens` enorme "por si acaso": reserva cuota. En su lugar: ajustarlo al tamaño real de la respuesta esperada.
- Prompt variable delante del bloque estable: anula el caché. En su lugar: estable primero y `cachePoint` después.

## Checklist de revisión
- [ ] `aws_s3vectors_index` tiene `AMAZON_BEDROCK_TEXT` y `AMAZON_BEDROCK_METADATA` en `non_filterable_metadata_keys`.
- [ ] `dimension` del índice = `dimensions` de la KB = dimensión del modelo de embeddings (Titan v2: 1 024).
- [ ] Vector bucket con `encryption_configuration` decidido; si es KMS, la política de clave permite `indexing.s3vectors`.
- [ ] Data source con `vector_ingestion_configuration` y `data_deletion_policy` explícitos.
- [ ] Trust del rol de la KB con `aws:SourceArn`; S3 sobre el prefijo del corpus; S3 Vectors con 5 acciones sobre el índice.
- [ ] Cada variable de ID de modelo apunta a un modelo Active (`aws bedrock get-foundation-model` en la región).
- [ ] IAM del agente con el profile y el modelo en cada región destino, con `bedrock:InferenceProfileArn`.
- [ ] `Retrieve` del agente acotado al ARN de la KB.
- [ ] `aws_bedrock_model_invocation_logging_configuration` y alarma de `InvocationThrottles` definidos.
- [ ] El script de despliegue del corpus llama `StartIngestionJob` y espera `COMPLETE`.

## Qué no se prueba en un emulador
Inferencia, embeddings, `Retrieve`, ingesta real, Converse, caching y cuotas: solo en AWS. Prueba mínima: subir 3-5
documentos al prefijo, `StartIngestionJob`, `GetIngestionJob` hasta `COMPLETE`, `Retrieve` con un término conocido y
revisar `statistics` de la ingesta.
