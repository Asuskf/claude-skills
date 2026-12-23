---
name: aws-lambda
description: Especialista en AWS Lambda. Úsala al revisar, cambiar o depurar funciones Lambda - un backend web Node con Lambda Web Adapter dentro de una VPC, funciones Python detrás de API Gateway (incluidos autorizadores REQUEST) y consumidores con origen SQS. Cubre runtimes, VPC, concurrencia y maximum_concurrency, partial batch response, timeouts, memoria, arm64, logs JSON, SnapStart, capas, extensión Parameters & Secrets, AWS_LWA_*, Web Functions, cuotas y precio. Se dispara con "revisa la Lambda", "el backend no arranca en Lambda", "Web Adapter", "run.sh sin permiso", "la extensión de secretos", "rotó la contraseña de Aurora", "el consumidor SQS reintenta", "batchItemFailures", "throttling de Lambda", "cold start", "logs en JSON", "qué runtime usar", "Lambda Web Functions", "cuotas de Lambda".
---

# AWS Lambda

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-lambda.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle de cada práctica: [references/practicas.md](references/practicas.md) (léelo al cambiar una función o al
evaluar Web Functions). Páginas leídas y fechas: [references/fuentes.md](references/fuentes.md). Leído el 2026-11-20;
revisado el 2026-11-21; refinado contra fuentes el 2026-11-27.

Vecinas: cola, DLQ y Pipe en `aws-sqs-pipes`; rutas, autorizadores y timeout de 30 s en `aws-api-gateway-http`;
salidas de la VPC en `aws-vpc`; nombres y rotación de secretos en `aws-secrets-manager`; conexión a la base en
`aws-aurora-serverless`; alarmas en `aws-observabilidad-costos`; contrato de `InvokeAgentRuntime` en
`aws-bedrock-agentcore`.

## Buenas prácticas

Código
1. Crea clientes SDK y conexiones fuera del handler y reutilízalos; no guardes datos de usuario en el entorno.
   Excepción: con Aurora a mínimo 0 ACU, cierra la conexión en cada invocación o la base no pausa (`aws-aurora-serverless` §2.4).
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html)
2. Empaqueta el SDK que usa el código (boto3, `@aws-sdk/*`); el del runtime cambia sin aviso.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html)
3. Código idempotente: los ESM entregan al menos una vez. (fuente: https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html)
4. En Node usa ES modules y top-level await para terminar el trabajo asíncrono en Init.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/nodejs-handler.html)
5. Init está limitado a 10 s (bajo demanda; no con provisionada ni SnapStart); si se pasa, Lambda lo repite en
   la primera invocación con el timeout de la función.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)

Configuración
6. Mide memoria con `Max Memory Used`; la CPU escala con la memoria (1 769 MB = 1 vCPU).
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-memory.html)
7. Timeout por prueba de carga, no por intuición; el HTTP API espera como máximo 30 s.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/lambda-services.html)
8. Secretos en Secrets Manager, no en variables de entorno; estas suman máximo 4 KB.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-envvars.html)
9. Logs en JSON con nivel de aplicación y de sistema; el default es texto plano. Si escribes JSON a stdout, la clave
   del nivel es `level`; sin ella, Lambda asigna INFO.
   (fuente: https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-log-level.html)
10. Mínimo privilegio en el rol; en VPC, niega las acciones EC2 al código con `lambda:SourceFunctionArn`.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
11. arm64 solo si todas las dependencias nativas, capas y extensiones tienen versión arm64.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/foundation-arch.html)

VPC
12. Subredes privadas en 2 AZ y el mismo par subred+SG en todas las funciones (comparten Hyperplane ENI).
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html)
13. En VPC no hay internet: cada salida necesita endpoint o NAT. Subred pública no da IP pública.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html)

