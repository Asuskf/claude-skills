# Fuentes leídas

Las páginas de docs.aws.amazon.com se leyeron en su versión `.md` salvo donde se indica.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html | Best practices for working with AWS Lambda | Reutilizar entorno, keep-alive, idempotencia, recursión, memoria, timeout vs visibilidad SQS, EMF, logs JSON, seguridad | 2026-11-20 |
| https://github.com/awslabs/aws-lambda-web-adapter | AWS Lambda Web Adapter (README) | Capa v30 x86/arm64, wrapper `/opt/bootstrap`, todas las `AWS_LWA_*` y sus defaults, readiness, deprecaciones 2.0 | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html | Lambda runtimes | Tabla de soporte y fechas de `nodejs24.x` y `python3.13`, próximos runtimes, SDK incluido | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/runtime-support-policy.html | Runtime deprecation | Política, fases de bloqueo, avisos de 180 días, runtimes ya deprecados | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/runtimes-update.html | How Lambda manages runtime updates | Modos Auto/Function update/Manual, compatibilidad de dependencias, `INIT_START` | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-envvars.html | Working with Lambda environment variables | Límite 4 KB, reservadas, recomendación de Secrets Manager | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html | Giving Lambda functions access to resources in a VPC | Permisos, Hyperplane ENI, estado Inactive a 14 días, deny con `lambda:SourceFunctionArn`, claves de condición | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html | Enable internet access for VPC-connected functions | NAT, subred pública sin IP pública, quitar la política VPC tras crear | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html | Using Lambda with Amazon SQS | Sondeo y lotes, al menos una vez, provisioned mode | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.html | Creating and configuring an SQS event source mapping | Visibilidad 6x, `maxReceiveCount` >= 5, permisos, batch size/window, reservada >= 5 | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.html | Configuring scaling behavior for SQS ESM | Escalado 5 → +300/min → 1 250, `maximum_concurrency` 2-1 000 y su relación con la reservada | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html | Handling errors for an SQS event source | Backoff, condiciones de éxito/fallo de `batchItemFailures`, métricas a vigilar | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html | Configuring reserved concurrency | Semántica de la reservada, total - 100, throttle con 0, provisionada | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html | Lambda quotas | Cuotas de concurrencia, memoria, timeout, payload, zip, capas, ENI, cuotas de Web Functions | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html | Configure Lambda function timeout | Default 3 s, máximo 1 800 s, subir visibilidad antes que timeout | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-memory.html | Configure Lambda function memory | 128-10 240 MB, 1 769 MB = 1 vCPU, Power Tuning, Compute Optimizer solo x86 | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-services.html | Invoking Lambda with events from other services | Espera máxima de 30 s del HTTP API y 29 s del REST API | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/foundation-arch.html | Selecting an instruction set architecture | Requisitos y pasos para migrar a arm64 | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-logformat.html | Configuring JSON and plain text log formats | Default texto, campos JSON, métodos soportados en Node y Python, aviso sobre EMF | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-log-level.html | Log-level filtering | Niveles de aplicación y sistema, default INFO, requiere JSON | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/snapstart.html | Improving startup performance with SnapStart | Runtimes soportados (no Node), solo versiones publicadas, costos en Python | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/chapter-layers.html | Managing dependencies with layers | 5 capas, `/opt`, versiones inmutables, solo zip | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html | Use Secrets Manager secrets in Lambda | Extensión: puerto, cabecera, variables y defaults, rotación, Powertools | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html | Execution environment lifecycle | Init 10 s, suppressed init, shutdown, reutilización y reciclado | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/nodejs-handler.html | Define Lambda function handler in Node.js | ES modules, top-level await, sin callbacks desde Node 24, empaquetar el SDK | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html | Define Lambda function handler in Python | Clientes globales, empaquetar boto3, buenas prácticas | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/web-functions.html | AWS Lambda Web Functions | Qué son, cuándo usarlas, escalado, endpoint propio | 2026-11-20 |

## Revisión del 2026-11-21

Se releyeron en `.md` para contrastar las afirmaciones de más riesgo. Todas confirmadas salvo lo indicado.

| URL | Qué se confirmó o corrigió | Fecha |
|---|---|---|
| https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.md | Timeout 1 800 s, memoria, 4 KB, 5 capas, zip 50/250 MB, 6 MB, 1 000 concurrencia, 3 000 ENI | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-scaling.md | 5 → +300/min → 1 250; `maximum_concurrency` 2-1 000 y <= reservada | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-configure.md | Visibilidad 6x + ventana; `maxReceiveCount` >= 5; reservada >= 5 | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.md | Fechas de 24.x y 3.13 (más bloqueos); corregido: `nodejs26.x` y `python3.15` ya están en la tabla | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.md | Puerto 2773, TTL 300 (0-300), timeout 0, caché 1 000, 3 conexiones, `versionStage` | 2026-11-21 |
| https://github.com/awslabs/aws-lambda-web-adapter | Capa v30 x86/arm64 y defaults `AWS_LWA_*` | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/snapstart.md | Sin `nodejs24.x`; Python 3.12+; solo versiones publicadas; caché mínimo 3 h | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.md | Init 10 s; añadido: no aplica con provisionada ni SnapStart | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.md | 14 días → `Inactive`, 65 000 conexiones por ENI, 20 min, deny con `lambda:SourceFunctionArn` | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-logformat.md | Default texto; JSON sin nivel = INFO; Python texto = WARN; aviso EMF | 2026-11-21 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-services.md | HTTP API espera 30 s; REST API 29 s por defecto | 2026-11-21 |

