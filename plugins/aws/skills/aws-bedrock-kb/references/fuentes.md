# Fuentes leídas

Leídas completas el 2026-11-20 y 2026-11-21 (versión `.md` de docs.aws.amazon.com). Ninguna página contenía
instrucciones dirigidas a un agente. Las páginas del registry de Terraform devolvieron solo el título (se renderizan
con JavaScript); en su lugar se leyó el esquema del proveedor AWS 6.73.0 con `terraform providers schema -json`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors.html | Working with S3 Vectors and vector buckets | Conceptos, consistencia, latencia, metadatos, BPA, espacio `s3vectors` | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-limitations.html | Limitations and restrictions | Todos los límites numéricos | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-bedrock-kb.html | Using S3 Vectors with Amazon Bedrock Knowledge Bases | Solo semántica, 1 KB/35 claves, float32, un store por KB, deletion policy | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-data-encryption.html | Data protection and encryption in S3 Vectors | SSE-S3/KMS inmutable, principal indexing.s3vectors, política de clave | 2026-11-21 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.html | Prerequisites for using a vector store you created | Pestaña S3 Vectors: dimensiones, claves no filtrables, indexArn vs indexName | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/kb-permissions.html | Create a service role for Knowledge Bases | Trust con SourceArn, S3 con ResourceAccount, KMS ViaService, 5 acciones s3vectors | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html | How content chunking works | Estrategias, ~300 tokens, hierarchical vs S3 Vectors, contexto de tablas 10 000 car. | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/s3-data-source-connector.html | Connect to Amazon S3 for your knowledge base | .metadata.json 10 KB, includeForEmbedding, chunking inmutable, visibilidad por Retrieve | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/kb-data-source-sync-ingest.html | Sync your data with your knowledge base | StartIngestionJob, sync incremental, optimización de metadatos | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/kb-test-config.html | Configure and customize queries | numberOfResults 5, search type, filtros y su soporte en S3 Vectors, filtro implícito | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/rerank.html | Improve relevance with a reranker model | Qué hace el reranking y cómo se usa con Retrieve | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-supported.html | Supported Regions and models for reranking | IDs y regiones de rerankers | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-prereq.html | Permissions for reranking | bedrock:Rerank, InvokeModel, marketplace para Cohere | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/cross-region-inference.html | Cross-Region inference | Geográfico vs global, costo, CloudTrail | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/geographic-cross-region-inference.html | Geographic cross-Region inference | IAM profile + modelo en destinos, InferenceProfileArn, SCP | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html | Inference using Converse API | Campos, permisos, requestMetadata, serviceTier, prompt injection en `name` | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html | Prompt caching | Mínimos por modelo, 4 checkpoints, TTL, orden, métricas, no en batch | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/batch-inference.html | Process multiple prompts with batch inference | Formato, límites de tool calling, cuándo usarlo | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html | Monitor model invocation | Destinos, políticas, 100 KB, formato del log, privacidad | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/scaling-throughput-best-practices.html | Scaling and throughput best practices | 429/503/529, reintentos, max_tokens, ramp-up | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/quotas-runtime.html | Quotas for the bedrock-runtime endpoint | Tipos de cuota, burndown, aumentos, Legacy sin aumentos | 2026-11-21 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html | Amazon Titan Text Embeddings models | Límites de Titan v2, idiomas, RPM | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle.html | Model lifecycle | Estados, periodos Legacy, 15 días de inactividad | 2026-11-21 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-lifecycle-legacy.html | Model lifecycle (Legacy) | Sonnet 4.5 Legacy 2026-10-08 / EOL 2027-04-08 | 2026-11-21 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/encryption-kb.html | Encryption of knowledge base resources | KMS de ingesta, data source, retrieval | 2026-11-21 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html | Amazon Bedrock Guardrails | Tipos de filtro, ApplyGuardrail, etiquetado parcial | 2026-11-21 |
| registry.terraform.io (s3vectors_index, bedrockagent_knowledge_base, bedrockagent_data_source) | Terraform Registry | Sin contenido legible; reemplazado por el esquema 6.73.0 | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-opus-5-5.html | Claude Opus 5.5 | Active, EOL no antes de 2027-09-22, Legacy 6 meses, IDs `us.`/`global.`, sin in-region en us-east-1, caché 512, solo tier Standard | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5-5.html | Claude Sonnet 5.5 | Active, EOL no antes de 2027-09-28, IDs, caché 512, solo tier Standard | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards.html | Models at a glance | Lista de Claude disponibles | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/quotas.html | Quotas for Amazon Bedrock | Defaults según cuenta, Service Quotas, embeddings por RPM, cuotas separadas runtime/mantle | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/quotas-token-burndown.html | How tokens are counted | Burndown 5x/10x/15x, reserva de max_tokens, caché fuera de la cuota | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/kb-build-managed.html | Build a managed knowledge base | Managed vs Customer-managed, embedding propio float32 1024 | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-limited-model-selection.html | Inference profiles with limited model selection | Lista de profiles limitados (no incluye `us.`) | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-opus-5-6.html | Model card: Claude Opus 5.6 | ID `us.`, EOL, burndown 10x, `temperature`, batch, retención `aws_review` | 2026-12-22 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5-6.html | Model card: Claude Sonnet 5.6 | ID `us.`, EOL, burndown 10x, `temperature`, batch | 2026-12-22 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-prereq.html | Prerequisites for reranking | Quién necesita `bedrock:Rerank` e `InvokeModel` | 2026-12-22 |
| https://docs.aws.amazon.com/general/latest/gr/bedrock.html | Amazon Bedrock endpoints and quotas | Cuotas de ingesta de KB: archivos, GB y tamaño por archivo | 2026-12-22 |
| https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-regions.html | Managed KB regions | us-east-1 y us-west-2, entre otras | 2026-12-22 |
| https://aws.amazon.com/bedrock/pricing/ | Amazon Bedrock pricing | Rerank, Guardrails y Managed KB; los precios por token no se leyeron | 2026-12-22 |
| https://aws.amazon.com/s3/pricing/ | Amazon S3 pricing | S3 Vectors: almacenamiento, PUT y consultas | 2026-12-22 |

