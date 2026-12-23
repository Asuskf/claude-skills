---
name: aws-secrets-manager
description: Especialista en AWS Secrets Manager y en Parameter Store para valores no secretos. Úsala al crear, nombrar, etiquetar, rotar, leer o borrar un secreto (aws_secretsmanager_*, claves de API compartidas entre servicios, el rds! de Aurora o RDS), al decidir si un valor va en Secrets Manager o en Parameter Store, al diseñar una jerarquía de nombres por entorno y componente (interno / público) o al revisar quién lee qué secreto. Se dispara con "agrega un secreto", "dónde guardo esta clave", "esto es público o secreto", "Parameter Store o Secrets Manager", "nombre del secreto", "etiquetas obligatorias del secreto", "config.json del frontend", "rota la clave de API", "AWSPREVIOUS", "rds!cluster", "la extensión de secretos devuelve 400", "SECRETS_MANAGER_TTL", "secret_string_wo", "secreto pendiente de borrado", "SecretsManager.1", "cuánto cuesta un secreto". Roles, políticas y CMK van en aws-iam-kms-secrets.
---

# Secrets Manager

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-secrets-manager.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Lo esencial está aquí. Detalle y citas en `references/practicas.md` (§ por tema, abajo); páginas leídas en
`references/fuentes.md`.

Cuándo leer `practicas.md`: qué va dónde (§1); nombres y comodines `-??????` (§2); etiquetas y ABAC (§3); políticas
de recurso y `BlockPublicPolicy` (§4); cuántas CMK de secretos (§5); rotación y claves compartidas (§6); extensión de
Lambda y caché (§7); el `rds!` de Aurora (§8); réplica (§9); borrado (§10); monitoreo (§11); patrón público / interno
por componente y cómo agregar un secreto o un valor público (§12); Terraform y el estado (§13).

Skills vecinas: el permiso IAM y KMS con que un rol lee un secreto, las CMK, `kms:ViaService` y la política de
clave están en **`aws-iam-kms-secrets`** (no se repiten aquí). Usuario de app y relectura de la contraseña de Aurora:
**`aws-aurora-serverless`**. Capa de la extensión y timeouts de las Lambda: **`aws-lambda`**. Secretos sin estado
(`ephemeral`, write-only) en general: **`terraform-aws`**. Alarmas: **`aws-observabilidad-costos`**.

## Patrón recomendado: público / interno por componente

Lección general, con la fuente en `practicas.md` §12:

1. **Secreto** (credencial, clave de API, token) → Secrets Manager `<app>/<entorno>/interno/<componente>/<nombre>`,
   con una CMK de secretos y etiquetas obligatorias (componente y visibilidad).
2. **Lo que ve el navegador** (ids de Cognito, URLs) → Parameter Store `String` bajo `/<app>/<entorno>/publico/...`.
   Nunca `SecureString` ni Secrets Manager para eso (fuente: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html).
3. **Configuración interna no secreta** (tablas, colas, URL entre servicios): variable de entorno de la función o del
   contenedor; Parameter Store solo si otro repo la necesita.
4. **Dueño y lector**: el componente que define el valor es dueño del nombre; los demás reciben solo ese ARN.
5. **Una CMK de secretos por cuenta**, no una por componente, si cada entorno ya tiene su cuenta: la frontera por
   componente la ponen IAM y el contexto `SecretARN` (detalle en `aws-iam-kms-secrets`; razonamiento en §5).

## Buenas prácticas