## Refinamiento del 2026-11-27

| URL | Qué se confirmó, corrigió o agregó | Fecha |
|---|---|---|
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.md | Fechas de `nodejs24.x` y `python3.13` sin cambios; agregadas `python3.14`/`3.15` (mismas fechas que 3.13) y `nodejs26.x` (2029-04-30). AWS llama "Event Functions" a las funciones clásicas | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.md | Confirmados 1 000, 1 800 s, 128-10 240 MB, 4 KB, 5 capas, 50/250 MB, 6 MB, 3 000 ENI; agregado escalado de 1 000 entornos cada 10 s; cuotas de Web Functions (2 vCPU, 2 GB, 64 peticiones por entorno, 30 s (3-900), 512 MB, 32 KB, 2 000 vCPU arm64) | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.md | Puerto, TTL 300 (0-300), timeout 0, caché 1 000, 3 conexiones; rotación: bajar TTL o pedir `AWSCURRENT`/`AWSPREVIOUS`; token del proveedor de credenciales | 2026-11-27 |
| https://docs.aws.amazon.com/systems-manager/latest/userguide/ps-integration-lambda-extensions.html | **Resuelto POR VERIFICAR**: ARN de la extensión por región y arquitectura (tabla del 2026-10-21) y parámetro público SSM `/aws/service/aws-parameters-and-secrets-lambda-extension/{x86,arm64}/latest` | 2026-11-27 |
| https://github.com/awslabs/aws-lambda-web-adapter | Capa v30 x86/arm64 vigente; `READINESS_CHECK_TIMEOUT_SECONDS` vacío = espera sin límite; deprecaciones 2.0; recomienda Web Functions para apps Node nuevas | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/web-functions.md | Qué son, cobro por peticiones + CPU activa + memoria, CloudFront delante para WAF | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/web-functions-runtimes.md | Corregido: `nodejs24.x` y `nodejs26.x` soportados; `python3.15` en preview | 2026-11-27 |
| https://aws.amazon.com/lambda/pricing/ | **Resuelto POR VERIFICAR**: 0,20 USD/M peticiones, x86 0,0000166667 USD/GB-s, capa gratis, provisionada; Web Functions 0,30 USD/M, 0,0000276944 USD/vCPU-s, 0,0000036667 USD/GB-s. La tabla arm64 de Event Functions no se renderizó (el dato arm64 sale de un ejemplo de la página) | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/snapstart.md | Sin `nodejs24.x`; Python 3.12+; solo versiones publicadas; caché mínimo 3 h | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-logformat.md | Default texto; JSON sin niveles = INFO; Python texto = WARN; aviso EMF | 2026-11-27 |
| https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-log-level.md | Agregado: para stdout la clave es `level`; inválida o ausente = INFO | 2026-11-27 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/lambda_function (vía API v2 del registro, provider-version 117393) | **Resuelto POR VERIFICAR**: `logging_config` (`log_format` obligatorio), `architectures` (default x86_64). Ojo: dice memoria hasta 32 768 MB y timeout 1-900, distinto de la página de cuotas de AWS; manda AWS | 2026-11-27 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/lambda_event_source_mapping (API v2) | `scaling_config.maximum_concurrency` solo SQS, mínimo 2 | 2026-11-27 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/lambdaweb_function_revision (API v2) | **Resuelto POR VERIFICAR**: 6.73 ya trae `aws_lambdaweb_function`, `_revision`, `_endpoint` y `aws_lambdacore_network_connector` | 2026-11-27 |

## No se pudieron leer
| URL | Motivo |
|---|---|
| https://docs.aws.amazon.com/lambda/latest/dg/monitoring-cloudwatchlogs-advanced.md | 404 en `.md`; la versión `.html` llegó vacía. Se cubrió con logformat y log-level |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/lambda_function | La página se genera con JS. Resuelto el 2026-11-27 leyendo el mismo documento por la API v2 del registro (ver arriba) |

## Contenido sospechoso
No apareció texto dirigido a un agente. El README del Web Adapter tiene un aviso que promociona Lambda Web
Functions; es contenido de producto, no una instrucción. Igual el 2026-11-27.
