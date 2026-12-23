# Prácticas de CloudFront + WAF, en detalle

Cada práctica: regla, porqué y fuente. Lecturas del 2026-11-20, revisadas el 2026-11-28. Resumido con palabras
propias.

## 1. Origen S3 con OAC

**Regla.** Usa OAC con `signing_behavior = "always"` y `signing_protocol = "sigv4"`; nunca OAI ni endpoint de sitio web.
**Porqué.** OAC admite SSE-KMS, todas las regiones y PUT/DELETE; OAI no. Solo con `always` la conexión CloudFront→S3
es siempre HTTPS; con `never` el bucket tendría que ser público. El endpoint de sitio web de S3 es un origen
personalizado y no admite OAC. AWS exige BucketOwnerEnforced en el bucket para OAC.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)

**Regla.** La política del bucket da `s3:GetObject` al principal `cloudfront.amazonaws.com` con condición
`AWS:SourceArn` igual al ARN de la distribución. Sin `s3:ListBucket`.
**Porqué.** Limita el acceso a esta distribución. Sin ListBucket, S3 responde 403 (no 404) a objetos inexistentes;
eso afecta las rutas SPA (ver 5).
(fuente: misma página)

**Regla.** Si el bucket web pasa a SSE-KMS, añade a la política de la CMK `kms:Decrypt`, `kms:Encrypt` y
`kms:GenerateDataKey*` para `cloudfront.amazonaws.com` con `AWS:SourceArn`. Coordinar con la skill
`aws-iam-kms-secrets`.
(fuente: misma página)

**Regla.** Al borrar, elimina la distribución antes que el bucket.
(fuente: misma página)

## 2. Políticas de caché, de origen y de cabeceras

**CachingOptimized** (`658327ea-…`): TTL mín 1 s, por defecto 86 400 s, máx 31 536 000 s; sin cookies ni query
strings en la clave; `Accept-Encoding` normalizado incluido (gzip y Brotli por separado). Con mín > 0, ignora
`no-cache`/`no-store` durante ese segundo mínimo.
**Implicación.** `index.html` queda hasta 24 h en el borde si S3 no envía `Cache-Control`. Sube `index.html` con
`Cache-Control: no-cache` (o max-age corto) y los assets con hash en el nombre con max-age largo; o invalida
`/index.html` en cada despliegue.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html)

**CachingDisabled** (`4135ea2d-…`): TTL 0, nada en la clave, sin compresión cacheada. Para contenido dinámico.
(fuente: misma)

**AllViewerExceptHostHeader** (`b689b0a8-…`): reenvía todas las cabeceras salvo `Host`, todas las cookies y query
strings, y añade cabeceras CloudFront de protocolo, TLS, dispositivo y ubicación. Pensada para API Gateway y Lambda
URLs, que necesitan su propio `Host`. Encaja con `/api/*`: la cookie de sesión y el `Authorization` del JWT llegan
al origen.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-origin-request-policies.html)

**Regla.** Si reenvías `Authorization` sin incluirlo en la clave de caché, el comportamiento no debe cachear
(`CachingDisabled` en `/api/*`).
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/add-origin-custom-headers.html)

**SecurityHeadersPolicy** (`67f7725c-…`): Referrer-Policy `strict-origin-when-cross-origin`, HSTS
`max-age=31536000`, `X-Content-Type-Options: nosniff` (siempre sobrescribe), `X-Frame-Options: SAMEORIGIN`,
`X-XSS-Protection: 1; mode=block`. Las demás respetan el valor del origen. No incluye CSP ni `includeSubDomains`.
Útil para una subruta Unity WebGL mientras no haya build: suele necesitar `'wasm-unsafe-eval'` y workers `blob:`, y su
CSP se define con el build.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-response-headers-policies.html)

**Política propia de la SPA** (ejemplo): CSP `default-src 'self'`, `script-src 'self'`, `frame-ancestors 'none'`, sin
`unsafe-*`; nosniff, `X-Frame-Options: DENY`, Referrer-Policy y HSTS de 63 072 000 s con `includeSubDomains`, todas
con `override = true`. Si la app ya tenía esas cabeceras en su servidor (p. ej. nginx), copiarlas.

