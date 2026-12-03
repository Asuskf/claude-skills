---
name: aws-cognito
description: Especialista en Amazon Cognito user pools. Úsala al revisar, cambiar o depurar un user pool en Terraform (atributo propio de tenant, grupos como roles, cliente web con PKCE, dominio), un autorizador JWT de API Gateway o los claims que lee un backend, y al planear la migración de un login propio a Cognito. Se dispara con frases como "revisa Cognito", "el usuario puede cambiar su tenant", "el atributo custom no llega en el token", "ID token o access token", "agrega un claim al access token", "pre token generation", "managed login", "Hosted UI", "PKCE", "refresh token", "MFA obligatorio", "MFA por correo", "passkeys", "threat protection", "plan Lite/Essentials/Plus", "no llegan los correos de Cognito", "migrar usuarios a Cognito", "user migration trigger", "multi-tenant", "cuotas de Cognito", "cuánto cuesta Cognito".
---

# Amazon Cognito (user pools)

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-cognito.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle de cada práctica: `references/practicas.md` (el `§n` de cada punto). Páginas leídas: `references/fuentes.md`.
Base de URLs: `https://docs.aws.amazon.com/cognito/latest/developerguide/` (abreviada como `cg/`).
Vecinas: autorizador JWT y rutas en `aws-api-gateway-http`; Lambdas en `aws-lambda`; WAF en
`aws-cloudfront-waf`; ids públicos en Parameter Store en `aws-secrets-manager`; KMS e IAM en `aws-iam-kms-secrets`.

En los ejemplos, el atributo de tenant se llama `custom:tenant_id`.

## Buenas prácticas

1. **Quitar el atributo de tenant (`custom:tenant_id`) de `write_attributes` de todos los clientes**, y repetirlo
   en cada cliente nuevo. Sin `write_attributes`, el cliente escribe todo y el usuario cambia su atributo con
   `UpdateUserAttributes`. (§1; fuente: cg/user-pool-settings-attributes.html)
2. **El atributo de tenant debe ser inmutable o de solo lectura para la app; lo escribe un proceso admin.**
   Un atributo propio no se puede cambiar ni borrar después: decidirlo antes de crear el pool de los entornos reales.
   (§2-3; fuente: cg/multi-tenancy-security-recommendations.html · cg/custom-attribute-based-multi-tenancy.html)
3. **B2B: desactivar el registro público (`allow_admin_create_user_only = true`).** Con registro abierto,
   cualquiera que conozca el client id crea una cuenta y obtiene tokens. (§4; fuente: cg/user-pool-settings-admin-create-user-policy.html)
4. **Fijar `user_pool_tier` explícito.** Sin valor, el pool queda en Essentials. Lite no tiene managed login,
   passkeys ni claims en access token. (§5; fuente: cg/cognito-sign-in-feature-plans.html)
5. **Elegir un tipo de token para la API y exigirlo.** `custom:*` solo viaja en el ID token; el access token no
   lo trae salvo que un trigger pre token generation V2_0 lo agregue (Essentials o Plus). API Gateway no distingue
   ID de access token: usar scopes en la ruta. (§6; fuente: cg/amazon-cognito-user-pools-using-the-access-token.html ·
   cg/user-pool-lambda-pre-token-generation.html · apigateway http-api-jwt-authorizer)
6. **PKCE lo pone el cliente, no Terraform.** Cognito valida `code_challenge` si llega; la SPA debe generar un
   verificador aleatorio nuevo en cada login (S256). (§8; fuente: cg/using-pkce-in-authorization-code.html · cg/user-pool-security-best-practices.html)
7. **Solo authorization code en clientes públicos, sin secreto.** El implícito no admite PKCE ni da refresh
   token. (§8; fuente: cg/user-pool-settings-client-apps.html)
8. **Activar rotación de refresh token y revocar al cerrar sesión.** La rotación no alarga la vida de 30 días y
   es incompatible con `REFRESH_TOKEN_AUTH`. Tras `GlobalSignOut`, mandar al `/logout` para borrar la cookie de 1 h.
   (§9; fuente: cg/amazon-cognito-user-pools-using-the-refresh-token.html)
