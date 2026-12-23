# Fuentes leídas

Todas leídas completas el 2026-11-20 (versión `.md` de docs.aws.amazon.com salvo donde se indica). Ninguna contenía
instrucciones dirigidas a un agente.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html | Restrict access to an Amazon S3 origin | OAC vs OAI, `always`, política con `AWS:SourceArn`, SSE-KMS, BucketOwnerEnforced, sin endpoint web | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-cache-policies.html | Use managed cache policies | IDs y TTL de CachingOptimized y CachingDisabled, aviso de TTL mínimo | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-origin-request-policies.html | Use managed origin request policies | AllViewerExceptHostHeader: qué reenvía, uso con API Gateway | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-managed-response-headers-policies.html | Use managed response headers policies | Cabeceras exactas de SecurityHeadersPolicy, sin CSP | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/ServingCompressedFiles.html | Serve compressed files | Condiciones de compresión, tamaño, tipos (wasm), Content-Encoding del origen | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/GeneratingCustomErrorResponses.html | Generate custom error responses | Índice; cobro de la página de error | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-response-code.html | Change response codes returned by CloudFront | Códigos permitidos, efecto en `sc-status` | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/custom-error-pages-expiration.html | Control how long CloudFront caches errors | 10 s por defecto, mínimo 1 s con S3 | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cnames-and-https-requirements.html | Requirements for using SSL/TLS certificates with CloudFront | ACM en us-east-1, tipos y tamaños de clave, SAN | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/secure-connections-supported-viewer-protocols-ciphers.html | Supported protocols and ciphers between viewers and CloudFront | Políticas TLS hasta TLSv1.3_2025 | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html | Distribution settings | Certificado por defecto = TLSv1, SNI, HTTP/2 y /3, default root object, logs, cookies | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/standard-logging.html | Configure standard logging (v2) | Destinos, API en us-east-1, un delivery source, precio | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/add-origin-custom-headers.html | Add custom headers to origin requests | Cabecera secreta para restringir el origen, lista prohibida, Authorization | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/example_cloudfront_functions_url_rewrite_single_page_apps_section.html | Add index.html to request URLs without a file name | Función de reescritura SPA | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/WAF-one-click.html | Enable AWS WAF for distributions | Modo monitor, Bot Control por categoría | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-baseline.html | Baseline rule groups | CRS (700 WCU, límites de tamaño), KnownBadInputs (200), Admin (100) | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-ip-rep.html | IP reputation rule groups | Amazon IP reputation (25, DDoSList en Count), Anonymous IP (50) | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based.html | Using rate-based rule statements | WCU 2 + 30 por clave, no anidable, scope-down | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-high-level-settings.html | Rate-based rule high-level settings | Ventanas, mínimo 10, acciones | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based-caveats.html | Rate-based rule caveats | Estimación, retraso < 30 s, reinicio al cambiar | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/aws-waf-capacity-units.html | Web ACL capacity units (WCUs) | 1 500 incluidas, máximo 5 000 | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/aws-managed-rule-groups-bot.html | AWS WAF Bot Control rule group | 50 WCU, Common vs Targeted, reglas que afectan clientes no navegador | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/logging.html | Logging AWS WAF protection pack traffic | Destinos y redacción | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/logging-destinations.html | AWS WAF logging destinations | Índice de destinos | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/logging-cw-logs.html | Sending web ACL traffic logs to CloudWatch Logs | Prefijo `aws-waf-logs-`, misma región, permisos | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-setting-body-inspection-limit.html | Considerations for managing body inspection | 16 KB por defecto, hasta 64 KB con cargo | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-testing.html | Testing and tuning your AWS WAF protections | Staging y Count antes de bloquear, propagación | 2026-11-20 |
| https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-testing-activities.html | Monitoring and tuning your AWS WAF protections | Campos de log, métricas, mitigación de falsos positivos | 2026-11-20 |
| https://aws.amazon.com/waf/pricing/ | AWS WAF Pricing | 5 USD/ACL, 1 USD/regla, 0,60 USD/millón, Bot Control, WCU extra (HTML; tablas incompletas) | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html | Choose between REST APIs and HTTP APIs | HTTP API sin WAF ni resource policies | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-disable-default-endpoint.html | Disable the default endpoint for HTTP APIs | `disable-execute-api-endpoint`, afecta todas las stages | 2026-11-20 |
| https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-to-cloudfront-distribution.html | Routing traffic to an Amazon CloudFront distribution | Alias A/AAAA, sin cargo, evaluate health No | 2026-11-20 |

Revisión del 2026-11-21: se releyeron las páginas de WAF (baseline, ip-rep, bot, rate-based, WCU, body inspection),
de CloudFront (compresión, cache policies, response headers, distribution settings, caché de errores, custom
headers) y la de precios de WAF; las cifras de la skill coinciden. Páginas nuevas:

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/ | Amazon CloudFront pay-as-you-go pricing | Regiones de cada price class, precio por GB y por peticiones, capa gratuita (HTML) | 2026-11-21 |
| https://aws.amazon.com/cloudfront/pricing/ | Amazon CloudFront Pricing | Planes de tarifa plana Free/Pro/Business/Premium (HTML) | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/wafv2_web_acl | aws_wafv2_web_acl (proveedor 6.73.0) | Sintaxis de `rule_action_override` / `action_to_use`, `association_config` (leído vía API v2 del registry) | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/cloudwatch_log_delivery | aws_cloudwatch_log_delivery (6.73.0) | Ejemplo de logs v2 de CloudFront con source/destination/delivery | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/cloudwatch_log_delivery_source | aws_cloudwatch_log_delivery_source (6.73.0) | `log_type = "ACCESS_LOGS"` para CloudFront, `resource_arn` | 2026-11-21 |

Refinamiento del 2026-11-28 (ninguna página contenía instrucciones dirigidas a un agente):

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/understanding-response-headers-policies.html | Understand response headers policies | Semántica de `override`, CSP ≤ 1 783 caracteres, cabeceras que no se pueden quitar | 2026-11-28 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/flat-rate-pricing-plan.html | CloudFront flat-rate pricing plans | Funciones por plan (response headers policy propia desde Business, reglas WAF 5/25/50/75, Bot Control), costos cubiertos, no admitidos, Premium 1 000 USD | 2026-11-28 |
| https://aws.amazon.com/waf/pricing/ | AWS WAF Pricing | Confirmados 5/1/0,60 USD hasta 2027-01-31; nuevo modelo desde 2027-02-01 sin cargo por ACL, regla, WCU ni cuerpo, con 0,01 USD/h por recurso protegido; recargo de cuerpo 0,30 USD/millón por 16 KB (HTML) | 2026-12-22 |
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/secure-connections-supported-viewer-protocols-ciphers.html | Supported protocols and ciphers between viewers and CloudFront | Sin políticas nuevas tras `TLSv1.3_2025`; poscuántico solo en TLS 1.3 | 2026-11-28 |
| https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-rate-based.html | Using rate-based rule statements | WCU = 2 + scope-down + 30 por clave propia | 2026-11-28 |
| https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-string-match.html | String match rule statement | WCU 2 para `STARTS_WITH`, +10 por transformación | 2026-11-28 |

No leídas o parciales:

| URL | Motivo |
|---|---|
| https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PriceClass.md | 404. Sustituida por la página de precios pay-as-you-go (2026-11-21) |
