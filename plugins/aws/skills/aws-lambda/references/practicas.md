# Prácticas de AWS Lambda en detalle

Cada práctica: regla, porqué y fuente. Leído el 2026-11-20; refinado el 2026-11-27. Resumen con palabras propias. AWS llama ahora "Event Functions" a las funciones clásicas para
distinguirlas de las Web Functions (§6.3).

## 1. Código y ciclo de vida

### 1.1 Inicializa fuera del handler y reutiliza
- Regla: crea clientes SDK y conexiones a BD en el ámbito global. Cachea en `/tmp` lo estático.
- Excepción: con Aurora a mínimo 0 ACU, una conexión global impide la pausa; ciérrala en cada invocación
  (`aws-aurora-serverless`, practicas §2.4).
- Porqué: el entorno se reutiliza entre invocaciones; ahorras tiempo y costo.
- Cuidado: no guardes datos de usuario ni eventos en ese estado global (fuga entre invocaciones).
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html

### 1.2 Keep-alive y conexiones ociosas
- Regla: usa keep-alive del runtime y valida la conexión antes de reutilizarla.
- Porqué: Lambda purga conexiones ociosas; reutilizar una muerta da error de conexión.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html

### 1.3 Empaqueta tus dependencias, incluido el SDK
- Regla: incluye boto3 / `@aws-sdk/*` en el zip; usa el SDK del runtime solo si no puedes empaquetar.
- Porqué: Lambda actualiza el SDK incluido sin aviso; boto3 y botocore deben ir juntos.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/runtimes-update.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html

### 1.4 Idempotencia
- Regla: el mismo evento procesado dos veces debe dar el mismo resultado.
- Porqué: los event source mappings entregan "al menos una vez" y puede haber duplicados.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html

### 1.5 Node: ES modules y top-level await
- Regla: usa `.mjs` / `"type": "module"` y top-level await para lo asíncrono de Init.
- Porqué: lo que no termina en Init corre en la primera invocación y puede fallar (firmas de petición caducadas).
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/nodejs-handler.html

### 1.6 Init limitado a 10 s
- Regla: Init (extensiones + runtime + código estático) debe terminar en 10 s.
- Porqué: si no, Lambda repite Init en la primera invocación con el timeout de la función.
- Excepción: el tope de 10 s no aplica con provisionada, SnapStart ni Managed Instances.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html

### 1.7 No supongas que el entorno dura
- Regla: el entorno se recicla cada pocas horas aunque haya tráfico; un fallo de invocación lo resetea.
- Porqué: estado en memoria se pierde; `/tmp` puede persistir tras un reset.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html

### 1.8 Evita la recursión
- Regla: una función no debe dispararse a sí misma. Si pasa, pon la concurrencia reservada a 0.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html

### 1.9 Timeouts en cada llamada externa
- Regla: el tiempo de espera de cada llamada debe caber en el timeout de la función, con margen para registrar el
  fallo.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html

## 2. Configuración

### 2.1 Memoria
- Regla: ajusta con `Max Memory Used` del `REPORT` o con Lambda Power Tuning. Default 128 MB; rango 128-10 240 MB.
- Porqué: la CPU es proporcional a la memoria; 1 769 MB equivale a 1 vCPU.
- Ojo: la página del recurso `aws_lambda_function` del registro (6.73) dice hasta 32 768 MB y timeout 1-900; la
  página de cuotas de AWS (2026-11-27) dice 10 240 MB y 1 800 s. Manda AWS.
- Nota: Compute Optimizer solo recomienda para x86_64.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/configuration-memory.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html

### 2.2 Timeout
- Regla: fija el timeout con pruebas de carga; default 3 s, máximo 1 800 s.
- Porqué: un timeout pegado a la duración media corta peticiones; uno largo deja correr y cobrar trabajo que
  el cliente ya abandonó.
- Nota: si se sube el timeout de un consumidor SQS, sube antes la visibilidad de la cola.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/lambda-services.html

### 2.3 Variables de entorno
- Regla: parámetros operativos en variables; secretos en Secrets Manager. Total 4 KB. No uses claves reservadas.
- Porqué: las variables se ven en la configuración; los valores son literales, no se expanden.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-envvars.html

### 2.4 Logs JSON y niveles
- Regla: `log_format = "JSON"`, `application_log_level` y `system_log_level`. El default es texto plano.
- Porqué: JSON se filtra y consulta mejor; el filtrado por nivel solo funciona con JSON. Con JSON sin niveles,
  Lambda usa INFO; en Python con texto plano el nivel por defecto es WARN.