SQS (la cola en sí: `aws-sqs-pipes`)
14. Visibilidad de la cola >= 6 x timeout de la función (+ batching window). Sube primero la visibilidad.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html)
15. `maxReceiveCount` >= 5 en la redrive policy. (misma fuente)
16. Con concurrencia reservada, pon `maximum_concurrency` del ESM <= reservada; si no, hay throttling.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html)
17. Con `ReportBatchItemFailures`, captura toda excepción y devuelve `itemIdentifier` = `messageId`; una
    excepción no capturada falla el lote entero. (fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html)

Web Adapter y secretos
18. Zip: capa del Web Adapter de la misma arquitectura + `AWS_LAMBDA_EXEC_WRAPPER=/opt/bootstrap` + handler al
    script. Detrás de la HTTP API, `AWS_LWA_INVOKE_MODE` queda en `buffered`.
    (fuente: https://github.com/awslabs/aws-lambda-web-adapter)
19. Readiness: apunta `AWS_LWA_READINESS_CHECK_PATH` a una ruta de salud real de la app y acota la espera con
    `AWS_LWA_READINESS_CHECK_TIMEOUT_SECONDS`; sin ella espera sin límite. (misma fuente)
20. Extensión de secretos: caché 300 s por defecto; con rotación baja `SECRETS_MANAGER_TTL` o pide
    `versionStage`, y fija `SECRETS_MANAGER_TIMEOUT_MILLIS` (default sin timeout).
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html)

