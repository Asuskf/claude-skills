# Prácticas de API Gateway HTTP API, en detalle

Base de las URLs: `https://docs.aws.amazon.com/apigateway/latest/developerguide/` salvo que se indique otra.

## 1. Elegir HTTP API frente a REST API
- **Regla:** HTTP API solo cuando no hacen falta WAF asociado, caché, API keys, planes de uso, throttling por
  cliente, validación de request, transformación del body, X-Ray, logs de ejecución ni endpoint privado.
- **Porqué:** HTTP API trae menos funciones a cambio de menor precio. Sí tiene JWT, Lambda authorizer, IAM, CORS,
  despliegue automático, dominios propios y mutual TLS. Solo endpoint regional (no edge-optimized ni privado).
- **Cuándo cambiar:** si se necesita throttling por cliente o API keys para integraciones externas, toca REST API.
  REST API también admite hoy autorizador JWT, así que el cambio no obliga a dejar Cognito como JWT.
- La tabla de 2026-11-27 marca también **streaming de respuesta** solo en REST API. Una app con Lambda Web Adapter
  en modo `response_stream` no sirve detrás de esta API; dejar `buffered` (el default).
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html ·
  https://github.com/awslabs/aws-lambda-web-adapter)

## 2. Proteger el origen: que solo CloudFront llegue a la API
- **Regla:** exigir siempre una prueba de que la petición viene de CloudFront (opción B) y, si hay dominio propio,
  cerrar además el endpoint `execute-api` (opción A).
- **Porqué:** una HTTP API no admite WAF ni resource policies. Su endpoint por defecto es público. Quien conozca el
  `api-id` salta el WAF, el rate limit y las cabeceras de seguridad de CloudFront.
- **Cómo:**
  - Opción A: dominio propio regional para la API (certificado ACM en la región de la API, solo TLS 1.2),
    usarlo como origen de CloudFront y desactivar el endpoint por defecto. Con `auto_deploy` no hace falta
    redesplegar. Afecta a todos los stages. No basta sola: el dominio propio también es público y salta el WAF.
  - Opción B: cabecera personalizada con un secreto que CloudFront añade al origen; el backend o un autorizador
    Lambda rechaza lo que no la trae. Rotar el secreto. No se puede usar `Host`, `X-Amz-*`, `X-Edge-*`, etc.
  - En Terraform: `disable_execute_api_endpoint = true` en `aws_apigatewayv2_api` (verificado el 2026-11-21 en
    la doc del proveedor en github.com/hashicorp/terraform-provider-aws).
- **Opción B en la práctica:** la ruta greedy la exige con un autorizador Lambda (ver §18); una ruta JWT no puede
  llevar un segundo autorizador, así que su Lambda valida la cabecera en el handler. El valor sale de Secrets
  Manager y el validador acepta `AWSCURRENT` y `AWSPREVIOUS`; para rotar sin rechazos, también `AWSPENDING` (orden
  de pasos en `aws-secrets-manager`, practicas §6).
- Lo que la opción B no cierra: el `execute-api` sigue respondiendo (401/403). Esas peticiones pasan por el stage
  sin WAF delante; si cuentan contra el throttle del stage es **POR VERIFICAR** (la doc no lo dice).
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-disable-default-endpoint.html ·
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-custom-domain-names.html ·
  https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/add-origin-custom-headers.html ·
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-protect.html)

## 3. Autorizador JWT: cómo valida
- Toma el token de `identitySource` (solo el token o con prefijo `Bearer`).
- Verifica firma con la clave de `jwks_uri` del issuer. Solo algoritmos RSA. Cachea la clave hasta 2 h
  ("best-effort"); un fallo de caché añade latencia, más probable con poco tráfico.
- Claims: `kid` debe existir en el JWKS; `iss` igual al issuer; `aud` o, si no hay `aud`, `client_id`, igual a una
  audience; `exp` futuro; `nbf` e `iat` pasados; `scope`/`scp` con al menos un scope de la ruta si la ruta los pide.
- Pasa los claims a la integración en `requestContext.authorizer.jwt.claims` (payload 2.0).
- Issuer de Cognito: `https://cognito-idp.<región>.amazonaws.com/<userPoolId>`. En Terraform se arma con
  `aws_cognito_user_pool.endpoint`, que da ese host+ruta sin esquema.
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)

## 4. ID token vs access token
- **Regla:** decidir qué token autoriza la API y forzarlo. AWS recomienda exigir `authorization_scopes` en las
  rutas, salvo que se necesite el ID token.
- **Porqué:** no hay mecanismo estándar para distinguir ambos tokens. Con Cognito, el ID token trae `aud` = cliente
  y el access token trae `client_id` = cliente (y `aud` solo con resource binding). Con `audience = [client_id]`
  pasan los dos.
- **Consecuencia:** los atributos `custom:*` van en el ID token; el access token por defecto no los trae
  (`sub`, `cognito:groups`, `client_id`, `scope`, `token_use`, `username`...). Para meter un atributo propio en el
  access token hace falta el trigger pre token generation (planes Essentials o Plus). El ID token se distingue por
  `token_use = "id"`.