9. **No guardar ID/access tokens en localStorage.** (§10; fuente: cg/user-pool-security-best-practices.html)
10. **Con managed login, tokens de 1 h o más.** La cookie de sesión dura 1 h y no se puede cambiar.
    (§11; fuente: cg/amazon-cognito-user-pools-using-the-id-token.html · cg/cognito-user-pools-managed-login.html)
11. **Correo con SES (`DEVELOPER`) en producción.** El correo por defecto envía 50 al día por cuenta. Sacar SES del
    sandbox antes. Con `DEVELOPER`, Cognito usa un rol vinculado al servicio (`iam:CreateServiceLinkedRole` para
    quien aplica). Email MFA exige SES, Essentials y otra vía de recuperación que no sea solo el correo.
    (§13; fuente: cg/user-pool-email.html · cg/user-pool-settings-mfa.html · cg/quotas.html)
12. **MFA `OPTIONAL` exige UI propia de enrolamiento.** Managed login no pide configurar MFA si es opcional. MFA
    no se puede exigir por grupo; si los roles de administración deben tenerla, la app lo controla (p. ej. por `amr`).
    (§12; fuente: cg/user-pool-settings-mfa.html)
13. **Passkeys: Essentials, managed login y `ALLOW_USER_AUTH`.** Fijar el relying party ID antes de abrir al
    público; cambiarlo obliga a registrar de nuevo. Un pool con MFA requerido no acepta OTP como primer factor.
    (§12; fuente: cg/amazon-cognito-user-pools-authentication-flow-methods.html)
14. **Threat protection (Plus): empezar en `AUDIT` dos semanas.** Exige MFA opcional para respuestas adaptativas
    y no limita tasa: para eso, WAF asociado al pool. (§14; fuente: cg/cognito-user-pool-settings-threat-protection.html · cg/user-pool-waf.html)
15. **Migración de un login propio con trigger `user_migration`:** solo dispara con `USER_PASSWORD_AUTH`, managed
    login o "olvidé la contraseña", nunca con SRP. No loguear el evento (trae la contraseña). Volver a SRP al terminar.
    (§15; fuente: cg/cognito-user-pools-import-using-lambda.html · cg/user-pool-lambda-migrate-user.html)
16. **Mínimo privilegio en la administración.** IAM solo granula por user pool; las APIs públicas no se controlan
    con IAM. Grupos y atributos admin solo con credenciales del servidor. (§16; fuente: cg/user-pool-security-best-practices.html)
17. **Identificar al usuario por `sub`, nunca por email.** El email cambia; `sub` no. No validar el formato de `sub`.
    (§17; fuente: cg/user-pool-settings-attributes.html)
18. **Si el cliente escribe `email`, exigir verificar el nuevo valor antes de aplicarlo.** Sin
    `user_attribute_update_settings`, un correo mal tecleado deja al usuario sin entrar ni con el viejo ni con el
    nuevo. (§18; fuente: cg/user-pool-settings-email-phone-verification.html)

Grupos como roles (`cognito:groups` siempre como arreglo): §7.

## Cuotas, límites y costos

Revisadas el 2026-11-28 contra `cg/quotas.html` y la página de precios.

| Qué | Valor | Fuente |
|---|---|---|
| Atributos propios por pool / largo del nombre | 50 / 20 caracteres, no ajustable | cg/quotas.html |
| Correo por defecto | 50 mensajes/día por cuenta (se reinicia 09:00 UTC) | cg/quotas.html |
| `UserAuthentication` (login, refresh, managed login) | 120 RPS por región y cuenta, ajustable | cg/quotas.html |
| `UserCreation` / `UserUpdate` / `UserAccountRecovery` | 50 (ajustable) / 25 (no ajustable) / 30 RPS (no ajustable) | cg/quotas.html |
| Por usuario | 10 lecturas y 10 escrituras de perfil por segundo | cg/quotas.html |
| Grupos por pool / por usuario | 10 000 / 100 | cg/quotas.html |
| Callback y logout URLs por cliente | 100 cada una | cg/quotas.html |
| Tokens | ID y access 5 min-1 día; refresh 1 h-3 650 días; cookie managed login 1 h | cg/quotas.html |
| Cambios del trigger pre token | 5 000 claims+scopes por transacción | cg/quotas.html |
| Lite / Essentials | 10 000 MAU gratis al mes (Lite: 50 000 en pools anteriores al 22-11-2024); Essentials 0,015 USD por MAU extra | aws.amazon.com/cognito/pricing |
| Lite por MAU | 0,0055 USD en el primer tramo sobre la capa gratuita (el ejemplo oficial cubre 90 000 MAU); 0,0046 en el siguiente | aws.amazon.com/cognito/pricing |
| Plus | 0,020 USD por MAU, sin capa gratuita | aws.amazon.com/cognito/pricing |
| M2M | 0,00225 USD por token (ejemplo us-east-1), sin capa gratuita | aws.amazon.com/cognito/pricing |