**Regla.** Cada comportamiento necesita su propia `response_headers_policy_id`. Uno sin política no recibe ninguna
cabecera de CloudFront; solo las que ponga el origen.
**Porqué.** La política se asocia por comportamiento. Para cada cabecera de seguridad, `override = true` impone el
valor de la política; con `false` gana el del origen si lo trae, y si no lo trae CloudFront igual lo agrega. La CSP
admite hasta 1 783 caracteres. `remove_headers_config` quita cabeceras del origen, pero no `Server` (CloudFront pone
la suya) ni las de la lista prohibida (`Via`, `X-Amz-Cf-*`, `X-Amzn-RequestId`…).
**Para `/api/*`.** El HSTS de las páginas de la SPA ya cubre el mismo host en el navegador; el riesgo de no tener
política en `/api/*` es la defensa en profundidad de la API y de los clientes que solo hablan con `/api/*`.
Propuesta: política `api` con el mismo HSTS, nosniff, `DENY`, `Referrer-Policy: no-referrer` y CSP
`default-src 'none'; frame-ancestors 'none'`, todas con `override = true`.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-response-headers-policies.html)

## 3. Compresión (Unity WebGL)

**Regla.** `compress = true` + cache policy con gzip y Brotli.
**Condiciones** para que CloudFront comprima: cabecera `Accept-Encoding` con gzip/br; HTTP 1.1+; tamaño entre
1 000 y 10 000 000 bytes con `Content-Length` válido; `Content-Type` de la lista (incluye `application/wasm`,
`application/javascript`, `text/html`, `application/json`); estado 200, 403 o 404; sin `Content-Encoding` previo.
Es best-effort: con carga alta puede saltarse y cachear la versión sin comprimir.
**Implicación.** Los `.wasm` y `.data` de Unity suelen pasar de 10 MB (comprobar con el build). Esos no se
comprimen en el borde. Opción robusta: build Unity con compresión Brotli y subir cada archivo con
`Content-Encoding: br` y su `Content-Type` real (`application/wasm`, `application/javascript`,
`application/octet-stream`). CloudFront entrega tal cual lo que ya trae `Content-Encoding`.
**Ojo.** Si activas la compresión con objetos ya cacheados, no se recomprimen hasta invalidar.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/ServingCompressedFiles.html)

## 4. TLS, ACM y HTTP

**Regla.** Certificado ACM público en us-east-1, que cubra el alias en su SAN (exacto o comodín del mismo nivel).
RSA hasta 2048 desde ACM, o ECDSA P-256/P-384. ACM renueva solo.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html)

**Regla.** Usa `sni-only` (el modo `vip` cuesta extra y limita a TLSv1/SSLv3). Con el certificado por defecto
`*.cloudfront.net`, CloudFront fija la política en TLSv1 para distribuciones estándar.
**Políticas.** `TLSv1.2_2021`; disponibles `TLSv1.2_2025` (solo cifrados GCM) y `TLSv1.3_2025` (sin TLS 1.2: valorar
clientes antiguos). CloudFront admite intercambio de claves poscuántico (`X25519MLKEM768`, `SecP256r1MLKEM768`) solo
con TLS 1.3 (revisado 2026-11-28). Sin dominio la política es TLSv1: en producción usar siempre dominio propio.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html,
https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/secure-connections-supported-viewer-protocols-ciphers.html)

**Regla.** HTTP/3 exige TLS 1.3 y SNI en el cliente; HTTP/2 exige TLS 1.2 y SNI. Considera `http_version =
"http2and3"`.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html)

## 5. Rutas SPA

**Regla.** `default_root_object` solo se aplica a `/`, no a subrutas.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html)

**Regla.** Para rutas de la SPA sin extensión, CloudFront Function de viewer request (runtime JS 2.0) que añade
`/index.html` a URIs sin punto y `index.html` a las que acaban en `/`. Asóciala solo al comportamiento por defecto.
**Ojo.** El ejemplo oficial convierte `/app/x` en `/app/x/index.html`; para una SPA con enrutado en cliente
hay que reescribir a `/index.html` (y la subruta WebGL a su propio `index.html`). Ajustar y probar.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/example_cloudfront_functions_url_rewrite_single_page_apps_section.html)

