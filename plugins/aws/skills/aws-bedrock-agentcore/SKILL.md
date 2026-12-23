---
name: aws-bedrock-agentcore
description: Especialista en Amazon Bedrock AgentCore Runtime y Amazon ECR. Úsala al revisar, cambiar o depurar un runtime de agente en Terraform (aws_bedrockagentcore_agent_runtime, rol de ejecución, repositorio ECR), una Lambda despachadora que llama a InvokeAgentRuntime, o al preparar la imagen y el Dockerfile de un agente (Python, LangGraph u otro framework). Se dispara con frases como "revisa el runtime de AgentCore", "contrato del contenedor", "/ping y /invocations", "el trabajo se corta a los 15 minutos", "RuntimeClientError 424", "This runtime is not MMDSv2-enabled", "ValidationException al invocar", "MMDSv2", "runtimeSessionId", "HealthyBusy", "trabajo asíncrono en AgentCore", "PUBLIC o VPC", "rol de ejecución del agente", "versiones y endpoints", "qualifier", "V1 o V2", "imagen arm64", "exec format error", "push a ECR", "lifecycle de ECR", "escaneo de imágenes", "no veo spans del runtime", "cuánto cuesta AgentCore".
---

# AgentCore Runtime y ECR

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-bedrock-agentcore.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Leído el 2026-11-20, revalidado el 2026-11-21 y refinado el 2026-11-27 (devguide, API reference, pricing, registry
del proveedor 6.74.0). Qué leer y cuándo:
- [references/practicas.md](references/practicas.md): el detalle con fuente de cada regla. Secciones 1 (contrato del
  contenedor y ejemplo de contrato con el despachador), 3 (síncrono o asíncrono), 5 (rol y MMDSv2) y 9
  (observabilidad) al preparar la imagen o el despachador; 4 (red) antes de pasar a VPC; 10 (ECR) al tocar el
  repositorio.
- [references/fuentes.md](references/fuentes.md): páginas leídas, qué se tomó y cuándo.
- Skills vecinas: Lambda del despachador en `aws-lambda`; cola, DLQ y reintentos en `aws-sqs-pipes`; permisos Bedrock
  y KB del agente en `aws-bedrock-kb`; IAM y KMS en general en `aws-iam-kms-secrets`; secretos que lee el agente en
  `aws-secrets-manager`; quién construye la imagen arm64 en `aws-codebuild`.

## Patrón típico

Cola SQS → Lambda despachadora → `InvokeAgentRuntime` → contenedor del agente → Bedrock, KB, DynamoDB, S3. **PUBLIC**
basta si todo lo que toca el agente es endpoint público de AWS; VPC solo hace falta para un recurso privado (p. ej.
Aurora), y exige NAT o endpoints. (§4)

## Contrato del contenedor
- Imagen **linux/arm64** en ECR; escucha en `0.0.0.0:8080`. (fuente: runtime-http-protocol-contract)
- Puerto y ruta se cambian con `protocolConfiguration.port` (8000-12000) y `.path`; el bloque
  `protocol_configuration` del proveedor 6.74.0 solo expone `server_protocol`. (fuente: runtime-configure-invocation)
- `POST /invocations`: JSON de entrada; responde `application/json` o SSE `text/event-stream`.
- `GET /ping`: HTTP 200 con `{"status": "Healthy"}` o `{"status": "HealthyBusy"}`. `time_of_last_update` solo al
  cambiar el estado, o se omite; si avanza en cada ping, la sesión no vence. (fuente: runtime-troubleshooting)
- `/ping` no puede bloquearse: el trabajo pesado va en otro hilo o en async. (fuente: runtime-long-run)
- Cabecera `X-Amzn-Bedrock-AgentCore-Runtime-Session-Id` llega al contenedor; sirve para correlacionar.
- Puertos reservados (no usar): 1144, 1514, 1571, 2049, 4317-4318, 8443, 48620, 48640, 53530-53532.
- Entrada validada con esquema y tipos `str` (Pydantic). (fuente: runtime-security-best-practices)
- Idempotente si el despachador reintenta: escritura condicional del resultado antes de recalcular (ejemplo en §1).
- Fallo controlado: HTTP 200 con `estado: "error"` y `reintentable: true|false`; el despachador decide por ese campo
  (convención propia, §1). Todo 4xx/5xx del contenedor le llega igual, como 424 `RuntimeClientError`.