- Logs propios a stdout: deben ser objetos JSON con la clave `level`. Si falta o no es válida, Lambda asigna INFO.
- En Terraform: bloque `logging_config` de `aws_lambda_function` (`log_format` obligatorio: `Text` o `JSON`;
  `application_log_level` TRACE-FATAL; `system_log_level` DEBUG, INFO o WARN), confirmado en el registro 6.73.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-logformat.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-log-level.html

### 2.5 Métricas sin llamadas síncronas
- Regla: alarmas sobre métricas de Lambda; métricas propias con EMF en los logs, no con `PutMetricData`.
- Ojo: pasar a JSON puede romper EMF en Node si las librerías son viejas.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-logformat.html

### 2.6 arm64
- Regla: migra a arm64 solo si cada dependencia nativa, capa y extensión tiene versión arm64; prueba y compara.
- Porqué: Graviton da mejor precio-rendimiento (GB-s más barato), pero el código debe ser compatible.
- Nota: las capas del Web Adapter y de Parameters & Secrets tienen variante arm64 (`LambdaAdapterLayerArm64`,
  `AWS-Parameters-and-Secrets-Lambda-Extension-Arm64`). Revisar módulos nativos de `node_modules`: si el zip se arma
  en Linux x86, para arm64 los binarios nativos deben compilarse para esa arquitectura. En Terraform:
  `architectures = ["arm64"]` (default `["x86_64"]`).
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/foundation-arch.html ·
  https://docs.aws.amazon.com/systems-manager/latest/userguide/ps-integration-lambda-extensions.html

### 2.7 Runtimes y actualizaciones
- Regla: usa runtimes soportados; deja el modo de actualización en Auto; `Manual` solo para revertir.
- Porqué: tras la deprecación no hay parches ni soporte; luego se bloquea crear y después actualizar. AWS avisa
  180 días antes por correo, Health Dashboard y Trusted Advisor.
- Fechas (tabla del 2026-11-27): `nodejs24.x` (deprecación 2028-04-30; bloqueo de crear 2028-06-01, de actualizar
  2028-07-01) y `python3.13` (2029-06-30; 2029-07-31; 2029-08-31). `python3.14` y `python3.15` tienen las mismas
  fechas que 3.13; `nodejs26.x`, 2029-04-30. Pasar a 3.14/3.15 no alarga el soporte. El `INIT_START` muestra la
  versión de runtime.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/runtime-support-policy.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/runtimes-update.html

### 2.8 SnapStart
- Regla: aplica a Java 11+, Python 3.12+ y .NET 8+, solo en versiones publicadas. No a `nodejs24.x`.
- Porqué: restaura un snapshot de Init; exige cuidar unicidad, conexiones y datos temporales.
- Costo: en Python se cobra caché (mínimo 3 h) y cada restauración.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/snapstart.html

### 2.9 Capas
- Regla: hasta 5 capas; se fijan por ARN con versión; el contenido va a `/opt`; solo zip.
- Porqué: versiones inmutables; cambiar de versión es explícito.
- Nota: las capas deben ser de la región y de la arquitectura de la función; fijar la versión. El ARN vigente de
  Parameters & Secrets está en el parámetro público SSM `/aws/service/aws-parameters-and-secrets-lambda-extension/x86/latest`
  (o `arm64/latest`); se puede leer con `data "aws_ssm_parameter"` o copiarlo fijo de la tabla y subirlo a mano.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/chapter-layers.html ·
  https://docs.aws.amazon.com/systems-manager/latest/userguide/ps-integration-lambda-extensions.html

## 3. Concurrencia

### 3.1 Reservada
- Regla: la reservada es mínimo y máximo a la vez, sin costo. Sirve para proteger dependencias.
- Porqué: impide que la función agote la cuenta y que sature recursos aguas abajo. Se reserva hasta total - 100.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html

### 3.2 Provisionada
- Regla: entornos preinicializados para latencia estable; tiene costo.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html

## 4. Origen SQS

La cola, la DLQ y la Pipe están en la skill `aws-sqs-pipes`; aquí solo lo del lado de Lambda.

### 4.1 Visibilidad y timeout
- Regla: visibilidad >= 6 x timeout de la función (+ `MaximumBatchingWindowInSeconds`).
- Porqué: da margen para reintentos por throttling. Lambda valida timeout <= visibilidad al crear el ESM, pero no
  al cambiar el timeout después.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html

### 4.2 DLQ
- Regla: `maxReceiveCount` >= 5.
- Porqué: da a Lambda varias oportunidades antes de mandar a la DLQ (throttling también consume recepciones).
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html