- **Opciones:** (a) usar ID token y que la Lambda compruebe `token_use == "id"` y falle si falta el claim `custom:*`;
  (b) usar access token con scope propio + pre token generation que añade el claim. La (b) es la recomendada.
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html ·
  https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-access-token.html ·
  https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-id-token.html)

## 5. Rotación de claves y 401
- Dar periodo de gracia al rotar claves: la vieja puede seguir en caché 2 h.
- Ante `401 {"message":"Unauthorized"}`, leer la cabecera `www-authenticate`: dice `invalid_token` y la causa
  (audiencia, etc.).
- (fuentes: http-api-jwt-authorizer.html · https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-troubleshooting-jwt.html)

## 6. Rutas y prioridad
- Ruta = método + ruta (`GET /pets`). `ANY` cubre los métodos no definidos. Greedy `{proxy+}` solo al final.
  `$default` atrapa lo que no encaja y recibe la ruta completa.
- Prioridad: coincidencia exacta de ruta y método → ruta con greedy → `$default`. Sin coincidencia: `Not Found`.
- Si no hay stage que coincida ni `$default` stage, responde `Not Found` y **no genera logs**.
- API Gateway decodifica los parámetros URL-encoded antes de pasarlos.
- **Consecuencia:** con rutas JWT exactas junto a una greedy `ANY /api/{proxy+}` con otra autorización, un método o
  subruta no declarado (`GET` en lugar de `POST`, una subruta nueva) cae en la greedy. Toda ruta protegida nueva se
  declara explícitamente.
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-routes.html)

## 7. Payload 2.0 y respuesta de la Lambda
- En CLI/CloudFormation/SDK/Terraform hay que fijar `payloadFormatVersion` (1.0 o 2.0).
- 2.0: sin `multiValueHeaders` ni `multiValueQueryStringParameters` (se unen con comas); campo `cookies`; `rawPath`
  no incluye el mapeo de un dominio propio (usar 1.0 y `path` si se necesita). Cabeceras en minúsculas.
- Respuesta 2.0: si la Lambda devuelve JSON válido sin `statusCode`, se asume 200, `application/json`, sin base64.
  Para controlar la respuesta: `statusCode`, `headers`, `body`, `isBase64Encoded`, `cookies` (cada una sale como
  `set-cookie`).
- Con Lambda Web Adapter, las cookies llegan en `cookies` y el adaptador las traduce. **POR VERIFICAR** que varias
  `Set-Cookie` lleguen bien (el README no lo documenta).
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html)

## 8. Timeout de integración
- Máximo 30 s, no ampliable. La Lambda debe terminar antes.
- El autorizador Lambda tiene su propio límite: 10 000 ms, no ampliable. El peor caso del autorizador (p. ej. releer
  un secreto con reintentos) debe quedar por debajo.
- Trabajo largo va asíncrono (SQS).
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html)

## 9. Throttling
- Token bucket. Límite de cuenta por región para todas las APIs (10 000 RPS, burst 5 000; en 13 regiones
  2 500/1 250, entre ellas México Central, Spain y Zurich). El RPS se puede ampliar; el burst no lo controla el
  cliente.
- Throttling por stage y por ruta (`route_settings`); no puede superar el de cuenta. Es objetivo, no techo.
- Excederlo da `429 Too Many Requests`; el cliente debe reintentar con espera.
- No existe throttling por cliente en HTTP API: el límite por IP lo hace el rate-based del WAF en CloudFront.
- **Cuándo:** límite menor en rutas que disparan trabajo caro (p. ej. crear una sesión de juego) o que el cliente
  sondea.
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-throttling.html ·
  https://docs.aws.amazon.com/apigateway/latest/developerguide/limits.html)

## 10. Logs de acceso
- AWS recomienda logs de acceso en todos los stages (Security Hub APIGateway.9, severidad media). HTTP API no tiene
  logs de ejecución ni envío a Firehose.
- Formato: hay plantillas CLF, JSON, XML y CSV. Máx. 3 KB de plantilla; entrada de log hasta 1 MB.
- Campos recomendados para depurar: `$context.integrationErrorMessage` (o `integration.error`),
  `$context.error.message`, `$context.error.responseType`, `$context.authorizer.error`,
  `$context.integration.integrationStatus` (status de Lambda, no del código), `$context.integration.status`,
  `$context.integrationLatency`, `$context.requestTime`, `$context.httpMethod`, `$context.routeKey`,
  `$context.status`, `$context.responseLength`, `$context.requestId`.
- Con autorizador Lambda, AWS pide incluir `$context.authorizer.error` para depurar: un 500 del autorizador (sin
  permiso o respuesta mal formada) solo se explica ahí.
- Claims útiles: `$context.authorizer.claims.sub` (no loguear correo: datos personales).
- `$context.identity.sourceIp` es la IP TCP inmediata: detrás de CloudFront es CloudFront.
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-logging.html ·
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-logging-variables.html ·
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-troubleshooting-lambda.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/apigateway-controls.html)

