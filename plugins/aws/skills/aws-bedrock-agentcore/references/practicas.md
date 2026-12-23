# Prácticas detalladas: AgentCore Runtime y ECR

Base: `https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/` (abreviado `devguide/`) y
`https://docs.aws.amazon.com/AmazonECR/latest/userguide/` (abreviado `ecr/`). Leído el 2026-11-20; las secciones
1, 5, 6, 8 y 9 se actualizaron el 2026-11-27. Formato: regla · porqué · fuente.

## 1. Contrato del contenedor (HTTP)

- **Imagen ARM64.** El runtime ejecuta linux/arm64 por omisión; V2 admite x86_64, pero el proveedor `aws` no expone el
  argumento (2026-12-22). Una imagen de otra arquitectura da `exec format error` o 424 al invocar.
  (fuente: devguide/runtime-http-protocol-contract.html, devguide/runtime-troubleshooting.html)
- **Escuchar en `0.0.0.0:8080`.** Es el puerto por omisión del protocolo HTTP; se puede cambiar con
  `protocolConfiguration.port` (rango 8000-12000) y la ruta con `protocolConfiguration.path`. El bloque
  `protocol_configuration` de Terraform 6.73.0 solo tiene `server_protocol`. No usar un puerto reservado (1144, 1514, 1571, 2049, 4317-4318, 8443, 48620, 48640,
  53530-53532). (fuente: devguide/runtime-service-contract.html, devguide/runtime-configure-invocation.html)
- **`POST /invocations`.** Recibe JSON. Responde JSON (respuesta completa) o SSE (`text/event-stream`, líneas `data:`).
  `/ws` es opcional para WebSocket; un agente por lotes no lo necesita. (fuente: devguide/runtime-http-protocol-contract.html)
- **`GET /ping`.** Devuelve 200 y `{"status": "Healthy"}` o `"HealthyBusy"`. `HealthyBusy` mantiene viva la sesión
  aunque no haya peticiones. `time_of_last_update` es opcional; si se pone, solo al cambiar el estado, porque si avanza en
  cada ping la sesión nunca vence y agota la cuota de sesiones. (fuente: devguide/runtime-http-protocol-contract.html)
- **No bloquear `/ping`.** Si el entrypoint bloquea el hilo, el ping también. Con un solo hilo, el trabajo largo se
  corta a los 15 min. LangGraph y el render de Chromium van en hilo aparte o async. (fuente: devguide/runtime-long-run.html)
- **Errores HTTP nativos.** Si el contenedor devuelve 4xx/5xx, el cliente recibe 424 `RuntimeClientError`. Otros:
  400 Validation, 402 ServiceQuotaExceeded, 403 AccessDenied, 404, 409 Conflict/RetryableConflict, 429 Throttling,
  500. (fuente: devguide/runtime-http-protocol-contract.html)
- **ID de sesión dentro del contenedor.** Llega en la cabecera `X-Amzn-Bedrock-AgentCore-Runtime-Session-Id` (o
  `context.session_id` con el SDK). Útil para etiquetar el PDF y los logs. (fuente: devguide/runtime-troubleshooting.html)
- **Validar la entrada.** El payload es JSON arbitrario; usar esquema (Pydantic) con tipos `str`. Con frameworks de
  agentes, un campo no string puede disparar herramientas sin pasar por el modelo. (fuente:
  devguide/runtime-security-best-practices.html)
- **Usuario no root, UID numérico.** Limita el impacto de una ejecución de código. Con más de 53 capas y `USER nombre`
  la imagen puede fallar al montar (424); usar `USER 1000`. (fuente: devguide/runtime-security-best-practices.html,
  devguide/runtime-troubleshooting.html)
- **LangGraph.** Con el SDK: `BedrockAgentCoreApp()`, `@app.entrypoint def f(payload, context)`, `app.run()`. El SDK
  implementa `/invocations` y `/ping`. También vale un FastAPI propio. (fuente: devguide/using-any-agent-framework.html,
  devguide/getting-started-custom.html)
- **Trabajo asíncrono con el SDK.** `app.add_async_task(nombre)` al empezar y `app.complete_async_task(id)` al terminar;
  el SDK pone `HealthyBusy` mientras haya tareas. (fuente: devguide/runtime-long-run.html)