1. Credenciales y claves de API en Secrets Manager; URLs e ids en Parameter Store `String`. (fuente: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html)
2. Nada sensible en nombre, descripción ni etiquetas: no se cifran. (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html)
3. Conceder por nombre con `-??????`, no `-*`; recrear con el mismo nombre hereda el permiso. (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/auth-and-access_iam-policies.html)
4. Obligar etiquetas al crear con `aws:RequestTag`/`aws:TagKeys`; `secretsmanager:Name` solo vale en `CreateSecret`. (fuente: https://docs.aws.amazon.com/service-authorization/latest/reference/list_awssecretsmanager.html)
5. Quien pueda `PutResourcePolicy`, con `secretsmanager:BlockPublicPolicy = true`. (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
6. Rotar automáticamente (mínimo cada 4 h); para claves entre dos partes, quien valida acepta AWSCURRENT, AWSPREVIOUS y AWSPENDING; pasado su TTL cambia quien envía y solo después se promueve (orden en §6). (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/best-practices.html)
7. BD: usuario único con reintento y backoff; la app no usa el usuario maestro. (fuentes: https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotation-strategy.html ; https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html)
8. Cachear y releer: extensión con TTL ≤ 300 s, o `versionStage`. (fuente: https://docs.aws.amazon.com/lambda/latest/dg/with-secrets-manager.html)
9. No escribir el valor más de una vez cada 10 min sostenido (tope de 100 versiones). (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/reference_limits.html)
10. Borrar con ventana (7-30 días) y alarma si alguien lee un secreto pendiente de borrado. (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/monitoring_cloudwatch_deleted-secrets.html)
11. Avisar de cambios con EventBridge `Secret Label Updated` (AWSCURRENT) y de `PutResourcePolicy` por CloudTrail. (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/monitoring-eventbridge.html)
12. Medir con Config / Security Hub SecretsManager.1-5. (fuente: https://docs.aws.amazon.com/securityhub/latest/userguide/secretsmanager-controls.html)
13. La clave KMS del secreto de Aurora no se puede cambiar después: elegirla al crear. (fuente: https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html)
14. Lambda en VPC: endpoint de interfaz, con su política limitada a los ARN que se usan. (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/vpc-endpoint-overview.html)
15. Valor que Terraform genera y que no necesita otro recurso: `secret_string_wo` + `secret_string_wo_version` (Terraform ≥ 1.11), para que no quede en el estado. (fuente: https://github.com/hashicorp/terraform-provider-aws/blob/main/website/docs/r/secretsmanager_secret_version.html.markdown)

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| Secreto | 0,40 USD/mes; 0,05 USD / 10 000 llamadas; versiones nuevas sin cargo (de los ejemplos de la página, 2026-11-28) | https://aws.amazon.com/secrets-manager/pricing/ |
| Réplica de un secreto | **POR VERIFICAR**: ni la página de precios ni la de réplica dan la cifra (2026-11-28) | https://aws.amazon.com/secrets-manager/pricing/ |
| Secreto pendiente de borrado | sin cargo | https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html |
| Secreto gestionado de RDS | se cobra como cualquier secreto | https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html |
| Parameter Store Standard | sin cargo (almacenamiento e interacciones con throughput estándar); 10 000 por cuenta y región; 4 KB; 40 TPS compartidas entre las Get | https://aws.amazon.com/systems-manager/pricing/ · https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-throughput.html |
| Parameter Store Advanced / throughput alto | 0,05 USD/parámetro/mes; 0,05 USD / 10 000 interacciones (cada parámetro devuelto cuenta) | https://aws.amazon.com/systems-manager/pricing/ |
| `GetSecretValue` / `DescribeSecret` / `BatchGetSecretValue` / escrituras | 10 000 / 40 000 / 100 / 50 TPS por región, no ajustables | https://docs.aws.amazon.com/secretsmanager/latest/userguide/reference_limits.html |
| Tamaño, versiones, etiquetas de versión, secretos | 65 536 B; 100; 20; 500 000 por región | misma |
| Etiquetas por secreto | 50 | https://docs.aws.amazon.com/secretsmanager/latest/userguide/managing-secrets_tagging.html |
| Rotación | cada 4 h como mínimo; Aurora: 7 días por defecto | https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html |
| CMK de secretos | precio de KMS en `aws-iam-kms-secrets` | https://aws.amazon.com/kms/pricing/ |

Estimación por cuenta: N secretos × 0,40 USD + llamadas + la CMK + parámetros Standard (0) al mes.

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| Guardar ids de Cognito o URLs en Secrets Manager | Parameter Store `String` bajo la ruta pública |
| Poner un secreto bajo la ruta pública de Parameter Store (si un CI la publica, acaba en el navegador) | Secrets Manager bajo la ruta `interno` |
| Un nombre que delata el contenido o el cliente (`.../password-de-acme`) | Nombre por función (`db-app`); el detalle, dentro del valor |
| `resources = ["...:secret:<app>/prod/*"]` o `nombre-*` para un rol que lee un secreto | ARN exacto del recurso Terraform, o `nombre-??????` |
| Leer el secreto una vez al arrancar y guardarlo para siempre | Releer en cada uso vía la extensión (TTL ≤ 300 s) o un cliente con caché |
| Rotar una clave compartida validando solo AWSCURRENT | Aceptar también AWSPREVIOUS y AWSPENDING en quien valida (orden en §6); revocar = dos rotaciones |
| `recovery_window_in_days = 0` fuera de un entorno local o desechable | Ventana de 7-30 días (30 por defecto), con `validation` en la variable |
| Renombrar un secreto "en el lugar" (Terraform lo destruye y crea otro ARN; el nombre viejo queda ocupado en la ventana) | Secreto nuevo, lectores apuntando al nuevo ARN, luego borrar el viejo |
| Política de recurso con `Principal: "*"` | Política de identidad en el rol; si hace falta de recurso, con `BlockPublicPolicy` |
| `secret_string = random_password.x.result` cuando nadie más necesita el valor | `ephemeral "random_password"` + `secret_string_wo` (ver `terraform-aws`) |

## Checklist de revisión

- [ ] Secreto → Secrets Manager; si lo ve el navegador → Parameter Store `String` bajo la ruta pública.
- [ ] Nombre dentro de la jerarquía del proyecto (entorno, interno, componente) o `rds!` si lo crea RDS; nada sensible en nombre ni etiquetas.
- [ ] Etiquetas obligatorias presentes (componente, visibilidad o las que fije el proyecto).
- [ ] `kms_key_id` = la CMK de secretos; `recovery_window_in_days` de 7-30 (0 solo en entornos desechables).
- [ ] Cada lector: `GetSecretValue` sobre el ARN exacto y `kms:Decrypt` con `ViaService` + `SecretARN` (revisar con `aws-iam-kms-secrets`).
- [ ] Ningún valor en `.tf`/`.tfvars`; si Terraform genera el valor y queda en el estado, está aceptado por escrito o usa `secret_string_wo`.
- [ ] Hay plan de rotación (gestionada, Lambda o manual escrita) y el lector tolera AWSPREVIOUS o relee.
- [ ] Si cambia un nombre: pruebas que lo lean por nombre y variables de entorno de las Lambda y de los runtimes.
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
