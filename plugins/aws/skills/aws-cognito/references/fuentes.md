# Fuentes leídas

Leídas completas el 2026-11-20 (versión `.md` de docs.aws.amazon.com). Base:
`https://docs.aws.amazon.com/cognito/latest/developerguide/`. Las páginas del registry se leyeron por su API de
documentación (proveedor hashicorp/aws 6.73.0).

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| …/cognito-sign-in-feature-plans.html | User pool feature plans | Lite/Essentials/Plus, funciones por plan, Essentials por defecto, `UserPoolTier` | 2026-11-20 |
| …/user-pool-settings-attributes.html | Working with user attributes | Atributos propios permanentes, 50 máximo, SCIM, `WriteAttributes` por defecto todo escribible | 2026-11-20 |
| …/amazon-cognito-user-pools-using-the-access-token.html | Understanding the access token | Claims del access token, sin atributos propios, `aws.cognito.signin.user.admin`, vida 5 min-1 día | 2026-11-20 |
| …/amazon-cognito-user-pools-using-the-id-token.html | Understanding the ID token | Claims del ID token, `custom:*` como string, parseo seguro, cookie de 1 h | 2026-11-20 |
| …/amazon-cognito-user-pools-using-the-refresh-token.html | Refresh tokens | Vida 60 min-10 años, rotación y gracia ≤ 60 s, revocación, GlobalSignOut | 2026-11-20 |
| …/user-pool-lambda-pre-token-generation.html | Pre token generation Lambda trigger | V1/V2/V3, plan requerido, claims modificables | 2026-11-20 |
| …/user-pool-settings-mfa.html | Adding MFA to a user pool | Optional vs required, managed login no pide MFA opcional, passkeys, recuperación | 2026-11-20 |
| …/cognito-user-pool-settings-threat-protection.html | Advanced security with threat protection | Plus, audit dos semanas, MFA opcional, no limita tasa | 2026-11-20 |
| …/user-pool-email.html | Email settings for user pools | COGNITO_DEFAULT vs DEVELOPER, sandbox SES, política con SourceArn | 2026-11-20 |
| …/quotas.html | Quotas in Amazon Cognito | Cuotas RPS por categoría, recursos, vidas de token, 50 correos/día | 2026-11-20 |
| …/multi-tenant-application-best-practices.html | Building B2B multi-tenant applications | Modelos, cuotas compartidas, cookie compartida entre clientes | 2026-11-20 |
| …/custom-attribute-based-multi-tenancy.html | Custom-attribute multi-tenancy best practices | Atributo de tenant inmutable o solo lectura | 2026-11-20 |
| …/multi-tenancy-security-recommendations.html | Multi-tenancy security recommendations | Inmutable/solo lectura, correo verificado, el usuario no cambia criterios | 2026-11-20 |
| …/managing-security.html | Protecting user pools with threat protection | Lista de controles de seguridad del pool | 2026-11-20 |
| …/user-pool-security-best-practices.html | Security best practices for user pools | Registro público, secretos, PKCE, mínimo privilegio, tokens, scopes | 2026-11-20 |
| …/using-pkce-in-authorization-code.html | Using PKCE in authorization code grants | Flujo S256, verificador por login | 2026-11-20 |
| …/cognito-user-pools-managed-login.html | User pool managed login | Managed login vs clásica, branding por cliente, cookie 1 h, TLS 1.2, localización | 2026-11-20 |
| …/user-pool-lambda-migrate-user.html | Migrate user Lambda trigger | Fuentes del trigger, respuesta, no corre con SRP | 2026-11-20 |
| …/cognito-user-pools-import-using-lambda.html | Importing users with a user migration trigger | Activar USER_PASSWORD_AUTH, no loguear el evento, volver a SRP | 2026-11-20 |
| …/user-pool-settings-client-apps.html | Application-specific settings with app clients | Cliente público, solo code + PKCE, callbacks, permisos de atributos | 2026-11-20 |
| …/user-pool-settings-admin-create-user-policy.html | Configuring policies for user creation | `AllowAdminCreateUserOnly`, invitación | 2026-11-20 |
| …/cognito-user-pools-user-groups.html | Adding groups to a user pool | `cognito:groups` en ambos tokens, precedencia, límites | 2026-11-20 |
| …/amazon-cognito-user-pools-authentication-flow-methods.html | Authentication flows | SRP, USER_AUTH, passkeys (Essentials+, RP ID, 20 por usuario) | 2026-11-20 |
| …/user-pool-waf.html | Associate an AWS WAF web ACL with a user pool | Endpoints cubiertos, un ACL por pool, sin ATP, CAPTCHA y TOTP | 2026-11-20 |
| https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html | Control access to HTTP APIs with JWT authorizers | Validación `aud`/`client_id`, scopes para separar ID de access token | 2026-11-20 |
| https://aws.amazon.com/cognito/pricing/ | Amazon Cognito Pricing | Precios por MAU y capa gratuita por plan | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/cognito_user_pool | aws_cognito_user_pool | `user_pool_tier`, `admin_create_user_config`, `email_configuration`, `pre_token_generation_config`, `user_pool_add_ons`, schema | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/cognito_user_pool_client | aws_cognito_user_pool_client | `read/write_attributes`, `refresh_token_rotation`, `enable_token_revocation`, flujos | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/cognito_user_pool_domain | aws_cognito_user_pool_domain | `managed_login_version` 1 o 2 | 2026-11-20 |
| …/user-pool-settings-email-phone-verification.html | Configuring email or phone verification | Verificar el correo nuevo antes de aplicarlo, `AttributesRequireVerificationBeforeUpdate` | 2026-11-21 |
| https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_CreateUserPoolClient.html | CreateUserPoolClient | Revocación activa por defecto, sin branding no hay páginas, `RefreshTokenRotation`, `WriteAttributes` | 2026-11-21 |