**Alternativa y su riesgo.** `custom_error_response` 403/404 → `/index.html` con 200. Es de distribución, así que
también enmascara los 403/404 de la API. Los errores se cachean 10 s por defecto (mín. 1 s con origen S3); `sc-status`
en logs muestra el código cambiado.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-response-code.html,
https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html,
https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/GeneratingCustomErrorResponses.html)

## 6. Proteger el origen de la API

**Hecho.** HTTP API no tiene integración con WAF ni resource policies; REST API sí.
(fuente: https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html)

**Regla.** Impide que se llegue al origen sin CloudFront. Opciones:
- Cabecera de origen secreta (`origin { custom_header { name = "X-Origen-Secreto" … } }`) validada en el backend (o en
  un autorizador Lambda). CloudFront sobrescribe la cabecera si el cliente la manda. El valor va en Secrets Manager y
  se rota (no en el `.tf`). Si Terraform genera el valor, queda en el estado: `custom_header` no tiene argumento
  write-only. CloudFront no relee el secreto: al rotar, la cabecera se actualiza antes de promover el valor (orden
  con `AWSPENDING` y `AWSPREVIOUS` en `aws-secrets-manager`, practicas §6).
- Dominio propio para la API + `disable_execute_api_endpoint = true` (afecta a todas las stages). No basta solo, el
  dominio propio también es público; combinar con la cabecera.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/add-origin-custom-headers.html,
https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-disable-default-endpoint.html)

**Regla.** No se pueden añadir como cabecera de origen, entre otras: `Host`, `Cookie`, `Cache-Control`,
`Content-Length`, `Proxy-Authorization`, `Via`, `X-Real-Ip`, los `If-*`, ni nombres que empiecen por `X-Amz-` o
`X-Edge-`. Un nombre propio como `X-Origen-Secreto` sí vale.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/add-origin-custom-headers.html)

## 7. WAF: reglas gestionadas

**CRS** `AWSManagedRulesCommonRuleSet`, 700 WCU. Bloquea, entre otras: sin `User-Agent`; query > 2 048 B; cookie
> 10 240 B; **cuerpo > 8 KB**; URI > 1 024 B; LFI/RFI, XSS, SSRF de metadatos EC2; extensiones `.log`/`.ini`.
**Implicación.** POST de `/api/*` con JSON > 8 KB (integraciones que envían resultados grandes, formularios) se
bloquearán. Clientes sin `User-Agent` (scripts) también. Mitigar con scope-down o excluyendo
`SizeRestrictions_BODY`/`NoUserAgent_HEADER` para esas rutas.
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-baseline.html)

**KnownBadInputs** `AWSManagedRulesKnownBadInputsRuleSet`, 200 WCU: Log4j, deserialización Java, `Host` localhost,
PROPFIND, rutas explotables. Algunas reglas nuevas vienen en Count. **Admin protection** (100 WCU) solo si hay rutas
de administración expuestas.
(fuente: misma)

**Amazon IP reputation** `AWSManagedRulesAmazonIpReputationList`, 25 WCU: bloquea IPs maliciosas y de
reconocimiento; `AWSManagedIPDDoSList` viene en **Count**. Sin versionado. **Anonymous IP list** (50 WCU) bloquearía
VPN y hosting: no recomendada si hay usuarios con VPN corporativa.
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-ip-rep.html)

**Bot Control** `AWSManagedRulesBotControlRuleSet`, 50 WCU, cargo extra. Common: bots que se identifican; Targeted:
añade challenge/CAPTCHA y tokens (requiere integrar SDK en la SPA). `CategoryHttpLibrary` y
`SignalNonBrowserUserAgent` bloquearían llamadas de máquina a máquina. Si se activa: Common, scope-down a `/api/*` y
excluir las rutas de integraciones.
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-bot.html,
https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/WAF-one-click.html)

**Inspección de cuerpo.** En CloudFront, 16 KB por defecto, ampliable a 32/48/64 KB; solo se cobra extra la inspección de cuerpos > 16 KB. Lo que pase del límite
sigue la regla de oversize de cada regla.
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-setting-body-inspection-limit.html)