## 11. Permisos de invocación de Lambda
- Con Terraform hay que crear el permiso a mano. Formato de `source-arn`:
  `arn:aws:execute-api:<región>:<cuenta>:<api-id>/<stage>/<método>/<ruta>`.
- Acotar por stage y ruta reduce quién puede invocar cada función.
- Si falta el permiso, la API responde `Internal Server Error` y el log lo muestra en `integrationErrorMessage`.
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-troubleshooting-lambda.html)

## 12. Autorización en todas las rutas
- AWS recomienda un autorizador en todas las rutas (Security Hub APIGateway.8, severidad media). El control falla
  solo si la ruta no tiene tipo; acepta `AWS_IAM`, `CUSTOM` o `JWT`.
- Opciones: JWT, Lambda authorizer (respuesta en ≤ 10 000 ms), IAM.
- Un autorizador `CUSTOM` que solo prueba el origen hace pasar APIGateway.8, pero no identifica al usuario: eso lo
  tiene que hacer el backend.
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/apigateway-controls.html)

## 13. CORS
- Con CORS configurado, API Gateway responde solo los preflight `OPTIONS` y **ignora** las cabeceras CORS del
  backend. Necesita cabecera `origin` (y `Access-Control-Request-Method` en `OPTIONS`).
- Con `$default` y autorizador, añadir `OPTIONS /{proxy+}` sin auth.
- Si SPA y API comparten origen en CloudFront, no hace falta CORS: no activarlo.
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-cors.html)

## 14. Stages y despliegue
- `$default` se sirve desde la raíz de la URL. Sin `auto_deploy`, los cambios necesitan un deployment.
- Sin stage `$default` ni stage coincidente: `Not Found` y sin logs.
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-stages.html)

## 15. Métricas
- Métricas: `4xx`, `5xx`, `Count`, `IntegrationLatency`, `Latency`, `DataProcessed`; periodos de 1 min;
  retención 15 meses. Dimensiones `ApiId`, `ApiId+Stage`; por ruta solo con métricas detalladas (cargo extra).
- Además de la alarma de 5xx, valorar alarma de 4xx (detecta tokens caducados o 429 masivos) y de `Latency` p99
  cerca de 30 s.
- (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-metrics.html)

## 16. Dominio propio
- Solo regional para HTTP API; TLS mínimo 1.2. Certificado en ACM de la misma región (CloudFront usa us-east-1,
  la API usa su región). Requiere registro DNS. Ojo con pinning de certificados ACM.
- Cuota: 120 dominios propios por cuenta y región (ampliable).
- Security Hub APIGateway.11 marca como FAILED los dominios de HTTP API (las políticas TLS 1.3 recomendadas no
  aplican a HTTP API); se suprime con justificación.
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-custom-domain-names.html ·
  https://docs.aws.amazon.com/securityhub/latest/userguide/apigateway-controls.html)

## 17. Costos
- Se paga por llamada recibida y por datos salientes. Las peticiones se miden en bloques de 512 KB (una subida de
  4,5 MB cuenta como 9).
- Ejemplo de AWS: 1,00 USD por millón los primeros 300 M y 0,90 USD después. Tarifa por región **POR VERIFICAR**
  (releída el 2026-11-27: la página sigue sin tabla por región para HTTP API ni tarifa propia de transferencia).
- Free tier: 1 M de llamadas HTTP API al mes durante 12 meses, solo para clientes nuevos. Desde el 2025-07-15 las
  cuentas nuevas reciben además hasta 200 USD en créditos; la página no aclara si ambos se suman.
- (fuente: https://aws.amazon.com/api-gateway/pricing/)

## 18. Autorizador Lambda (REQUEST) de la prueba de origen
- **Regla:** fuente de identidad en la cabecera, respuesta simple, caché con TTL y permiso de invocación acotado al
  autorizador.
- **Porqué:**
  - Con fuente de identidad, si la petición no la trae, API Gateway responde `401` **sin invocar** la Lambda.
  - La caché usa la fuente de identidad como clave y exige al menos una. Por defecto, la respuesta cacheada vale
    para todas las rutas que usan el autorizador; para separarlas, sumar `$context.routeKey` a la identidad.
  - Con respuesta simple (`{"isAuthorized": bool}`), el resultado cacheado permite o niega todo lo que coincide.
  - Sin permiso para invocar, o con respuesta mal formada: `500`. Se diagnostica con `$context.authorizer.error`.
  - El permiso de Lambda usa `source-arn` `arn:aws:execute-api:<región>:<cuenta>:<api-id>/authorizers/<id>`.
- **Consecuencia de la caché:** un valor revocado puede seguir aceptado hasta el TTL en la API, además de lo que
  tarde la segunda rotación. Cada valor falso distinto sí invoca la Lambda (cuesta una invocación); la falta de
  cabecera no.
- (fuentes: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-lambda-authorizer.html ·
  https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-quotas.html)