- Usuario no root con UID numérico (`USER 1000`); imagen comprimida < 2 GB en V1 (10 GB en V2).
- Arrancar con `opentelemetry-instrument` y `aws-opentelemetry-distro>=0.18.0` si se quieren trazas en CloudWatch.
- Crear clientes boto3 que dependan de la sesión dentro del handler (requisito en V2).

## Buenas prácticas
1. Trabajo síncrono **solo si dura < 15 min** (límite fijo por petición); si no, patrón asíncrono con `HealthyBusy` y
   estado en DynamoDB. (fuente: bedrock-agentcore-limits, runtime-long-run)
2. El cliente espera y lee la respuesta: timeout de Lambda y `read_timeout` de boto3 ≥ duración del trabajo; si
   no, SQS reintenta un trabajo que sigue en curso. (fuente: runtime-invoke-agent)
3. ID de sesión de ≥ 33 caracteres, uno por unidad de trabajo, nunca compartido entre usuarios. (fuente: runtime-sessions)
4. MMDSv2 obligatorio: desde el 2026-06-30 el servicio rechaza invocar un runtime sin `metadataConfiguration` o con
   `requireMMDSV2` falso o nulo. Ni el proveedor 6.74.0 ni CloudFormation lo exponen: se activa con
   `UpdateAgentRuntime` y se comprueba tras cada apply. (fuente: runtime-troubleshooting, API_UpdateAgentRuntime)
5. Confianza del rol con `aws:SourceAccount` **y** `aws:SourceArn` (mejor el ARN exacto del runtime).
   (fuente: runtime-security-best-practices)
6. Rol de ejecución mínimo y con privilegios ≤ a quien lo invoca: cualquier código en la microVM, incluido el que
   induzca un texto de usuario, lee sus credenciales por MMDS. (fuente: security-credentials-management)
7. Invocador solo sobre el ARN concreto del runtime (y su endpoint), no `runtime/*`; nadie más que operaciones con
   `InvokeAgentRuntimeCommand`/`CommandShell`. (fuente: runtime-security-best-practices)
8. Invocar con `qualifier` de un endpoint propio (p. ej. `prod`) que apunte a una versión fija; `DEFAULT` salta a la
   última versión en cada update. (fuente: agent-runtime-versioning)
9. Fijar `lifecycle_configuration` según el uso (por omisión 900 s inactiva y 28 800 s máximo; AWS sugiere 30 min /
   8 h para lotes). (fuente: runtime-lifecycle-settings)
10. Tags inmutables en ECR y un tag nuevo por build; lifecycle de ECR que conserve las imágenes de versiones activas.
    (fuente: ecr/image-tag-mutability, ecr/LifecyclePolicies)
11. Escaneo a nivel de registro (mejor enhanced con Inspector) en vez de solo `scan_on_push`. (fuente: ecr/image-scanning)
12. Observabilidad: Transaction Search, ADOT ≥ 0.18.0, `logs:PutResourcePolicy` para los spans en el log group del
    agente y tracing activo en la Lambda (con `Sampled=0` no hay spans). (fuente: observability-configure)
13. Secretos fuera de las variables de entorno (4 KB en total; se ven en la config) y fuera de
    `OTEL_RESOURCE_ATTRIBUTES` (se ven en las trazas): pasar el ARN y leer Secrets Manager en el handler.
14. El código del agente y un navegador headless no llaman a `localhost` salvo lo necesario: ahí corre el servidor de
    plataforma de la microVM. (fuente: runtime-security-best-practices)

## Cuotas, límites y costos
Todo de `bedrock-agentcore-limits` (revalidado el 2026-11-27) salvo donde se indica.