## Antipatrones y errores frecuentes

- Autorizar por un atributo que el propio usuario puede escribir. **En su lugar**: sacarlo de `write_attributes`
  y escribirlo solo con `AdminUpdateUserAttributes`.
- Confiar en `custom:tenant_id` del access token: no existe ahí sin trigger V2 y un backend que use un valor por
  defecto guarda datos sin tenant. **En su lugar**: fijar el tipo de token (scopes o `token_use`) y responder 403 si
  falta el claim.
- Creer que `allowed_oauth_flows = ["code"]` "activa" PKCE. **En su lugar**: comprobar que la SPA manda
  `code_challenge` S256 en cada login.
- Querer cambiar `mutable`, tipo o largo de un atributo propio. **En su lugar**: crear un atributo nuevo o un pool
  nuevo con migración; revisar el `plan` antes.
- Usar el correo por defecto en producción: invitaciones y códigos se cortan a los 50 diarios. **En su lugar**:
  `email_configuration` con SES `DEVELOPER`.
- Crear el cliente por Terraform y esperar managed login. **En su lugar**: `managed_login_version = 2` en el dominio
  y un `aws_cognito_managed_login_branding` por cliente.
- Poner el trigger de migración con solo `ALLOW_USER_SRP_AUTH` en un login propio: nunca corre. **En su lugar**:
  managed login o `ALLOW_USER_PASSWORD_AUTH` solo mientras dure la migración.
- Loguear el evento completo del trigger de migración (trae la contraseña). **En su lugar**: loguear solo el
  correlation id y el resultado (migrado o no), nunca datos del usuario.
- Pedir `aws.cognito.signin.user.admin` sin necesidad: abre la autogestión de atributos. **En su lugar**: scopes
  mínimos (`openid email profile`) y scopes propios de un resource server para la API.

## Checklist de revisión

- [ ] `write_attributes` de **cada** cliente excluye el atributo de tenant y `read_attributes` es mínimo.
- [ ] Tenant solo-admin: ningún cliente lo escribe; solo `AdminUpdateUserAttributes` desde backend.
- [ ] `allow_admin_create_user_only = true` en B2B y plantilla de invitación en el idioma de los usuarios.
- [ ] Cada `schema` `String` lleva `string_attribute_constraints` (sin el bloque, Terraform recrea el pool).
- [ ] `user_pool_tier` explícito y coherente con lo que se usa (managed login, trigger V2, passkeys).
- [ ] `email_configuration` con SES `DEVELOPER` y `source_arn` de identidad verificada fuera del sandbox en entornos reales.
- [ ] Si se activa email MFA: un segundo `recovery_mechanism` además de `verified_email`.
- [ ] `user_attribute_update_settings` con `email` si el cliente puede escribir `email`.
- [ ] Rutas JWT con `authorization_scopes` o tipo de token acordado; el backend responde 403 si falta el claim de tenant.
- [ ] `refresh_token_rotation { feature = "ENABLED" }` (Essentials+, sin `ALLOW_REFRESH_TOKEN_AUTH`) y `enable_token_revocation = true` explícito.
- [ ] Dominio con `managed_login_version = 2` y branding por cliente si se usa managed login.
- [ ] Callbacks HTTPS exactos por entorno; `localhost` solo en el entorno local.
- [ ] `deletion_protection = true` fuera de local y el `plan` de entornos reales dice "update in-place" para el pool.
- [ ] Si hay triggers: permiso `lambda:InvokeFunction` para `cognito-idp.amazonaws.com` con `source_arn` del pool.
- [ ] WAF asociado al pool o decisión escrita de no hacerlo; threat protection decidido (costo Plus).