- **Nada de `localhost` sin necesidad.** Cada microVM tiene un servidor de plataforma en localhost que gestiona la
  sesión y da shell. Un agente o una herramienta que llegue ahí puede romper la sesión. Si un navegador headless
  renderiza HTML (p. ej. para un PDF), ese HTML no debe poder pedir URLs de `localhost` (filtrar o bloquear en el
  navegador).
  (fuente: devguide/runtime-security-best-practices.html, sección VM platform server)

### Ejemplo de contrato agente ↔ despachador
Deriva de lo anterior; no es texto de AWS. Nombres de ejemplo.
- Petición: `{"accion": "<accion>", "id_trabajo": str, ...}` con todos los campos `str`.
- Respuesta 200: `{"estado": "ok", "id_trabajo": ..., "resultado_s3": ...}`.
- Entrada inválida: 200 con `{"estado": "error", "reintentable": false, ...}`; el despachador la manda directo a fallo
  definitivo o a log.
- Fallo transitorio (Bedrock, otro servicio): 200 con `{"estado": "error", "reintentable": true, ...}`; el despachador
  reporta `batchItemFailures`.
- No usar 4xx frente a 5xx para distinguirlos: los dos llegan al cliente como 424 `RuntimeClientError`. Un 424 es un
  fallo no controlado: reintentar con tope y, si sigue, a la DLQ.
- Idempotencia: `PutItem` condicional en la tabla de resultados por `id_trabajo`; si ya existe, responder `ok` sin
  recalcular.

## 2. Sesiones y tiempos

- **Una microVM por sesión.** CPU, memoria y disco aislados; al terminar se destruye y se limpia la memoria. El estado en
  memoria/disco es efímero. (fuente: devguide/runtime-sessions.html)
- **ID ≥ 33 caracteres, único por usuario/conversación.** En V1 AgentCore no ata la sesión al usuario; lo hace el
  backend. En V2 hay *session pinning* por identidad. (fuente: devguide/runtime-sessions.html)
- **Estados.** Active, Idle, Stopped. Se detiene por 15 min de inactividad, 8 h de vida, `StopRuntimeSession` o health
  check malo. La siguiente invocación con el mismo ID crea microVM nueva. (fuente: devguide/runtime-sessions.html)
- **409 `RetryableConflictException`.** Mientras la sesión se crea o destruye. Breve; el SDK lo reintenta si los
  reintentos están activos. (fuente: devguide/runtime-sessions.html, devguide/runtime-invoke-agent.html)
- **`lifecycleConfiguration`.** `idleRuntimeSessionTimeout` y `maxLifetime` en 60-28 800 s (microVM); por omisión 900 y
  28 800; idle ≤ max. Para lotes AWS sugiere 30 min / 8 h; para desarrollo 5 min / 30 min. (fuente:
  devguide/runtime-lifecycle-settings.html)
- **Sesiones existentes no ven el código nuevo.** Cada microVM usa el artefacto vigente cuando se creó. Para probar una
  imagen nueva, usar un ID de sesión nuevo. (fuente: devguide/runtime-lifecycle-settings.html)
- **Detener sesiones al terminar.** `StopRuntimeSession` evita pagar memoria hasta el timeout inactivo. (fuente:
  devguide/getting-started-custom.html)

## 3. Trabajos largos

- **Límite síncrono de 15 min, no ajustable.** Si un trabajo puede pasar de ahí, usar el modelo asíncrono: responder
  enseguida, seguir en segundo plano con `HealthyBusy`, hasta 8 h. (fuente: devguide/bedrock-agentcore-limits.html,
  devguide/runtime-long-run.html)
- **Consecuencia con SQS.** Asíncrono saca el fallo del camino SQS → DLQ: el agente debe registrar estado y error
  en una tabla y hace falta una alarma por trabajos atascados. Síncrono conserva reintentos y DLQ pero exige que
  la Lambda espere: timeout de Lambda y `read_timeout` de botocore ≥ duración. Elegir tras medir la duración real.
  (deducción a partir de runtime-long-run y runtime-invoke-agent; coordinar con `aws-lambda` y `aws-sqs-pipes`)
- **Leer la respuesta.** `invoke_agent_runtime` devuelve `response` como stream; con JSON se lee el cuerpo, con SSE se
  itera por líneas. Sin leerla no se sabe si el agente falló. (fuente: devguide/runtime-invoke-agent.html)
- **Reintentos con backoff** para `ThrottlingException` y 409. (fuente: devguide/runtime-invoke-agent.html)