### 4.3 Escalado y maximum concurrency
- Regla: si hay reservada, `maximum_concurrency` (2-1 000) <= reservada; reservada >= 5.
- Porqué: son ajustes independientes; sin el tope del ESM los pollers invocan más de lo que la reservada admite y
  hay throttling (backoff, mensajes retrasados). No se combina con provisioned mode.
- Datos: el ESM estándar arranca con 5 invocaciones, sube hasta 300 por minuto y llega a 1 250.
- Terraform: `scaling_config { maximum_concurrency = ... }` existe en `aws_lambda_event_source_mapping` del proveedor
  6.73 (solo para SQS; mínimo 2).
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html

### 4.4 Partial batch response
- Regla: `function_response_types = ["ReportBatchItemFailures"]` y devolver `{"batchItemFailures": [{"itemIdentifier": messageId}]}`.
- Éxito total: lista vacía o nula. Fallo total: JSON inválido, `itemIdentifier` vacío o nulo, o un id inexistente.
  Una excepción no capturada también falla todo el lote.
- Con esta opción Lambda no reduce el sondeo cuando hay fallos.
- Vigilar `NumberOfMessagesDeleted` (cae a 0 si se reporta mal) y `ApproximateAgeOfOldestMessage`.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html

### 4.5 Permisos
- Regla: `sqs:ReceiveMessage`, `sqs:DeleteMessage`, `sqs:GetQueueAttributes` (o `AWSLambdaSQSQueueExecutionRole`) y
  `kms:Decrypt` si la cola usa KMS.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html

## 5. VPC

### 5.1 Subredes, SG y ENI
- Regla: subredes privadas en 2 o más AZ; el mismo par subred+SG entre funciones comparte Hyperplane ENI.
- Datos: cada ENI soporta 65 000 conexiones; crear la ENI deja la función en `Pending` varios minutos; tras 14 días
  sin invocar pasa a `Inactive` y la siguiente invocación falla; quitar la VPC tarda hasta 20 min en borrar la ENI.
- Cuidado: no borres el rol antes de quitar la VPC, o la ENI queda huérfana.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html

### 5.2 Permisos EC2 y mínimo privilegio
- Regla: `AWSLambdaVPCAccessExecutionRole` (o sus 6 acciones EC2 sobre `*`); añade un deny con
  `lambda:SourceFunctionArn` para que el código no pueda usarlas.
- Porqué: los permisos del rol también los hereda el código.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html

### 5.3 Salidas
- Regla: en VPC solo hay acceso a lo que la VPC alcance; internet requiere NAT en subred pública y ruta desde la
  privada. Poner la función en subred pública no da IP pública.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html

## 6. Lambda Web Adapter

### 6.1 Montaje en zip
- Capa `arn:aws:lambda:<región>:753240598075:layer:LambdaAdapterLayerX86:30` (o `...Arm64:30`),
  `AWS_LAMBDA_EXEC_WRAPPER=/opt/bootstrap`, handler = script de arranque (`run.sh`). Versión 30 vigente el 2026-11-27.
- `run.sh` necesita LF y permiso de ejecución: arma el zip en Linux; un zip hecho en Windows lo pierde.
- Fuente: https://github.com/awslabs/aws-lambda-web-adapter

### 6.2 Variables AWS_LWA_*
| Variable | Default | Nota |
|---|---|---|
| `AWS_LWA_PORT` (o `PORT`) | 8080 | fijarlo al puerto de la app |
| `AWS_LWA_READINESS_CHECK_PATH` | `/` | una ruta de salud real de la app |
| `AWS_LWA_READINESS_CHECK_PROTOCOL` | `http` | dejar |
| `AWS_LWA_READINESS_CHECK_HEALTHY_STATUS` | `100-499` | con el default, un 404 cuenta como listo |
| `AWS_LWA_READINESS_CHECK_TIMEOUT_SECONDS` | sin límite (vacío, 0 o negativo) | fijarlo: al vencer, Init falla en vez de quedarse esperando |
| `AWS_LWA_ASYNC_INIT` | `false` | para arranques largos; se ignora con SnapStart y provisionada |
| `AWS_LWA_REMOVE_BASE_PATH` | ninguno | solo si la app no espera el prefijo |
| `AWS_LWA_INVOKE_MODE` | `buffered` | dejar: la HTTP API no tiene response streaming (`aws-api-gateway-http` §1); `response_stream` solo con Function URL |
| `AWS_LWA_ENABLE_COMPRESSION` | `false` | CloudFront ya puede comprimir |
| `AWS_LWA_ERROR_STATUS_CODES` | ninguno | p. ej. `500,502-504` para que cuenten como error de Lambda en la alarma |
| `AWS_LWA_POOL_IDLE_TIMEOUT_SECONDS` | 4 | dejar |
- Las variables sin prefijo (`READINESS_CHECK_*`, `REMOVE_BASE_PATH`, `ASYNC_INIT`, `HOST`) se quitan en 2.0; `PORT`
  sigue valiendo.
