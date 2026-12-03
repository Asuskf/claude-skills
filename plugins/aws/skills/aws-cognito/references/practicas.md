# Prácticas de Amazon Cognito (user pools), en detalle

Base de las URLs: `https://docs.aws.amazon.com/cognito/latest/developerguide/` salvo que se indique otra.
Cada práctica: regla, porqué y fuente. Cómo aplica a un proyecto concreto va en su `docs/skills/aws-cognito.md`.
En los ejemplos, el atributo de tenant se llama `custom:tenant_id`.

## 1. Permisos de lectura y escritura de atributos por cliente
- **Regla:** declarar `read_attributes` y `write_attributes` en cada `aws_cognito_user_pool_client`, con lo mínimo.
  Ningún atributo que decida autorización (p. ej. `custom:tenant_id`) va en `write_attributes`.
- **Porqué:** si no se declara `WriteAttributes`, el cliente puede escribir todos los atributos estándar y propios.
  El usuario los cambia él mismo con `UpdateUserAttributes`. Los atributos son compartidos: lo que escribe un
  cliente aparece en los tokens de todos. Los requeridos siempre son escribibles; `email_verified` nunca.
- (fuente: user-pool-settings-attributes.html · user-pool-settings-client-apps.html)

## 2. Atributo de tenant inmutable o solo-admin
- **Regla:** el atributo que identifica la empresa debe ser inmutable, o mutable pero escrito solo por un proceso
  con credenciales AWS (`AdminUpdateUserAttributes`), nunca por el cliente.
- **Porqué:** la guía multi-tenant lo pide explícitamente; el usuario no debe poder cambiar los criterios que le dan
  acceso a un tenant. Un inmutable solo se escribe al crear el usuario (`SignUp`, `AdminCreateUser`).
- **Límite:** un atributo propio no se puede borrar, renombrar ni cambiar tipo, mutabilidad o largo. Máximo 50 por
  pool. Nombres compatibles con SCIM (letra inicial, solo ASCII, `-` y `_`). Se guardan y viajan como string.
- (fuente: multi-tenancy-security-recommendations.html · custom-attribute-based-multi-tenancy.html ·
  user-pool-settings-attributes.html)

## 3. Modelo multi-tenant
- **Regla:** atributo propio de tenant sirve cuando la separación es "de superficie" (marca, datos de la app).
  Si cada empresa necesita su propio MFA, branding o IdP, usar cliente o pool por tenant.
- **Porqué:** con atributo, la decisión de autorización queda en la app; las cuotas son por cuenta y región y las
  comparten todos los tenants. La cookie de managed login vale para todos los clientes del mismo pool.
- **Consecuencia:** el backend valida que el tenant del token coincide con el del recurso. El token solo trae el
  tenant del que llama: si la petición nombra a otros usuarios, resolver el tenant de cada `sub`. Usar solo correo
  verificado si algún día se asigna tenant por dominio de email.
- (fuente: multi-tenant-application-best-practices.html · multi-tenancy-security-recommendations.html)

## 4. Registro público apagado en B2B
- **Regla:** `admin_create_user_config { allow_admin_create_user_only = true }` y alta por `AdminCreateUser` desde
  el backend de administración.
- **Porqué:** un pool con registro y cliente crea perfiles para cualquiera que conozca el client id público. Con el
  registro apagado, `SignUp` da `NotAuthorizedException` y managed login oculta "Sign up".
- (fuente: user-pool-settings-admin-create-user-policy.html · user-pool-security-best-practices.html)

## 5. Plan del pool (Lite, Essentials, Plus)
- **Regla:** fijar `user_pool_tier` en Terraform.
- **Porqué:** sin valor queda Essentials. Lite: login básico y Hosted UI clásica, trigger pre token solo V1.
  Essentials: managed login, email MFA, passkeys, claims en access token, rotación de refresh, PITR de 1 día,
  gestión de sesiones y CMK propia. Plus: threat protection, logs de actividad, PITR de 14 días. Con
  `advanced_security_mode` en `AUDIT` o `ENFORCED` el plan debe ser `PLUS`.
- **Costos:** Lite y Essentials con 10 000 MAU gratis al mes; Essentials 0,015 USD por MAU extra; Plus 0,020 USD
  sin capa gratuita. Un MAU es un usuario con actividad de identidad en el mes.