## 4. Red: PUBLIC vs VPC

- **VPC solo si hay recursos privados.** En VPC AgentCore crea ENIs con el rol enlazado
  `AWSServiceRoleForBedrockAgentCoreNetwork`. Una subred pública **no** da salida a internet: hace falta subred privada
  con NAT. (fuente: devguide/agentcore-vpc.html)
- **Endpoints necesarios en VPC sin internet.** `ecr.dkr`, `ecr.api`, gateway `s3` (capas de ECR) y `logs`; añadir los
  de Bedrock, DynamoDB, Secrets y otros servicios según lo que use el agente. El gateway de S3 es gratis y evita cobros de NAT
  porque AgentCore refresca la imagen periódicamente. (fuente: devguide/agentcore-vpc.html)
- **Subredes en AZ soportadas** (lista por región en la página) y al menos dos AZ. (fuente: devguide/agentcore-vpc.html)
- **ENIs persisten hasta 8 h** tras borrar el agente: lo tiene que tolerar un `terraform destroy` de la VPC. (fuente:
  devguide/agentcore-vpc.html)
- **Si el agente solo usa endpoints públicos de AWS**, PUBLIC basta. Si necesita un recurso privado (p. ej. Aurora),
  pasar a VPC con endpoints, no con NAT encendida (ver `aws-vpc`).
- **Condiciones IAM** `bedrock-agentcore:subnets` y `bedrock-agentcore:securityGroups` permiten exigir VPC aprobadas.
  (fuente: devguide/runtime-security-best-practices.html)

## 5. Rol de ejecución y confianza

- **Trust policy.** Principal `bedrock-agentcore.amazonaws.com`, `aws:SourceAccount` = cuenta y `ArnLike aws:SourceArn`
  = `arn:aws:bedrock-agentcore:<región>:<cuenta>:*` (mejor el ARN exacto). Evita el *confused deputy*. (fuente:
  devguide/runtime-permissions.html, devguide/runtime-security-best-practices.html)
- **Política de referencia de AWS** (resumen): `ecr:BatchGetImage`/`GetDownloadUrlForLayer` sobre el repositorio,
  `ecr:GetAuthorizationToken` en `*`, `logs:DescribeLogStreams`/`CreateLogGroup` sobre
  `log-group:/aws/bedrock-agentcore/runtimes/*`, `logs:CreateLogStream`/`PutLogEvents` sobre sus log-streams,
  `logs:DescribeLogGroups`, `xray:PutTraceSegments`/`PutTelemetryRecords`/`GetSamplingRules`/`GetSamplingTargets`,
  `cloudwatch:PutMetricData` con `cloudwatch:namespace = bedrock-agentcore`, y `bedrock-agentcore:GetWorkloadAccessToken*`
  solo si se usa AgentCore Identity. `logs:PutResourcePolicy` sobre el log group del agente si se quieren spans en su
  propio log group. (fuente: devguide/runtime-permissions.html, devguide/observability-configure.html)
- **Las credenciales son legibles desde la microVM** vía MMDS por cualquier código, incluido el que genere el modelo.
  Rol con privilegios ≤ a quien puede invocar. (fuente: devguide/security-credentials-management.html)
