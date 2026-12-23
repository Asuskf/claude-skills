---
name: aws-cloudfront-waf
description: Revisa, diseña o cambia el borde de una app en AWS con Terraform - CloudFront con OAC hacia un bucket web (SPA y, si hay, un WebGL como Unity en una subruta), /api/* hacia una HTTP API con una cabecera secreta de origen, response headers policies (CSP, HSTS), WAFv2 con reglas gestionadas y límites por IP, ACM en us-east-1 y Route 53. Úsala para "revisa CloudFront", "el WAF bloquea", "403 del WAF", "rate limit", "límite de login por IP", "403 al recargar una ruta de la SPA", "comprimir el WebGL", "Content-Encoding br", "CSP de la SPA", "wasm-unsafe-eval", "HSTS en la API", "cabeceras de seguridad", "response headers policy", "logs del WAF", "logs de CloudFront", "modo Count", "falsos positivos", "cuerpo de más de 8 KB", "WCU", "proteger el origen de la API", "cabecera secreta de origen", "certificado del dominio", "TLSv1.2_2021", "price class", "Sudamérica", "plan de tarifa plana", "Bot Control", "cuánto cuesta el WAF" o antes de tocar el módulo del borde.
---

# CloudFront + WAF

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-cloudfront-waf.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle, porqué y fuente de cada práctica: [references/practicas.md](references/practicas.md) (§ = sección).
Páginas leídas: [references/fuentes.md](references/fuentes.md). Atajos: `CF/` =
`https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/`, `WAF/` =
`https://docs.aws.amazon.com/waf/latest/developerguide/`.

Vecinas: la API, sus autorizadores y `disable_execute_api_endpoint` en `aws-api-gateway-http`; el secreto de la
cabecera de origen y su rotación en `aws-secrets-manager`; el bucket web en `aws-s3`; retención y costo de logs en
`aws-observabilidad-costos`.

## Arquitectura de referencia

| Pieza | Valor típico | Por qué |
|---|---|---|
| WAF | `aws_wafv2_web_acl`, `scope = CLOUDFRONT`, proveedor en us-east-1, `default_action allow` | El WAF de CloudFront vive en us-east-1 |
| Reglas gestionadas | CRS, KnownBadInputs, AmazonIpReputationList | Base OWASP + IPs maliciosas |
| Límites por IP | Uno estricto para login (scope-down a la ruta de auth, normalizada) y uno general | Un límite por instancia de Lambda no basta |
| Cabeceras de la SPA | Response headers policy propia: CSP estricta, nosniff, `DENY`, HSTS con `includeSubDomains`, `override` | Defensa en el borde |
| OAC | s3, `always`, sigv4; bucket privado (BPA + BucketOwnerEnforced), SSE-S3 | OAC lee sin tocar una CMK |
| Origen `api` | `execute-api`, `https-only`, TLSv1.2, `custom_header` secreta | Solo CloudFront llega a la API |
| Por defecto | origen `web`, `redirect-to-https`, `CachingOptimized`, política propia, `compress` | Estático cacheable |
| Subruta WebGL | igual, con `SecurityHeadersPolicy` o una CSP propia del build | Unity necesita wasm y workers `blob:` |
| `/api/*` | `https-only`, `CachingDisabled`, `AllViewerExceptHostHeader`, con su response headers policy | API dinámica; API GW exige su `Host` |
| TLS | ACM us-east-1, `sni-only`, `TLSv1.2_2021` o superior | Sin dominio, la política queda en TLSv1 |
| DNS | Alias A y AAAA, `evaluate_target_health = false` | Lo que indica Route 53 |

## Buenas prácticas

**Origen S3 y OAC** (§1)
1. OAC, no OAI, con `signing_behavior = "always"`; nunca el endpoint de sitio web de S3 (no admite OAC). (fuente: CF/private-content-restricting-access-to-s3.html)
2. Bucket `BucketOwnerEnforced` y política con `AWS:SourceArn` de la distribución, sin `s3:ListBucket`. (fuente: misma)
3. Si el bucket pasa a SSE-KMS, la política de la clave da `kms:Decrypt` a `cloudfront.amazonaws.com` con `AWS:SourceArn`. (fuente: misma)

**Caché, origen y cabeceras** (§2)
4. `CachingOptimized` para estático (TTL por defecto 24 h): sube `index.html` con `Cache-Control: no-cache` o invalídalo en cada despliegue. (fuente: CF/using-managed-cache-policies.html)
5. `CachingDisabled` + `AllViewerExceptHostHeader` para API Gateway; reenviar `Authorization` exige no cachear. (fuente: CF/using-managed-origin-request-policies.html, CF/add-origin-custom-headers.html)
6. Cada comportamiento lleva su response headers policy; uno sin política no recibe ninguna cabecera de seguridad. Para `/api/*`: HSTS, nosniff, `DENY` y CSP `default-src 'none'; frame-ancestors 'none'`. (fuente: CF/understanding-response-headers-policies.html)
7. Con `override = false` gana el valor del origen si lo trae; con `true`, el de la política. La CSP admite hasta 1 783 caracteres. (fuente: misma)
8. La gestionada `SecurityHeadersPolicy` no pone CSP ni `includeSubDomains`: sirve para una subruta WebGL hasta tener el build. (fuente: CF/using-managed-response-headers-policies.html)

**Compresión WebGL** (§3)
9. CloudFront comprime solo 1 000–10 000 000 bytes con `Content-Length` y tipos de una lista (incluye `application/wasm`). (fuente: CF/ServingCompressedFiles.html)
10. Lo que ya trae `Content-Encoding` se entrega tal cual: sube los `.br` de Unity con `Content-Encoding` y `Content-Type` reales. (fuente: misma)

**Rutas SPA** (§5)
11. `default_root_object` solo cubre `/`. Para rutas profundas, CloudFront Function de viewer request en el comportamiento por defecto (y otra para la subruta WebGL), no en `/api/*`. (fuente: CF/example_cloudfront_functions_url_rewrite_single_page_apps_section.html)
12. Evita `custom_error_response` global: aplica a toda la distribución (también a `/api/*`) y cachea errores 10 s. (fuente: CF/custom-error-pages-expiration.html)

**TLS, dominio y DNS** (§4, §12)
13. ACM en **us-east-1**, RSA 2048 o ECDSA P-256/P-384, con el alias en el SAN. (fuente: CF/cnames-and-https-requirements.html)
14. Sin dominio la política queda en TLSv1: en dev/prod usa dominio propio, `sni-only` y `TLSv1.2_2025` o `TLSv1.2_2021`. (fuente: CF/secure-connections-supported-viewer-protocols-ciphers.html)
15. Con IPv6, alias A **y** AAAA; las consultas alias no se cobran. (fuente: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html)

**Proteger el origen de la API** (§6)
16. La HTTP API no admite WAF: el WAF solo existe en CloudFront. Ciérrala con una cabecera secreta de origen y, con dominio, suma `disable_execute_api_endpoint` (ver `aws-api-gateway-http`). (fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html)

**WAF** (§7, §8, §10, §11)
17. Reglas nuevas primero en **Count** con tráfico real; grupo entero con `override_action { count {} }`, una regla con `rule_action_override`. (fuente: WAF/web-acl-testing-activities.html)
18. Falsos positivos: scope-down, regla de etiqueta posterior o excluir una regla, en vez de quitar el grupo. (fuente: misma)
19. CRS bloquea cuerpos > 8 KB (`SizeRestrictions_BODY`) y peticiones sin `User-Agent`: revisa qué tamaño acepta el backend. (fuente: WAF/aws-managed-rule-groups-baseline.html)
20. Rate-based: ventana 60–600 s, mínimo 10, aproximado (~30 s de retraso); cambiarlo reinicia los contadores. (fuente: WAF/waf-rule-statement-type-rate-based-caveats.html)
21. Un scope-down por ruta debe normalizar la URI (`URL_DECODE`, `NORMALIZE_PATH`; +10 WCU cada una) o `/api/./auth/` lo salta. (fuente: WAF/waf-rule-statement-type-string-match.html)
22. Logs del WAF en un grupo `aws-waf-logs-*` en us-east-1, redactando `cookie` y `authorization`. (fuente: WAF/logging-cw-logs.html)
23. Bot Control cuesta aparte; si se activa, nivel Common con scope-down a `/api/*` y sin las rutas de integraciones máquina a máquina. (fuente: WAF/aws-managed-rule-groups-bot.html)

**Observabilidad** (§11)
24. Logs estándar v2 de CloudFront con `aws_cloudwatch_log_delivery_source` (`ACCESS_LOGS`), `_destination` y `aws_cloudwatch_log_delivery` en us-east-1; sin registrar cookies. (fuente: CF/standard-logging.html)

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| WCU incluidas por web ACL / máximo | 1 500 / 5 000 | WAF/aws-waf-capacity-units.html |
| WCU: CRS / KnownBadInputs / IP reputation / rate-based | 700 / 200 / 25 / 2 + scope-down (+30 por clave propia) | WAF/aws-managed-rule-groups-*.html, rate-based |
| Coincidencia de texto | 2 (exacta, prefijo, sufijo) o 10 (contiene); +10 por transformación | WAF/waf-rule-statement-type-string-match.html |
| Inspección de cuerpo en CloudFront | 16 KB por defecto, hasta 64 KB | WAF/web-acl-setting-body-inspection-limit.html |
| Precio WAF hasta 2027-01-31 | 5 USD/ACL/mes + 1 USD/regla/mes + 0,60 USD/millón; +0,20 USD/millón por cada 500 WCU sobre 1 500 | https://aws.amazon.com/waf/pricing/ |
| Precio WAF desde 2027-02-01 | Sin cargo por ACL, regla, WCU ni cuerpo; 0,01 USD/h por recurso asociado (≈ 7,30 USD/mes) + 0,60 USD/millón; grupos premium +5 USD/millón (leído el 2026-12-22) | misma |
| Ejemplo: 1 ACL + 5 reglas | ≈ 10 USD/mes fijos + peticiones; desde febrero 2027 ≈ 7,30 USD/mes por recurso + peticiones | cálculo con las filas anteriores |
| Bot Control Common | Hasta 2027-01-31: 10 USD/ACL/mes + 1 USD/millón tras 10 M gratis; después, incluido en la tarifa base | https://aws.amazon.com/waf/pricing/ |
| CSP en una response headers policy | 1 783 caracteres | CF/understanding-response-headers-policies.html |
| PriceClass_100 | EE. UU., México, Canadá, Europa, Israel, Türkiye; **sin Sudamérica** | https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/ |
| CloudFront pago por uso | Gratis: 1 TB y 10 M peticiones al mes; luego ≈ 0,085 USD/GB (EE. UU./Europa), 0,110 (Sudamérica) | misma |
| Planes de tarifa plana | Free 0, Pro 15, Business 200, Premium desde 1 000 USD/mes; WAF y logs incluidos. Response headers policy propia solo desde **Business** (§12) | CF/flat-rate-pricing-plan.html |

## Antipatrones y errores frecuentes

- Pasar reglas gestionadas a Block sin fase Count. **En su lugar**: Count, logs y métricas, luego Block.
- `custom_error_response` 403→`/index.html` global: vuelve 200 los 403/404 de la API. **En su lugar**: CloudFront Function solo en los comportamientos estáticos.
- Un comportamiento nuevo sin `response_headers_policy_id`. **En su lugar**: asignar la política que corresponda (SPA, gestionada o la de API).
- Scope-down por ruta sin normalizar la URI. **En su lugar**: `URL_DECODE` + `NORMALIZE_PATH` en el `byte_match_statement`.
- Rate limit por IP único para toda la distribución. **En su lugar**: scope-down a `/api/*` y valor medido para NAT corporativa.
- Creer que el WAF protege la API con el `execute-api` abierto. **En su lugar**: cabecera secreta de origen comprobada en una prueba y, con dominio, `disable_execute_api_endpoint`.
- Subir el WebGL precomprimido sin `Content-Encoding`. **En su lugar**: subir cada archivo con su `Content-Encoding` y `Content-Type`.
- Certificado ACM en la región de la app. **En su lugar**: proveedor con alias en us-east-1.
- Cambiar el rate limit durante un ataque. **En su lugar**: bloquear por IP o etiqueta con una regla aparte.

## Checklist de revisión

- [ ] `aws_wafv2_web_acl` usa el proveedor de us-east-1 y `scope = "CLOUDFRONT"`.
- [ ] Toda regla nueva entró con `count {}` y hay logs o métricas antes de pasar a `block {}`.
- [ ] WCU totales < 1 500 (o el costo extra está aceptado hasta 2027-02-01).
- [ ] Existen `aws_wafv2_web_acl_logging_configuration` y `aws_cloudwatch_log_delivery*` en us-east-1, con retención.
- [ ] Cada `ordered_cache_behavior` tiene `response_headers_policy_id`; `/api/*` incluido.
- [ ] Todo scope-down por ruta lleva `URL_DECODE` y `NORMALIZE_PATH`.
- [ ] El origen de la API lleva su `custom_header` desde una variable sensible (sin valor literal).
- [ ] La CSP de la SPA no contiene `unsafe-inline` ni `unsafe-eval`.
- [ ] Rutas profundas de la SPA (y del WebGL) devuelven `index.html` sin tocar `/api/*`.
- [ ] Con dominio: ACM us-east-1, `sni-only`, política ≥ `TLSv1.2_2021`, alias A y AAAA.
- [ ] La política del bucket usa `AWS:SourceArn` de esta distribución.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.

## Qué no se prueba en un emulador

Reglas del WAF, rate limit, compresión, caché y cabeceras servidas solo se ven con tráfico de borde real en AWS. Sí se
puede comprobar en el plan o en una prueba que lea la configuración: la CSP de la política y que el origen de la API
envía la cabecera (sin imprimir el valor).
