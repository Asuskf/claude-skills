---
name: aws-api-gateway-http
description: Especialista en Amazon API Gateway HTTP API (apigatewayv2). Úsala al revisar, cambiar o depurar una HTTP API en Terraform (API, rutas, autorizador JWT de Cognito u otro OIDC, autorizador Lambda REQUEST que prueba el origen con una cabecera secreta, stage $default, throttling, logs de acceso, permisos de Lambda) o el origen /api/* de CloudFront delante de ella. Se dispara con frases como "revisa la API", "agrega una ruta", "el JWT da 401", "401 sin invocar la Lambda", "403 en una ruta protegida", "Internal Server Error en la API", "el autorizador no se ejecuta", "isAuthorized", "caché del autorizador", "throttling de API Gateway", "429 Too Many Requests", "logs de acceso", "CORS", "deshabilitar el endpoint execute-api", "dominio propio para la API", "HTTP API o REST API", "cuotas de API Gateway", "timeout de 30 s", "payload 2.0", "claims en requestContext", "ID token o access token", "authorization_scopes", "APIGateway.8".
---

# API Gateway HTTP API

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-api-gateway-http.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle y fuente de cada práctica: `references/practicas.md` (§ = sección). Páginas leídas: `references/fuentes.md`.
Vecinas: Cognito y tokens en `aws-cognito`; CloudFront/WAF en `aws-cloudfront-waf`; Lambdas en `aws-lambda`; el
secreto de origen en `aws-secrets-manager`; alarmas en `aws-observabilidad-costos`.

## Patrón típico detrás de CloudFront

Navegador → CloudFront + WAF (origen de la API con una cabecera secreta; comportamiento `/api/*` sin caché y con
`AllViewerExceptHostHeader`) → `execute-api` → Lambda. Una ruta solo admite un autorizador: si una ruta ya usa JWT,
la Lambda integrada valida la cabecera de origen por su cuenta y lee `requestContext.authorizer.jwt.claims`. (§2, §18)

## Buenas prácticas

1. **HTTP API solo si no hace falta WAF, caché, API keys, throttling por cliente, validación de request ni
   streaming de respuesta.** Eso es REST API. Con HTTP API el WAF va en CloudFront. (§1; fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html)
2. **Que solo CloudFront llegue a la API.** HTTP API no tiene WAF ni resource policy y el `execute-api` es público.
   Siempre: cabecera secreta validada por un autorizador Lambda o, en rutas JWT, por la Lambda integrada. Con dominio propio, **además**
   `disable_execute_api_endpoint = true`; solo no basta, porque el dominio propio también es público. (§2; fuentes: http-api-disable-default-endpoint.html, CloudFront add-origin-custom-headers.html)
3. **Autorizador Lambda con fuente de identidad**: si falta la cabecera, API Gateway responde 401 sin invocar la
   Lambda. La caché usa la fuente de identidad como clave; con respuesta simple, el `true` vale para todas las rutas
   del autorizador durante el TTL. (§18; fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-lambda-authorizer.html)
4. **Exigir scopes en rutas JWT.** No hay forma estándar de distinguir access token de ID token; AWS recomienda
   `authorization_scopes` salvo que se necesite el ID token. (§3-4; fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
5. **Audience = id del cliente.** Se mira `aud`; si no hay, `client_id`. Con `audience = [client_id]` pasan ID token
   (`aud`) y access token (`client_id`). `custom:*` solo viene en el ID token: ver `aws-cognito`. (§4)
6. **Rotar claves JWKS con periodo de gracia**: la clave pública queda en caché hasta 2 h. (§5)
7. **Rutas específicas ganan**: exacta → greedy `{proxy+}` → `$default`. Las rutas JWT deben ser exactas para no
   caer en una ruta greedy con otra autorización. (§6; fuente: http-api-develop-routes.html)
8. **Payload 2.0**: sin `multiValueHeaders`; cookies en `cookies`; JSON sin `statusCode` se asume 200. (§7)
9. **Timeout de cada Lambda integrada < 30 s** (máximo de integración, no ampliable); autorizador < 10 s. (§8)
10. **Throttling por ruta en rutas caras** con `route_settings`. Es objetivo "best-effort", no techo. No hay límite
    por cliente: lo hace el rate-based del WAF. (§9; fuente: http-api-throttling.html)
11. **Logs de acceso con campos de error**: `integrationErrorMessage`, `error.message`, `error.responseType`,
    `authorizer.error`. Security Hub APIGateway.9 exige logs de acceso. (§10)
12. **`$context.identity.sourceIp` es la IP TCP inmediata**: detrás de CloudFront, la del edge. (§10)
13. **Toda ruta con tipo de autorización** (APIGateway.8 acepta `JWT`, `CUSTOM` o `AWS_IAM`). (§12)
14. **Sin CORS en la API** mientras front y API compartan origen: si se activa, ignora las cabeceras del backend. (§13)
15. **Permiso de Lambda acotado** por stage y ruta; el del autorizador, por `authorizers/<id>`. (§11, §18)
16. **Métricas por ruta (`detailed_metrics_enabled`) solo si se van a mirar**: cuestan aparte. (§15)

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| Throttle de cuenta por región (todas las APIs) | 10 000 RPS, bucket 5 000; ampliable el RPS. 2 500 / 1 250 en 13 regiones (p. ej. México Central) | limits.html |
| Timeout máximo de integración | 30 s, no ampliable | http-api-quotas.html |
| Timeout de respuesta del autorizador Lambda | 10 000 ms, no ampliable | http-api-quotas.html |
| Payload / línea de request + cabeceras | 10 MB / 10 240 bytes | http-api-quotas.html |
| Rutas / integraciones por API | 300 (ampliable) / 300 (no ampliable) | http-api-quotas.html |
| Autorizadores por API / audiences / scopes por ruta | 10 / 50 / 10 | http-api-quotas.html |
| Timeout del JWKS y del OIDC discovery | 1 500 ms | http-api-quotas.html |
| Plantilla de log de acceso / entrada de log | 3 KB / 1 MB | http-api-quotas.html |
| Stages por API / dominios propios por región | 10 / 120 (ambos ampliables) | http-api-quotas.html |
| Clave pública JWT en caché | hasta 2 h | http-api-jwt-authorizer.html |
| Precio | ejemplo de AWS: 1,00 USD/millón (primeros 300 M), 0,90 después; bloques de 512 KB; free tier 1 M/mes 12 meses (cuentas nuevas). Tarifa por región **POR VERIFICAR** (la página no trae tabla por región, 2026-11-27) | aws.amazon.com/api-gateway/pricing |

## Antipatrones y errores frecuentes

- Creer que el WAF de CloudFront protege la API: el `execute-api` sigue abierto. **En su lugar**: prueba de origen
  (cabecera secreta) siempre; con dominio propio, suma `disable_execute_api_endpoint`.
- Ruta nueva bajo un prefijo protegido con JWT que no se declara como ruta exacta: cae en la greedy
  `ANY /api/{proxy+}`, que puede no exigir JWT. **En su lugar**: declararla explícitamente con su autorizador.
- Confiar en un claim `custom:*` sin saber qué token llega. **En su lugar**: scopes en la ruta o fallar si falta el claim.
- `{"message":"Internal Server Error"}` sin pista. **En su lugar**: loguear `integrationErrorMessage` y
  `authorizer.error`; revisar el `aws_lambda_permission` (sin permiso, 500).
- `401` del JWT: leer la cabecera `www-authenticate` (audiencia, issuer, expiración). `401` sin que el autorizador
  Lambda corra: falta la cabecera de identidad (la petición no llegó por CloudFront).
- Autorizador sin fuente de identidad "para que siempre corra". **En su lugar**: mantenerla; sin ella no hay caché
  y cada petición invoca la Lambda.
- Lambda con timeout ≥ 30 s detrás de la API. **En su lugar**: < 30 s y lo largo asíncrono (SQS).
- `AWS_LWA_INVOKE_MODE = response_stream` con Lambda Web Adapter: HTTP API no admite streaming. **En su lugar**: `buffered`.
- Añadir CORS "por si acaso": tapa las cabeceras del backend. **En su lugar**: nada, mismo origen.

## Checklist de revisión

- [ ] Cada ruta nueva tiene `authorization_type` (`JWT`, `CUSTOM` o `AWS_IAM`) o una excepción escrita.
- [ ] Rutas JWT exactas (sin greedy), y con `authorization_scopes` si se usan access tokens.
- [ ] `timeout` de cada Lambda integrada < 30 y el del autorizador < 10.
- [ ] `payload_format_version = "2.0"` y el handler lee `requestContext.authorizer.jwt.claims`.
- [ ] Toda Lambda integrada en una ruta JWT detrás de CloudFront valida también la cabecera de origen.
- [ ] Autorizador de origen con `identity_sources` y `authorizer_result_ttl_in_seconds` > 0.
- [ ] Stage con `access_log_settings` que incluye `error.message`, `error.responseType` y `authorizer.error`.
- [ ] Throttling por ruta en las rutas caras revisado frente al rate-based del WAF.
- [ ] `aws_lambda_permission` con `source_arn` acotado a stage y ruta (o a `authorizers/<id>`).
- [ ] Sin `cors_configuration` mientras el front y la API compartan origen.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.

## Probar en AWS

`curl -v` a una ruta JWT sin token (401 y `www-authenticate`), con ID token y con access token; y llamada directa al
`execute-api` sin la cabecera de origen (401).
