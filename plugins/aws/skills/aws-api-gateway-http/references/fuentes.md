# Fuentes leídas

Todas leídas completas el 2026-11-20 (versión `.md` de docs.aws.amazon.com cuando existe).
Base: `https://docs.aws.amazon.com/apigateway/latest/developerguide/`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api.html | API Gateway HTTP APIs | Alcance de HTTP API, OIDC/OAuth 2.0, CORS y despliegue automático | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html | Choose between REST APIs and HTTP APIs | Tabla de funciones: sin WAF, caché, API keys, throttling por cliente, validación, X-Ray ni endpoint privado | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-routes.html | Create routes for HTTP APIs | Greedy `{proxy+}`, `ANY`, `$default`, prioridad de rutas, `Not Found` sin logs | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html | Create AWS Lambda proxy integrations for HTTP APIs | Diferencias 1.0/2.0, estructura del evento, `cookies`, respuesta inferida | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations.html | Create integrations for HTTP APIs | Tipos de integración (índice) | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html | Control access to HTTP APIs with JWT authorizers | Flujo de validación, `aud`/`client_id`, scopes, caché de JWKS 2 h, issuer de Cognito | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-troubleshooting-jwt.html | Troubleshooting HTTP API JWT authorizers | Cabecera `www-authenticate` para diagnosticar 401 | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control.html | Control and manage access to HTTP APIs | Opciones de autorización; recomendación de autorizador en todas las rutas | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-throttling.html | Throttle requests to your HTTP APIs | Token bucket, best-effort, throttling por stage y por ruta, 429 | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/limits.html | Amazon API Gateway quotas | 10 000 RPS / burst 5 000 por cuenta y región; regiones con 2 500/1 250 | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html | Quotas for configuring and running an HTTP API | Timeout 30 s, payload 10 MB, cabeceras 10 240 B, rutas, autorizadores, JWKS 1 500 ms, plantilla de log 3 KB | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-logging.html | Configure logging for HTTP APIs | Recomendación de logs en todos los stages, permisos, formatos CLF/JSON/XML/CSV | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-logging-variables.html | Customize HTTP API access logs | Variables `$context.*` (errores, autorizador, latencias, sourceIp = TCP inmediata) | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-troubleshooting-lambda.html | Troubleshooting HTTP API Lambda integrations | `integrationErrorMessage`, `error.message`, formato de `source-arn` del permiso | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-cors.html | Configure CORS for HTTP APIs | Preflight automático, se ignoran cabeceras CORS del backend, `OPTIONS /{proxy+}` | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-disable-default-endpoint.html | Disable the default endpoint for HTTP APIs | Desactivar `execute-api`; afecta a todos los stages; con auto deploy no hay que redesplegar | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-custom-domain-names.html | Custom domain names for HTTP APIs | Solo regional, TLS 1.2, ACM en la región, DNS, pinning | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-protect.html | Protect your HTTP APIs | Solo throttling y mutual TLS como protecciones propias (índice) | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-stages.html | Stages for HTTP APIs | `$default` en la raíz, deployments y auto deploy | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-metrics.html | Monitor CloudWatch metrics for HTTP APIs | Métricas, dimensiones, métricas detalladas con cargo | 2026-11-20 |
| https://docs.aws.amazon.com/securityhub/latest/userguide/apigateway-controls.html | Security Hub CSPM controls for API Gateway | APIGateway.8 (autorización en rutas), .9 (logs de acceso V2), .11 (falla en dominios HTTP API) | 2026-11-20 |
| https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-access-token.html | Understanding the access token | Claims del access token; `client_id`, `aud` solo con resource binding; sin atributos custom por defecto | 2026-11-20 |
| https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-id-token.html | Understanding the identity (ID) token | ID token con `aud` = cliente, `token_use = id` y atributos `custom:*` | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/add-origin-custom-headers.html | Add custom headers to origin requests | Cabecera secreta para restringir el origen; cabeceras prohibidas; reenvío de `Authorization` | 2026-11-20 |
| https://aws.amazon.com/api-gateway/pricing/ | Amazon API Gateway Pricing | Ejemplo de precio HTTP API, bloques de 512 KB, free tier | 2026-11-20 |

## Revisión del 2026-11-21

Releídas para contrastar: http-api-quotas, http-api-jwt-authorizer, limits, http-api-develop-routes,
http-api-vs-rest, http-api-cors, http-api-throttling, http-api-logging-variables, http-api-disable-default-endpoint,
apigateway-controls (Security Hub), cognito access token y la página de precios. Páginas nuevas:

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/apigatewayv2_api.html.markdown | Resource aws_apigatewayv2_api (fuente de la doc del registry) | `disable_execute_api_endpoint`, `cors_configuration`, `api_endpoint`, `execution_arn` | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/apigatewayv2_stage.html.markdown | Resource aws_apigatewayv2_stage | `default_route_settings`, `route_settings` (`route_key`, throttling, `detailed_metrics_enabled`), `access_log_settings` | 2026-11-21 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/apigatewayv2_route.html.markdown | Resource aws_apigatewayv2_route | `authorization_scopes` para rutas JWT | 2026-11-21 |

La web del registry (registry.terraform.io) necesita JavaScript; se usó el markdown fuente del repo del proveedor.

Contenido sospechoso: ninguna página leída trae instrucciones dirigidas a un agente.

## Refinamiento del 2026-11-27

Releídas para contrastar: http-api-quotas, limits, http-api-jwt-authorizer, http-api-vs-rest, http-api-throttling,
http-api-logging-variables, http-api-custom-domain-names, http-api-disable-default-endpoint, apigateway-controls
(Security Hub) y la página de precios. Sin cambios en los datos ya confirmados. Nuevos: 13 regiones con 2 500/1 250
RPS; 120 dominios por región; HTTP API sin streaming de respuesta; APIGateway.8 acepta `CUSTOM`. Páginas nuevas:

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-lambda-authorizer.html | Control access to HTTP APIs with AWS Lambda authorizers | 401 sin invocar si falta la identidad; caché por fuente de identidad y para todas las rutas; respuesta simple; 500 sin permiso; `source-arn` `.../authorizers/<id>`; `$context.authorizer.error` | 2026-11-27 |
| https://github.com/awslabs/aws-lambda-web-adapter | Lambda Web Adapter (README) | Admite HTTP API; modos `buffered` y `response_stream`; no documenta el manejo de varias `Set-Cookie` (sigue POR VERIFICAR) | 2026-11-27 |

Contenido sospechoso: ninguno.