- **MMDSv2 obligatorio desde 2026-06-30.** El servicio rechaza la invocación con `ValidationException` ("This runtime
  is not MMDSv2-enabled") si el runtime no tiene `metadataConfiguration` o tiene `requireMMDSV2` en `false` o nulo.
  Es decir, **no** se activa solo al crear. Se arregla con `UpdateAgentRuntime` y `requireMMDSV2 = true`; las
  sesiones existentes no cambian. (fuente: devguide/runtime-troubleshooting.html,
  devguide/runtime-security-best-practices.html)
- **Terraform no lo puede poner hoy.** El recurso del proveedor 6.74.0 (2026-11-23; ya hay 6.75.0, sin comprobar) no tiene
  `metadata_configuration`, y `AWS::BedrockAgentCore::Runtime` de CloudFormation tampoco (así que `awscc` no es
  salida). (fuente: registry.terraform.io …/6.74.0/…/bedrockagentcore_agent_runtime,
  AWSCloudFormation/latest/TemplateReference/aws-resource-bedrockagentcore-runtime.html)
- **Cómo activarlo fuera de Terraform.** La API marca `agentRuntimeArtifact` y `roleArn` como obligatorios en
  `UpdateAgentRuntime`, aunque el ejemplo de troubleshooting solo pasa `metadataConfiguration`: enviar ambos con los
  valores vigentes. La doc no dice si un update sin `metadataConfiguration` (lo que hace Terraform al cambiar la
  imagen) lo deja en nulo: **POR VERIFICAR** en dev; mientras tanto, comprobar con `get-agent-runtime` tras cada
  apply. (fuente: bedrock-agentcore-control/latest/APIReference/API_UpdateAgentRuntime.html)
- **Clientes boto3 y context keys (V2).** Las claves `aws:AgentCoreRuntimeSourceSid`/`SourceArn` solo están en las
  credenciales de la sesión; un cliente creado al importar no las tiene. Crear `boto3.Session().client(...)` en el
  handler si se usan en políticas. (fuente: devguide/runtime-sessions.html, devguide/runtime-v2-optimize.html)

## 6. Autenticación de entrada

- **SigV4 (IAM) para servicio a servicio**, como Lambda → runtime; JWT cuando el usuario final llama directo. Un runtime
  admite un método a la vez. (fuente: devguide/runtime-security-best-practices.html)
- **Permiso del invocador** `bedrock-agentcore:InvokeAgentRuntime` sobre el ARN del runtime; para recursos se evalúan el
  runtime y el endpoint. (fuente: devguide/runtime-invoke-agent.html, devguide/runtime-security-best-practices.html)
- **Denegar `InvokeAgentRuntimeForUser`** y `GetWorkloadAccessTokenForUserId` si no se usan. (fuente:
  devguide/runtime-security-best-practices.html)
- **Con OAuth no se usa el SDK de AWS** para invocar; es HTTPS directo con bearer token. (fuente:
  devguide/runtime-invoke-agent.html)
- **Ejecutar comandos es otro permiso.** `InvokeAgentRuntimeCommand` y `InvokeAgentRuntimeCommandShell` dan acceso al
  sistema de archivos y a las credenciales de la microVM. No darlos al despachador ni a roles de aplicación; solo a
  operaciones, sobre el ARN concreto. (fuente: devguide/runtime-security-best-practices.html)
- **boto3 reciente.** El cliente `bedrock-agentcore` exige boto3 ≥ 1.39.8 y botocore ≥ 1.33.8; si no, "Unknown
  service". El despachador usa el boto3 del runtime de Lambda (ver `aws-lambda`). (fuente:
  devguide/runtime-troubleshooting.html)

## 7. Versiones y endpoints

- **Cada update crea versión inmutable** (imagen, protocolo, red). `DEFAULT` siempre apunta a la última. (fuente:
  devguide/agent-runtime-versioning.html)
- **Endpoints propios** (hasta 10) apuntan a una versión fija y se mueven explícitamente; permiten rollback sin
  downtime. En Terraform: `aws_bedrockagentcore_agent_runtime_endpoint`. Invocar con `qualifier`. (fuente:
  devguide/runtime-how-it-works.html, devguide/agent-runtime-versioning.html)
- **Variables de entorno son parte de la versión**: etiquetar el entorno con un runtime por entorno, no promoviendo
  versiones entre endpoints. (fuente: devguide/observability-configure.html)

## 8. Plataforma V1 vs V2

- **V1 es el valor por omisión.** V2 arranca desde snapshot (arranques en frío consistentes), admite imágenes de 10 GB,
  session pinning, y cobra por consumo con reclamación de memoria; create/update tardan minutos. (fuente:
  devguide/runtime-how-it-works.html)
- **En V2 cuidado con el estado previo al snapshot:** semillas aleatorias, timestamps, credenciales y navegadores
  arrancados antes del snapshot son iguales en todas las sesiones. Para Chromium: lanzar el navegador de cada sesión
  dentro de la sesión y usar OpenSSL snapsafe (`dnf swap -y openssl-libs openssl-snapsafe-libs` en AL2023). (fuente:
  devguide/runtime-v2-optimize.html)
- **Hardware.** 2 vCPU / 8 GB por sesión por omisión; con resource configuration (solo V2) hasta 8 vCPU / 32 GB.
  (fuente: devguide/bedrock-agentcore-limits.html)