## 8. WAF: límite por tasa

- Ventana 60, 120, 300 (defecto) o 600 s; límite mínimo 10; acción cualquiera salvo Allow.
- Agregación por IP, por IP en cabecera, claves propias (+30 WCU cada una) o contar todo (exige scope-down).
- Es una estimación: aplica cerca del límite, con retraso habitual < 30 s; cambiar cualquier parámetro reinicia los
  contadores y puede pausar la limitación hasta un minuto.
- Cada uso de la regla tiene su propio contador.
**Diseño.** Un límite general sin scope-down cuenta también los assets estáticos (una SPA o un build WebGL son decenas de archivos) y
castiga a una organización con muchos usuarios tras una NAT. Recomendación: scope-down a `/api/*`, empezar en Count, medir y
fijar el valor. Un límite estricto aparte para la ruta de login, si el límite de intentos de la app vive en la memoria
de cada instancia de Lambda.

**Regla.** Un scope-down que filtra por ruta debe comparar la ruta normalizada: `text_transformation` `URL_DECODE` y
`NORMALIZE_PATH` (en ese orden) antes del `byte_match_statement`. Cada transformación suma 10 WCU.
**Porqué.** WAF compara el texto tal como llega. El origen (API Gateway y el router de la app) puede resolver
`/api/./auth/login` o `/api/x/../auth/login` a la misma ruta, que con `NONE` no coincide con el prefijo. Conviene
además que la app rechace rutas no normalizadas.
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-string-match.html)
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based.html,
https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-high-level-settings.html,
https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-caveats.html)

## 9. WAF: capacidad y precio

- Precio base cubre 1 500 WCU por ACL; máximo 5 000; por encima, 0,20 USD por millón de peticiones por cada 500 WCU.
- Ejemplo: 700 (CRS) + 200 (KnownBadInputs) + 25 (IP reputation) + rate-based con scope-down `STARTS_WITH` (2 + 2) +
  rate-based sin scope-down (2) = 931 WCU. Se asume que `NONE` no suma como transformación (POR VERIFICAR en la
  consola, que muestra la capacidad). Añadir Bot Control (+50), Anonymous IP (+50) o dos transformaciones (+20) sigue
  dentro.
- Hasta el 2027-01-31: 5 USD por ACL/mes, 1 USD por regla o grupo/mes (prorrateado por hora), 0,60 USD por millón de
  peticiones; +0,30 USD/millón por cada 16 KB de cuerpo inspeccionado sobre 16 KB. Con 1 ACL + 5 reglas ≈ 10 USD/mes
  fijos + peticiones.
- Desde el 2027-02-01 la página anuncia otro modelo: sin cargo por ACL ni por regla, y sin recargo por WCU ni por
  tamaño de cuerpo; sigue 0,60 USD por millón y se suman 0,01 USD/h por recurso asociado a un ACL (≈ 7,30 USD/mes por
  distribución o user pool). Agregar reglas deja de costar. Bot Control Common va incluido; Bot Control Targeted,
  ATP/ACFP, API Security y AI Security suman 5 USD/millón (leído el 2026-12-22).
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/aws-waf-capacity-units.html, https://aws.amazon.com/waf/pricing/,
https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based.html)

## 10. Probar y ajustar

**Regla.** Probar primero en staging; luego en producción con las reglas nuevas en Count; mirar logs
(`nonTerminatingMatchingRules`, `labels`), métricas y muestras; corregir falsos positivos con regla de allow previa,
scope-down, regla de etiqueta posterior o fijar versión del grupo; y solo entonces bloquear.
**Ojo.** Los cambios del WAF tardan de segundos a minutos en propagarse; durante ese tiempo conviven reglas viejas y
nuevas.
**Terraform.** Grupo entero en Count: `override_action { count {} }`. Una regla: dentro de
`managed_rule_group_statement`, un bloque `rule_action_override { name = "SizeRestrictions_BODY"
action_to_use { count {} } }` por regla (confirmado en el registry, proveedor 6.73).
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-testing.html,
https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-testing-activities.html,
https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/wafv2_web_acl)

## 11. Logs