- (fuente: cognito-sign-in-feature-plans.html · quotas.html · https://aws.amazon.com/cognito/pricing/)

## 6. ID token, access token y claims propios
- **Regla:** acordar qué token manda la SPA a la API. Opción A: access token + trigger pre token V2_0 que
  agregue el tenant + scopes en la ruta. Opción B: ID token y validar `token_use = id` en la Lambda.
- **Porqué:** el ID token trae `custom:*` (como string) y `aud` = client id; el access token trae `client_id`,
  `scope`, `cognito:groups`, `username`, pero no atributos propios. API Gateway valida `aud` o, si falta,
  `client_id`, así que acepta ambos; recomienda exigir scopes para distinguirlos. El trigger V2/V3 requiere
  Essentials o Plus; no puede tocar `sub`, `iss`, `client_id`, `token_use` ni claims `cognito:*` salvo grupos.
- (fuente: amazon-cognito-user-pools-using-the-access-token.html · amazon-cognito-user-pools-using-the-id-token.html ·
  user-pool-lambda-pre-token-generation.html · https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)

## 7. Grupos para roles de la app
- **Regla:** grupos para roles (p. ej. `admin`, `usuario`); leer `cognito:groups` siempre como arreglo.
- **Porqué:** el claim viene en ID y access token. Pertenencia solo cambia con APIs admin. No hay grupos anidados.
  `precedence` solo importa para roles IAM con identity pools.
- (fuente: cognito-user-pools-user-groups.html)

## 8. Cliente público con authorization code y PKCE
- **Regla:** cliente sin secreto, solo `code`, PKCE con verificador aleatorio nuevo por login (S256).
- **Porqué:** PKCE impide canjear un código interceptado. Cognito valida el `code_challenge` que llega; la
  configuración del cliente no lo obliga. El implícito no admite PKCE. Callbacks HTTPS exactos, salvo loopback
  (`localhost`, `127.0.0.1`, `[::1]`), que acepta cualquier puerto.
- (fuente: using-pkce-in-authorization-code.html · user-pool-settings-client-apps.html · user-pool-security-best-practices.html)

## 9. Duración, rotación y revocación de tokens
- **Regla:** access/ID de 1 h; refresh según riesgo; activar `refresh_token_rotation` con gracia ≤ 60 s
  y revocación. En logout: revocar refresh token y redirigir a `/logout`.
- **Porqué:** rotación es práctica recomendada; no alarga la ventana inicial. Es incompatible con
  `REFRESH_TOKEN_AUTH`: la SPA usaría el token endpoint o `GetTokensFromRefreshToken`. Revocar invalida los ID y
  access tokens con el mismo `origin_jti`. Managed login deja una cookie de 1 h que sobrevive a `GlobalSignOut`.
- (fuente: amazon-cognito-user-pools-using-the-refresh-token.html · amazon-cognito-user-pools-using-the-access-token.html)

## 10. Guardar tokens y verificar firmas
- **Regla:** no guardar ID ni access token en localStorage; verificar firma, `iss`, `exp` y `token_use` en todo
  backend que no esté detrás del autorizador.
- **Porqué:** los tokens revelan grupos y atributos. Las claves de ID y access son distintas (`kid` distinto).
- (fuente: user-pool-security-best-practices.html · amazon-cognito-user-pools-using-the-access-token.html)

## 11. Managed login
- **Regla:** dominio con `managed_login_version = 2` y un estilo de branding por cliente; idioma con `lang=es`.
- **Porqué:** managed login es Essentials/Plus; Hosted UI clásica no ofrece passkeys ni localización. Un cliente
  creado por API no tiene estilo y no sirve páginas hasta crear el branding. La cookie dura 1 h; el login caduca a
  los 5 minutos; exige TLS 1.2. No hace autogestión de perfil ni configuración de MFA opcional.
- (fuente: cognito-user-pools-managed-login.html · registry `aws_cognito_user_pool_domain`)

## 12. MFA y passkeys
- **Regla:** si MFA queda `OPTIONAL`, la app debe ofrecer el enrolamiento TOTP y decidir qué roles la exigen.
  Para exigirla a todos, `ON` con enrolamiento en el onboarding.
- **Porqué:** managed login no pide configurar MFA opcional. Tras 5 códigos fallidos empieza el bloqueo
  exponencial. Con MFA requerido no se permite OTP como primer factor; passkeys con verificación de usuario sí
  cuentan como MFA (`MULTI_FACTOR_WITH_USER_VERIFICATION`). Passkeys: Essentials+, flujo `USER_AUTH`, hasta 20 por
  usuario, relying party ID definido antes de publicar.
- **Correo como MFA:** un usuario no recibe MFA y códigos de recuperación en el mismo correo. No se puede activar
  email MFA con recuperación "solo email"; Terraform pide 2 `recovery_mechanism` para `email_mfa_configuration`.
  Con SES y Essentials, el correo pasa a ser un factor MFA disponible.
- (fuente: user-pool-settings-mfa.html · amazon-cognito-user-pools-authentication-flow-methods.html · registry
  `aws_cognito_user_pool` 6.74.0)

## 13. Correo con SES
- **Regla:** en dev/prod `email_configuration { email_sending_account = "DEVELOPER", source_arn = ... }` con una
  identidad SES verificada en la misma región y fuera del sandbox.
- **Porqué:** el correo por defecto es para pruebas: 50 por día por cuenta y lista de supresión no controlable.
  Con `DEVELOPER`, Cognito crea un rol vinculado al servicio (quien aplica necesita `iam:CreateServiceLinkedRole`)
  y `source_arn` es obligatorio en Terraform. La política de envío de SES con `aws:SourceAccount` y
  `aws:SourceArn` del pool aplica a `COGNITO_DEFAULT` con FROM propio o a regiones alternativas.
- (fuente: user-pool-email.html · quotas.html)

## 14. Threat protection y WAF
- **Regla:** si se paga Plus, `advanced_security_mode = "AUDIT"` dos semanas y luego `ENFORCED`. Independiente del
  plan, asociar un web ACL regional al pool con límite por IP.
- **Porqué:** threat protection detecta credenciales filtradas (no en SRP) y riesgo de login, pero no limita
  tasa. El WAF del pool cubre managed login y las APIs públicas; un web ACL por pool; no admite la regla ATP;
  CAPTCHA puede romper el registro TOTP en managed login.
- (fuente: cognito-user-pool-settings-threat-protection.html · user-pool-waf.html · managing-security.html)

## 15. Migración de un login propio a Cognito
- **Regla:** trigger `user_migration` que valida contra la base del login actual y devuelve `email`, `email_verified`,
  `custom:tenant_id`, `finalUserStatus = CONFIRMED`, `messageAction = SUPPRESS`.
- **Porqué:** dispara solo si el usuario no existe y con `USER_PASSWORD_AUTH`, `ADMIN_USER_PASSWORD_AUTH`,
  `USER_AUTH` con contraseña, managed login o "olvidé la contraseña"; nunca con SRP ni passwordless. No aplica la
  política de contraseñas: validarla y usar `RESET_REQUIRED` si no cumple. Nunca loguear el evento. Permiso de
  invocación para `cognito-idp.amazonaws.com` acotado al pool. Al terminar, volver a SRP.
- **Alternativa:** importación CSV (no cuenta como MAU) pero sin contraseñas.
- (fuente: cognito-user-pools-import-using-lambda.html · user-pool-lambda-migrate-user.html · quotas.html)

## 16. Administración con mínimo privilegio
- **Regla:** permisos `cognito-idp:Admin*` solo al rol del backend que los necesita, sobre el ARN del pool.
- **Porqué:** IAM solo granula por pool (no por cliente). Las APIs públicas y las autorizadas por token no se
  controlan con IAM.
- (fuente: user-pool-security-best-practices.html)

## 17. Identificador estable
- **Regla:** usar `sub` como id de usuario en los datos de la app; no validar su formato.
- **Porqué:** email y username pueden cambiar; `sub` es fijo y no sigue un formato UUID estricto.
- (fuente: user-pool-settings-attributes.html · amazon-cognito-user-pools-using-the-id-token.html)

## 18. Cambio de correo verificado antes de aplicarse
- **Regla:** si algún cliente escribe `email`, poner `user_attribute_update_settings {
  attributes_require_verification_before_update = ["email"] }` (exige `email` en `auto_verified_attributes`).
- **Porqué:** sin esto, el correo nuevo queda activo y sin verificar: el usuario no entra ni con el viejo ni con el
  nuevo hasta confirmar el código. Con esto, sigue entrando con el viejo hasta verificar.
- (fuente: user-pool-settings-email-phone-verification.html · registry `aws_cognito_user_pool`)