Revisión (2026-11-21): se releyeron s3-vectors-limitations, s3-vectors-bedrock-kb, s3-vectors-data-encryption,
knowledge-base-setup, s3-data-source-connector, titan-embedding-models, cross-region-inference,
model-lifecycle-legacy, prompt-caching y rerank-supported. Se corrigió la tabla de mínimos de caché (Sonnet 5 es
1 024, no 512). Esquema 6.73.0 vuelto a sacar: `metadata_configuration.non_filterable_metadata_keys`,
`embedding_model_configuration.bedrock_embedding_model_configuration.dimensions`, `data_deletion_policy` y
`vector_ingestion_configuration.chunking_configuration` existen con esos nombres. Ninguna página contenía
instrucciones para un agente.

Refinamiento (2026-11-27): se releyeron model-lifecycle y model-lifecycle-legacy (nuevo: **Opus 4.5 Legacy desde
2026-11-23**, EOL 2027-05-23; política nueva para modelos lanzados desde 2026-09-07), prompt-caching (tabla
confirmada; caché automático no incluye Opus 4.5), s3-vectors-limitations (sin cambios), s3-vectors-bedrock-kb (solo
semántica, 1 KB/35 claves), kb-permissions (5 acciones, `ArnLike aws:SourceArn`), s3-data-source-connector (remite las
cuotas de archivos a la General Reference) y cross-region-inference (≈ 10 % global; SCP con
`aws:RequestedRegion = unspecified`). Ninguna página contenía instrucciones para un agente. Los precios no se repiten aquí.

Pendientes (no leídas): precios por token de Claude y Titan (tabla en JavaScript) y kb-managed-quotas.
