# Fuentes leídas

Todas leídas completas el 2026-11-20. Ninguna página contenía instrucciones dirigidas a un agente.

Revalidadas el 2026-11-21 (en versión `.md`): bedrock-agentcore-limits, pricing,
runtime-security-best-practices, runtime-service-contract, runtime-http-protocol-contract, runtime-lifecycle-settings,
runtime-sessions, ecr/LifecyclePolicies y el recurso del registry (6.73.0, última versión publicada el 2026-11-11).

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-service-contract.html | Understand the AgentCore Runtime service contract | Protocolos, puertos por omisión, puertos reservados | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html | HTTP protocol contract | arm64, 0.0.0.0:8080, /invocations, /ping, HealthyBusy, códigos de error | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-sessions.html | Use isolated sessions for agents | microVM por sesión, estados, ID ≥ 33, pinning, context keys, 409 | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-long-run.html | Handle asynchronous and long running agents | add_async_task, HealthyBusy, no bloquear /ping, corte a 15 min | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-lifecycle-settings.html | Configure AgentCore lifecycle settings | idleRuntimeSessionTimeout, maxLifetime, rangos y patrones | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html | microVMs (cómo funciona) | Versiones, endpoints, V1/V2, recursos y facturación V2, auth de entrada | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/bedrock-agentcore-limits.html | Quotas for Amazon Bedrock AgentCore | Cuotas de Runtime (sesiones, 15 min, 100 MB, TPS, imagen, env 4 KB) | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-vpc.html | Configure AgentCore Runtime and tools for VPC | ENIs, NAT, endpoints ECR/S3/logs, AZ soportadas | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html | IAM Permissions for AgentCore Runtime | Política del rol de ejecución y trust policy de referencia | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-security-best-practices.html | Security best practices for AgentCore Runtime | MMDSv2, mínimo privilegio, confused deputy, validación de entrada, red | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agent-runtime-versioning.html | AgentCore Runtime versioning and endpoints | Versiones inmutables, DEFAULT, endpoints propios | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-invoke-agent.html | Invoke an AgentCore Runtime agent | invoke_agent_runtime, lectura de la respuesta, errores, reintentos | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-configure.html | Add observability to your AgentCore resources | Transaction Search, ADOT ≥ 0.18.0, log group del agente, OTEL_* | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/getting-started-custom.html | Get started without the AgentCore CLI | Dockerfile arm64, buildx, push a ECR, create_agent_runtime, StopRuntimeSession | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-troubleshooting.html | Troubleshoot AgentCore Runtime | MMDSv2, 424, exec format, 15 min, spans desde Lambda, USER numérico | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-v2-optimize.html | Optimize your agent for AgentCore Runtime V2 | Snapshot, warmup, aleatoriedad, credenciales y Chromium en V2 | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/using-any-agent-framework.html | Use any agent framework | Ejemplo LangGraph con BedrockAgentCoreApp | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/security-credentials-management.html | Understanding Credentials Management | MMDS expone credenciales del rol; privilegio ≤ invocador | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html | Preventing image tags from being overwritten | IMMUTABLE, exclusiones, escaneo a nivel de registro | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-scanning.html | Scan images for software vulnerabilities | Basic vs enhanced, frecuencias, DescribeImageScanFindings | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html | Automate the cleanup of images by using lifecycle policies | Evaluación de reglas, 24 h, vista previa | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonECR/latest/userguide/encryption-at-rest.html | Encryption at rest | KMS fijo al crear, grants, RetireGrant, costo | 2026-11-20 |
| https://aws.amazon.com/bedrock/agentcore/pricing/ | Amazon Bedrock AgentCore pricing | Tarifas V1/V2, facturación por segundo, CPU en I/O no se cobra | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/bedrockagentcore_agent_runtime | aws_bedrockagentcore_agent_runtime | Argumentos (sin metadata_configuration), atributos, timeouts 30m, import | 2026-11-20 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-configure-invocation.html | Configure your agent's serving port and invocation path | protocolConfiguration.port (8000-12000) y .path | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/ecr_repository | aws_ecr_repository | Mutabilidad con exclusión, scan_on_push, encryption_configuration, force_delete | 2026-11-20 |

Refinamiento del 2026-11-27: revalidadas runtime-security-best-practices, runtime-troubleshooting,
bedrock-agentcore-limits, runtime-lifecycle-settings, observability-configure y pricing (cifras sin cambios; nuevos:
mínimo de 128 MB, base comprometida de V2, spans en el log group del agente, servidor de plataforma en localhost,
permisos de ejecutar comandos, disco de build en V2). Ninguna página contenía instrucciones dirigidas a un agente.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/bedrock-agentcore-control/latest/APIReference/API_UpdateAgentRuntime.html | UpdateAgentRuntime | `metadataConfiguration.requireMMDSV2`; `agentRuntimeArtifact` y `roleArn` obligatorios; sin semántica de campos omitidos | 2026-11-27 |
| https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-runtime.html | AWS::BedrockAgentCore::Runtime | Sin propiedad de MMDS (tampoco `awscc`) | 2026-11-27 |
| https://registry.terraform.io/providers/hashicorp/aws/6.74.0/docs/resources/bedrockagentcore_agent_runtime | aws_bedrockagentcore_agent_runtime (6.74.0, última, 2026-11-23) | Sigue sin `metadata_configuration`; `platform_version`, `filesystem_configuration`, `request_header_configuration`; `protocol_configuration` solo `server_protocol` | 2026-11-27 |
| https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html | HTTP protocol contract | Todo 4xx/5xx del contenedor llega como 424 `RuntimeClientError` | 2026-12-22 |
| https://aws.amazon.com/bedrock/agentcore/pricing/ | Amazon Bedrock AgentCore pricing | Ya no publica V1; V2 arm y x86, consumo y base comprometida | 2026-12-22 |

Nota: las páginas del registry se leyeron por su API (`/v2/provider-docs/<id>`), porque la página HTML se arma con
JavaScript y no devuelve contenido.