- **Disco de build en V2.** Debe caber la imagen comprimida y descomprimida; lo fija `minimumMemoryInMiB` de la
  resource configuration: 1024 o más hasta 2 GB, 4096 o más para 2-4 GB, 8192 para 4-10 GB. Si no cabe, el runtime
  queda en `CREATE_FAILED`/`UPDATE_FAILED`. Pasar de 2 GB en V1 da `maxImageSizeMb limit exceeded`. (fuente:
  devguide/runtime-troubleshooting.html)
- **Proveedor.** `platform_version` existe en el recurso (V1 por omisión; un runtime existente conserva la suya).
  (fuente: registry.terraform.io …/6.74.0/…/bedrockagentcore_agent_runtime)
- **Cuándo V2:** V1 basta mientras la imagen comprimida quede < 2 GB. Evaluar V2 si la imagen (p. ej. con un navegador
  headless) lo supera o si el arranque en frío pesa.

## 9. Observabilidad

- **Transaction Search** de CloudWatch, una vez por cuenta y región, para ver spans. (fuente:
  devguide/observability-configure.html)
- **ADOT en el contenedor**: `aws-opentelemetry-distro>=0.18.0` y `CMD ["opentelemetry-instrument", "python", ...]`.
  (fuente: devguide/observability-configure.html)
- **Spans en el log group del agente.** En las regiones que lo soportan, los agentes nuevos mandan los spans al stream
  `spans` de `/aws/bedrock-agentcore/runtimes/<agent_id>-<endpoint>` y no a `aws/spans`. Requisitos: Transaction
  Search, ADOT ≥ 0.18.0 y `logs:PutResourcePolicy` sobre ese log group en el rol de ejecución. Se cambia con
  `UNIFIED_TRACES_DESTINATION_ENABLED`. Así el acceso y el cifrado se acotan por agente. (fuente:
  devguide/observability-configure.html)
- **Log group** `/aws/bedrock-agentcore/runtimes/<agent_id>-<endpoint>/runtime-logs`: lo crea el servicio al crear el
  runtime; ahí aparecen fallos de arranque (403/424). (fuente: devguide/runtime-troubleshooting.html,
  devguide/observability-configure.html). Retención por omisión del grupo creado por el servicio: **POR VERIFICAR**
  (la página no la da). Para fijarla, importar a Terraform el grupo que crea el servicio y darle `retention_in_days`.
- **`OTEL_RESOURCE_ATTRIBUTES` se combina** con los atributos de AgentCore desde el 2026-11-16 (antes los reemplazaba).
  Límite de 4 096 bytes. Para etiquetar el entorno, un runtime por entorno. (fuente: devguide/observability-configure.html)
- **Lambda con tracing activo**: si el `X-Amzn-Trace-Id` llega con `Sampled=0`, el runtime no genera spans. (fuente:
  devguide/runtime-troubleshooting.html)
- **Sin secretos en `OTEL_RESOURCE_ATTRIBUTES`**; se ven en las trazas. (fuente: devguide/observability-configure.html)
- **Alarmas** de errores y latencia sobre las métricas del runtime. (fuente: devguide/observability-configure.html)

## 10. ECR

- **Tags inmutables.** Con `IMMUTABLE`, empujar un tag existente da `ImageTagAlreadyExistsException`. Existe
  `IMMUTABLE_WITH_EXCLUSION` para excepciones con comodín. (fuente: ecr/image-tag-mutability.html)
- **Escaneo a nivel de registro.** AWS recomienda configurar el escaneo en el registro privado; enhanced (Inspector) da
  OS + paquetes de lenguaje y escaneo continuo; basic solo OS. Basic nuevo: leer con `DescribeImageScanFindings`.
  (fuente: ecr/image-scanning.html, ecr/image-tag-mutability.html)
- **Lifecycle policy.** Expira o archiva en 24 h tras cumplir el criterio; usar la vista previa antes de aplicar;
  `imageCountMoreThan`, `sinceImagePushed` o `sinceImagePulled` (útil: AgentCore vuelve a leer la imagen). Conservar los tags que referencian versiones activas del runtime.
  (fuente: ecr/LifecyclePolicies.html)
- **Cifrado KMS fijo al crear.** No se cambia después; la clave debe estar en la misma región; ECR crea grants que no se
  deben revocar; quien borra el repo necesita `kms:RetireGrant`. KMS tiene costo. (fuente: ecr/encryption-at-rest.html)
- **`force_delete`** en Terraform borra el repo con imágenes; no usarlo fuera de local. (fuente: registry.terraform.io
  …/ecr_repository)