- Fuente: https://github.com/awslabs/aws-lambda-web-adapter

### 6.3 Alternativa: Lambda Web Functions (pregunta abierta, no decidida)
- Qué es: tipo nuevo de Lambda para HTTP con servidores Node o Python estándar, endpoint HTTPS propio, varias
  peticiones concurrentes por entorno (64 por defecto, 1-128), escala a cero y conector de salida a VPC (uno por
  revisión; solo endpoints `HomeRegion`).
- Runtimes: `nodejs24.x` y `nodejs26.x` soportados; `python3.15` en preview (sin SLA). No admiten fijar versión de
  runtime. El README del Web Adapter la recomienda para apps web Node nuevas y mantiene el adapter para el resto.
- Límites: 2 vCPU y 2 GB por entorno, request timeout 30 s por defecto (3-900), Init 10 s, paquete 512 MB,
  variables 32 KB, cuota de cuenta de 2 000 vCPU arm64 por región.
- Acceso: endpoint con autenticación IAM o de la aplicación; para WAF o dominio propio, CloudFront delante. Sin
  PrivateLink.
- Precio (us-east-1, arm): 0,30 USD por millón de peticiones, 0,0000276944 USD por vCPU-s de CPU activa y
  0,0000036667 USD por GB-s de memoria mientras existe el entorno.
- Terraform: el proveedor 6.73 ya trae `aws_lambdaweb_function`, `aws_lambdaweb_function_revision`,
  `aws_lambdaweb_function_endpoint` y `aws_lambdacore_network_connector`.
- Si ya hay HTTP API y un autorizador de origen delante de un backend con Web Adapter, migrar los reemplaza: plantéalo
  como pregunta al usuario, no como cambio.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/web-functions.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/web-functions-runtimes.html ·
  https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html ·
  https://aws.amazon.com/lambda/pricing/

## 7. Extensión AWS Parameters and Secrets

### 7.1 Uso
- HTTP en `localhost:2773`, cabecera `X-Aws-Parameters-Secrets-Token` con el token de sesión. Rol con
  `secretsmanager:GetSecretValue` sobre el ARN (y `kms:Decrypt` si la clave es propia).
- La guía recomienda obtener el token del proveedor de credenciales del SDK dentro del handler (funciona también
  con SnapStart). Tomar `AWS_SESSION_TOKEN` del entorno al arrancar es válido mientras no haya SnapStart, que Node 24
  no tiene.
- Fuentes: https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html ·
  https://docs.aws.amazon.com/systems-manager/latest/userguide/ps-integration-lambda-extensions.html

### 7.2 Variables
| Variable | Default |
|---|---|
| `PARAMETERS_SECRETS_EXTENSION_HTTP_PORT` | 2773 |
| `PARAMETERS_SECRETS_EXTENSION_CACHE_ENABLED` | TRUE |
| `PARAMETERS_SECRETS_EXTENSION_CACHE_SIZE` | 1000 |
| `SECRETS_MANAGER_TTL` | 300 s (0-300; 0 = sin caché) |
| `PARAMETERS_SECRETS_EXTENSION_LOG_LEVEL` | INFO |
| `PARAMETERS_SECRETS_EXTENSION_MAX_CONNECTIONS` | 3 |
| `SECRETS_MANAGER_TIMEOUT_MILLIS` | 0 (sin timeout) |

### 7.3 Rotación
- Regla: con rotación, baja el TTL o pide la etiqueta (`versionStage=AWSCURRENT` o `AWSPREVIOUS`).
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html

## 8. Costo

- Event Functions (us-east-1): 0,20 USD por millón de peticiones; x86 0,0000166667 USD/GB-s (primer tramo); capa
  gratis de 1 M peticiones y 400 000 GB-s al mes; provisionada 0,0000041667 USD/GB-s. arm64 0,0000133334 USD/GB-s
  sale de un ejemplo (la tabla x86/Arm no se renderizó).
- Fuente: https://aws.amazon.com/lambda/pricing/

## 9. Seguridad y vigilancia
- Security Hub CSPM tiene controles de Lambda; GuardDuty Lambda Protection vigila la red de las funciones.
- Cost Anomaly Detection detecta invocaciones anómalas (puede tardar hasta 24 h).
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html