Contenido sospechoso: ninguna página contenía instrucciones dirigidas al lector o a un agente.

Revisión del 2026-11-21: se releyeron quotas, pricing, feature plans, refresh token, atributos, email, el
autorizador JWT de API Gateway y el registry (hashicorp/aws 6.73.0, vía API). Sin contenido sospechoso.

Refinamiento del 2026-11-28: se releyeron pricing, quotas, feature plans y MFA, y el registry de hashicorp/aws
6.74.0 (publicado 2026-11-23) por su API (`aws_cognito_user_pool`, `_client`, `_domain`,
`aws_cognito_managed_login_branding`). Sin contenido sospechoso.

| URL | Qué se confirmó o tomó | Fecha |
|---|---|---|
| https://aws.amazon.com/cognito/pricing/ | Precios sin cambios; Lite tiene un segundo tramo de 0,0046 USD; Plus sin capa gratuita | 2026-11-28 |
| …/quotas.html | Todas las cuotas de la tabla sin cambios; nuevo dato: `UserAccountRecovery` 30 RPS no ajustable | 2026-11-28 |
| …/cognito-sign-in-feature-plans.html | Essentials por defecto; Essentials suma gestión de sesiones y CMK; `AUDIT`/`ENFORCED` exige `PLUS` | 2026-11-28 |
| …/user-pool-settings-mfa.html | MFA opcional sin aviso en managed login; email MFA no va con recuperación solo por email; 5 fallos → bloqueo | 2026-11-28 |
| registry `aws_cognito_user_pool` 6.74.0 | Sin `string_attribute_constraints` se recrea el pool; `email_mfa_configuration` pide 2 `recovery_mechanism`; V2_0/V3_0 exigen Essentials o Plus. No dice qué pasa al modificar un atributo propio | 2026-11-28 |
| registry `aws_cognito_user_pool_client` 6.74.0 | `refresh_token_rotation { feature, retry_grace_period_seconds 0-60 }` | 2026-11-28 |
| registry `aws_cognito_managed_login_branding` 6.74.0 | Recurso para el estilo de managed login por cliente | 2026-11-28 |