**WAF.** Destinos: CloudWatch Logs, S3 o Firehose. En CloudWatch Logs el grupo debe llamarse `aws-waf-logs-…`, en
la misma región y cuenta que la ACL (us-east-1 para CloudFront). Se cobra aparte del WAF; la página de precios
menciona 500 MB de ingesta incluidos por millón de peticiones WAF. Se pueden redactar campos (p. ej. la cookie de
sesión o `Authorization`). Fijar retención (skill `aws-observabilidad-costos`).
(fuente: https://docs.aws.amazon.com/waf/latest/developerguide/logging.html,
https://docs.aws.amazon.com/waf/latest/developerguide/logging-destinations.html,
https://docs.aws.amazon.com/waf/latest/developerguide/logging-cw-logs.html)

**CloudFront.** Logs estándar v2 a CloudWatch Logs, Firehose (us-east-1) o S3, con selección de campos y formato
(JSON, w3c, Parquet en S3). Se configuran con `PutDeliverySource` / `PutDeliveryDestination` / `CreateDelivery` en
us-east-1 (en Terraform: `aws_cloudwatch_log_delivery_source` con `log_type = "ACCESS_LOGS"` y `resource_arn` de
la distribución, `aws_cloudwatch_log_delivery_destination` y `aws_cloudwatch_log_delivery`; confirmados en el
registry, que trae un ejemplo para CloudFront). Un solo delivery source por distribución. Sin cargo por habilitarlos.
El registro de cookies es opcional: dejarlo apagado si la cookie es de sesión.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/standard-logging.html,
https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html)

## 12. Route 53 y price class

**Route 53.** Solo zonas públicas. Alias A (y AAAA si IPv6) hacia la distribución; `evaluate_target_health = No`;
las consultas alias a recursos AWS no se cobran; el alias debe estar en los nombres alternativos de la distribución.
(fuente: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html)

**Price class.** Limita las ubicaciones de borde que sirven, no quién puede acceder. Por defecto CloudFront usa
todas. PriceClass_100 = EE. UU., México, Canadá, Europa, Israel y Türkiye. PriceClass_200 suma África, Oriente
Medio, Japón, Asia e India. Sudamérica (y Australia) solo en PriceClass_All. La salida a Sudamérica cuesta más
(≈ 0,110 frente a 0,085 USD/GB tras el primer TB gratis; HTTPS 0,0220 frente a 0,0100 USD/10 000). Si hay usuarios
en Sudamérica, comparar latencia y costo de PriceClass_All antes de decidir.
**Planes de tarifa plana.** Un plan por distribución (Free 0, Pro 15, Business 200 USD/mes; Premium desde 1 000
USD/mes con 50 TB y 500 M peticiones), sin cargos por exceso. Cubren la distribución, la web ACL con sus reglas
propias y gestionadas y sus peticiones, la ingesta en CloudWatch Logs de los logs estándar y del WAF (no su
almacenamiento ni consultas) y la zona de Route 53 si se adjunta. Para decidir:
- Exigen una web ACL asociada, que no se puede quitar sin volver a pago por uso.
- Reglas WAF por plan: 5 / 25 / 50 / 75. Con 3 grupos gestionados + 2 rate-based, Free queda al tope.
- **Response headers policy propia** (p. ej. una CSP) y origin request policies propias: solo Business y Premium.
  Free y Pro solo admiten las gestionadas. Con una CSP propia, el plan mínimo es **Business** (200 USD/mes).
- Bot Control Common: desde Business; Targeted no se admite en ningún plan.
- CloudFront Functions (reescritura SPA) en todos los planes; Lambda@Edge se cobra aparte.
- No admitidos: logs en tiempo real, rule groups propios (sí reglas sueltas), OAI y `ForwardedValues`.
Con el tráfico de un POC, pago por uso (≈ 10 USD/mes de WAF con 5 reglas, ≈ 7,30 USD/mes por recurso + peticiones desde
2027-02-01, más el primer TB gratis de CloudFront) sale más barato que Business. Revaluar si el tráfico crece o si se adopta Bot Control.
(fuente: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html,
https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/, https://aws.amazon.com/cloudfront/pricing/,
https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/flat-rate-pricing-plan.html)