Runtimes
21. Sigue la tabla de deprecación; tras la fecha se bloquea crear y luego actualizar.
    (fuente: https://docs.aws.amazon.com/lambda/latest/dg/runtime-support-policy.html)

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| Concurrencia por cuenta | 1 000 (cuentas nuevas: menos, sube con el uso); se reserva hasta total - 100; escala 1 000 entornos cada 10 s por función | gettingstarted-limits, configuration-concurrency |
| Timeout máximo | 1 800 s (30 min) | gettingstarted-limits |
| Memoria | 128 a 10 240 MB | gettingstarted-limits |
| Payload síncrono | 6 MB petición y 6 MB respuesta | gettingstarted-limits |
| Zip | 50 MB comprimido por API; 250 MB descomprimido con capas | gettingstarted-limits |
| Capas | 5 por función | gettingstarted-limits |
| Variables de entorno | 4 KB en total | gettingstarted-limits |
| ENI por VPC | 3 000 (compartido con otros servicios) | gettingstarted-limits |
| Función VPC inactiva | 14 días sin uso: pasa a `Inactive`, la siguiente invocación falla | configuration-vpc |
| Init | 10 s | lambda-runtime-environment |
| ESM SQS estándar | arranca con 5 invocaciones, +300/min, tope 1 250; `maximum_concurrency` 2-1 000 | services-sqs-scaling |
| Runtimes | `nodejs24.x`: deprecación 2028-04-30, bloqueo de crear 2028-06-01 y de actualizar 2028-07-01. `python3.13` (igual que 3.14 y 3.15): 2029-06-30 / 2029-07-31 / 2029-08-31. `nodejs26.x`: 2029-04-30 | lambda-runtimes (2026-11-27) |
| Extensión de secretos | caché 300 s, 1 000 secretos, puerto 2773, 3 conexiones | with-secrets-manager |
| ARN de la extensión | parámetro público SSM `/aws/service/aws-parameters-and-secrets-lambda-extension/{x86,arm64}/latest`; p. ej. `us-east-1` x86 `...:177933569100:layer:AWS-Parameters-and-Secrets-Lambda-Extension:171` (tabla del 2026-10-21) | ps-integration-lambda-extensions |
| Web Adapter | capa versión 30 (`753240598075:layer:LambdaAdapterLayerX86:30` y `...Arm64:30`) | aws-lambda-web-adapter |
| Precio (us-east-1) | 0,20 USD por millón de peticiones; x86 0,0000166667 USD/GB-s; arm64 0,0000133334 USD/GB-s (de un ejemplo de la página); capa gratis 1 M peticiones y 400 000 GB-s al mes | aws.amazon.com/lambda/pricing |
| SnapStart | no soporta `nodejs24.x`; en Python cobra caché (mínimo 3 h) y cada restauración | snapstart |

## Antipatrones y errores frecuentes
- `AWS_LAMBDA_EXEC_WRAPPER=/opt/bootstrap` sin la capa del Web Adapter: el entorno no arranca. Pasa las capas por
  variable, de la región y arquitectura de la función, y valídalas.
- Zip hecho en Windows: `run.sh` pierde el bit de ejecución. Arma el zip en Linux (CI) con `chmod +x`.
- Leer el secreto una vez en Init y fijarlo en una variable: tras la rotación de RDS las conexiones nuevas fallan.
  Pídelo en cada conexión nueva y reléelo sin caché ante `28P01`.
- Conectar a una Aurora que puede estar en pausa dentro de Init: la reanudación no cabe en 10 s. Conecta con
  timeout y reintento fuera de Init, o espera con `AWS_LWA_ASYNC_INIT`.
- Llamar a la extensión sin timeout desde una VPC sin endpoint ni NAT: Init se cuelga hasta los 10 s. Pon timeout
  en el cliente y en `SECRETS_MANAGER_TIMEOUT_MILLIS`.
- Concurrencia reservada baja sin `maximum_concurrency`: el ESM recibe throttling y retrasa mensajes. Iguala los dos.
- Lanzar la excepción en vez de reportar `batchItemFailures`: SQS reintenta todo el lote. Captura y reporta.
- Confiar en el boto3 del runtime para clientes nuevos (`bedrock-agentcore`, `gamelift`): empaquétalo.
- Timeout de la función menor que el trabajo síncrono que espera (p. ej. `InvokeAgentRuntime`): reintentos y
  ejecuciones duplicadas. Invoca de forma asíncrona o deduplica por un id de negocio.
- Loguear con otra clave de nivel (p. ej. `nivel`) o en minúsculas con formato JSON: Lambda lo trata como INFO y un
  filtro WARN lo descarta. Usa `level` con `DEBUG`/`INFO`/`WARN`/`ERROR`/`FATAL`.
- Pedir `response_stream` al Web Adapter detrás de la HTTP API: no hay streaming. Deja `buffered`.
- SnapStart en Node 24: no existe. Para arranques en frío de un backend Node mira provisionada o Web Functions.

## Checklist de revisión
- [ ] Runtime soportado y a más de 180 días de su fecha de deprecación.
- [ ] Toda función tiene `aws_cloudwatch_log_group` con retención y `depends_on`.
- [ ] `logging_config` con `log_format = "JSON"`, `application_log_level` y `system_log_level`.
- [ ] Los logs propios escritos a stdout usan la clave `level` con un nivel estándar.
- [ ] Timeout de una función detrás de HTTP API < 30 s; timeout de un consumidor cubre el trabajo que espera.
- [ ] Visibilidad de la cola >= 6 x timeout del consumidor; `maxReceiveCount` >= 5.
- [ ] `scaling_config.maximum_concurrency` <= `reserved_concurrent_executions` (y reservada >= 5).
- [ ] El handler SQS captura cada excepción y devuelve `batchItemFailures` con `messageId`.
- [ ] Las capas (Web Adapter, Parameters & Secrets) van por ARN con versión, de la región y arquitectura.
- [ ] `AWS_LWA_READINESS_CHECK_PATH` (ruta de salud real) y `AWS_LWA_READINESS_CHECK_TIMEOUT_SECONDS` definidos.
- [ ] La extensión tiene `SECRETS_MANAGER_TTL` y `SECRETS_MANAGER_TIMEOUT_MILLIS` definidos.
- [ ] Cada salida de una función en VPC tiene endpoint (p. ej. Secrets Manager) o NAT.
- [ ] El zip que se despliega sale de Linux: `unzip -Z` muestra `run.sh` con `-rwx`.
- [ ] Cada cliente boto3 fija `connect_timeout`, `read_timeout` y reintentos (`botocore.config.Config`).
- [ ] Cada función (también los autorizadores) tiene alarma de `Errors`; las de reservada, también `Throttles`.
- [ ] El rol solo tiene las acciones y ARN que usa el código; nada sensible en `environment.variables`.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