| Concepto | Valor |
|---|---|
| Timeout de petición síncrona | 15 min, no ajustable |
| Payload petición/respuesta | 100 MB, no ajustable |
| Trabajo asíncrono / vida de sesión (microVM) | 8 h, no ajustable |
| Sesión inactiva por omisión | 15 min (60-28 800 s) (lifecycle) |
| Sesiones activas por cuenta | 5 000 (us-east-1, us-west-2), 2 500 otras; ajustable |
| Creación de sesiones nuevas | 25 TPS por cuenta; ajustable |
| API de datos (Invoke…, StopRuntimeSession) | 1 000 TPS por cuenta, compartidos; ajustable |
| Conexión de streaming (SSE, WebSocket) | 60 min, no ajustable |
| Imagen Docker comprimida | 2 GB V1 / 10 GB V2, no ajustable |
| Hardware por sesión | 2 vCPU / 8 GB; hasta 8 vCPU / 32 GB con resource configuration (solo V2) |
| Variables de entorno | 4 KB en total |
| Endpoints por runtime / versiones | 10 / 1 000; ajustables |
| Precio V1 (pricing) | la página ya no lo publica (2026-12-22); el 2026-11-27 decía 0,0895 USD vCPU-h · 0,00945 USD GB-h |
| Precio V2 (pricing, 2026-12-22) | consumo arm 0,1276 USD vCPU-h · 0,0169 USD GB-h, x86 0,1505 · 0,0199; base comprometida arm 0,0997 · 0,0132 |
| CPU en espera de I/O (llamadas a Bedrock) | no se cobra (pricing) |
| Memoria inactiva | V2 la reclama a los 120 s; en V1 **POR VERIFICAR** (la página no lo dice) |
| Región de los precios | **POR VERIFICAR** (la página no la indica) |

## Antipatrones y errores frecuentes
- Imagen amd64: `exec format error` o 424. En su lugar, `docker buildx --platform linux/arm64` o build arm64 en CI.
- LangGraph o un navegador headless en el hilo de `/ping`: la sesión muere a los 15 min. En su lugar, hilo aparte o
  `add_async_task`.
- Lambda que corta a los 60 s un trabajo de minutos: doble ejecución y DLQ sin fallo real. En su lugar, timeout y
  `read_timeout` ≥ duración, o patrón asíncrono.
- Esperar que una sesión existente tome la imagen nueva: usa la de su microVM. En su lugar, ID de sesión nuevo.
- Reusar un `runtimeSessionId` mientras se crea o destruye: 409 `RetryableConflictException`. En su lugar, reintentar
  con backoff (el SDK lo hace si los reintentos están activos).
- Subir `latest` con tags mutables o borrar con lifecycle la imagen en uso. En su lugar, tag por build y regla que
  conserve los tags activos.
- Meter una API key en `environment_variables`. En su lugar, el ARN del secreto y leerlo en el handler.
- `logs:*` o `Resource "*"` en el rol de ejecución. En su lugar, la política de referencia de `runtime-permissions`.
- Activar MMDSv2 a mano y olvidarlo. En su lugar, comprobarlo con `get-agent-runtime` tras cada apply.
- boto3 del runtime de Lambda sin el cliente `bedrock-agentcore`. En su lugar, boto3 ≥ 1.39.8 empaquetado (ver
  `aws-lambda`). (fuente: runtime-troubleshooting)

## Checklist de revisión
- [ ] La imagen del tag nuevo es `linux/arm64` (`docker manifest inspect` o `ecr describe-images`) y el tag no existía.
- [ ] La variable de tag de imagen del entorno apunta a ese tag.
- [ ] `/ping` responde en menos de 2 s durante un trabajo en curso (probado en local con `curl`).
- [ ] Duración p95 del trabajo medida y < 15 min, o el agente usa el patrón asíncrono.
- [ ] Timeout de la Lambda y `read_timeout` de boto3 ≥ esa duración; visibilidad de SQS ≥ 6× el timeout (`aws-sqs-pipes`).
- [ ] El despachador lee el cuerpo, reintenta o descarta según `reintentable`, y trata el 424 como fallo no controlado.
- [ ] `get-agent-runtime` muestra `metadataConfiguration.requireMMDSV2 = true` después del último apply.
- [ ] Trust policy con `aws:SourceAccount` y `aws:SourceArn`.
- [ ] Rol de ejecución: solo `ecr:GetAuthorizationToken` y X-Ray con `Resource "*"`; métricas con condición de namespace.
- [ ] Invocador limitado al ARN del runtime y del endpoint; el despachador pasa `qualifier`.
- [ ] `lifecycle_configuration` definido; `aws_ecr_lifecycle_policy` con vista previa revisada.
- [ ] Transaction Search activo y retención fijada en `/aws/bedrock-agentcore/runtimes/<id>-<endpoint>`.
- [ ] Lambda con `tracing_config { mode = "Active" }`.

## Probar el contrato en local
`docker buildx build --platform linux/arm64 --load`, `docker run -p 8080:8080`, `curl localhost:8080/ping` y
`curl -X POST localhost:8080/invocations -d '{...}'`. Solo en AWS: MMDSv2, sesiones, límite de 15 min, spans, costo
real.
