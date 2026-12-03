---
name: aws-iam-kms-secrets
description: Especialista en IAM y AWS KMS - roles de servicio, trust policies, mínimo privilegio, Access Analyzer, CMK separadas por dominio (datos y secretos), políticas de clave, kms:ViaService y encryption context, rotación, borrado y costo de KMS. Úsala al revisar o cambiar cualquier aws_iam_role, aws_iam_policy_document, aws_kms_key, el ARN de clave que recibe un módulo de Terraform o los permisos con que un rol lee un secreto. Se dispara con "revisa los permisos", "AccessDenied", "KMSAccessDeniedException", "mínimo privilegio", "trust policy", "confused deputy", "aws:SourceArn", "PassRole", "kms:ViaService", "EncryptionContext:SecretARN", "política de clave", "la CMK no tiene política", "una clave o varias", "CMK de datos o de secretos", "rotación de la clave", "programar el borrado de la clave", "cuánto cuesta KMS", "Access Analyzer", "validate-policy", "la alarma no llega al SNS cifrado", "alias/aws/sns". Nombrar, rotar o leer un secreto va en aws-secrets-manager.
---

# IAM y KMS

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-iam-kms-secrets.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle por práctica (regla, por qué, fuente): `references/practicas.md`. Páginas leídas: `references/fuentes.md`.

Cuándo leer `practicas.md`: trust policies y confused deputy (P6-P8); política de clave y separación de roles
(P10-P11); `kms:ViaService` y encryption context (P12-P13); SNS cifrado (P14); rotación y borrado de la CMK
(P15-P16); una clave o varias (P17); lado KMS de los secretos (P19).

Skills vecinas: nombres, etiquetas, rotación, lectura y borrado de secretos en **`aws-secrets-manager`** (aquí solo el
permiso IAM/KMS con que se leen); usuario de app y relectura de la contraseña de Aurora en `aws-aurora-serverless`;
SNS de alertas en `aws-observabilidad-costos`; el de GameLift en `aws-gamelift-servers`; permisos de grano fino en
DynamoDB en `aws-dynamodb` (§10); trail y GuardDuty en `aws-deteccion`; roles de CI en `aws-codebuild`.

## Patrón recomendado

Lección general, con fuentes en `practicas.md` (P10, P12, P17, P19):

- **Pocas CMK, separadas por dominio**: una de datos y otra de secretos, para que quien descifra datos no descifre
  credenciales. Una más (p. ej. informes con datos personales) solo cuando haga falta otra frontera de permisos o de
  auditoría. Si cada entorno ya tiene su cuenta, la frontera por componente la pone IAM, no una clave por componente.
- **Política inline por rol** atada al ARN del recurso del mismo módulo; `*` solo con comentario del porqué.
- **Lectores de secretos**: `GetSecretValue` sobre el ARN exacto y `kms:Decrypt` en la CMK de secretos con
  `kms:ViaService = secretsmanager.<región>` y `kms:EncryptionContext:SecretARN`.
- **Política de clave explícita** que conserva la sentencia de la cuenta y agrega aparte los principales de servicio.

## Buenas prácticas

1. Cargas de trabajo con roles y credenciales temporales, nunca access keys. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
2. Mínimo privilegio: acción + recurso concreto + condición. Empezar amplio solo mientras se explora. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
3. Las políticas gestionadas de AWS (`AWSLambdaBasicExecutionRole`, las de Backup) sirven para arrancar; luego
   reemplazarlas por propias. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
4. Cuando un principal de servicio accede a un recurso nuestro, condicionar con `aws:SourceArn` (preferido) o
   `aws:SourceAccount`: evita el confused deputy. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/confused-deputy.html)
5. Bucket del trail: `aws:SourceArn` con el ARN del trail en las dos sentencias. (fuente: https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html)
6. Validar cada política con Access Analyzer (`validate-policy`, sin costo) antes de aplicar; generar políticas desde
   CloudTrail para recortar. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html)
7. Analizador de acceso externo por región en uso: avisa de buckets, claves, secretos, colas o roles abiertos fuera
   de la cuenta. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html)
8. Revisar "last accessed" y quitar permisos que nadie usa. (fuente: https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
9. Al dar KMS a un rol, limitar con `kms:ViaService` (p. ej. `dynamodb.<región>.amazonaws.com`) y, si el servicio lo
   documenta, con el encryption context (`SecretARN` en Secrets Manager). (fuente: https://docs.aws.amazon.com/kms/latest/developerguide/least-privilege.html)
10. `kms:*` en la política de clave solo si IAM restringe después; separar administradores y usuarios de la clave.
    (fuente: https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html)
11. Mantener la sentencia de la cuenta en la política de clave: sin ella la clave puede quedar inmanejable.
    (fuente: https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html)
12. Rotación automática (365 días por defecto, configurable 90-2560). No re-cifra datos ni cambia el ARN.
    (fuente: https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html)
13. Borrar una clave es irreversible: preferir deshabilitar; ventana 7-30 días; alarma si alguien la usa en la
    espera. (fuente: https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html)
14. Servicios que publican en SNS cifrado (CloudWatch, EventBridge, Budgets, GameLift) necesitan **CMK** con permiso
    al principal de servicio; la clave gestionada no sirve. (fuente: https://docs.aws.amazon.com/sns/latest/dg/sns-key-management.html ;
    https://docs.aws.amazon.com/gameliftservers/latest/developerguide/queue-notification.html)
15. Separar claves cuando se necesitan permisos o auditoría distintos por grupo de datos (credenciales aparte de los
    datos de la BD). (fuente: https://docs.aws.amazon.com/secretsmanager/latest/userguide/security-encryption.html ;
    https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html)

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| CMK | 1 USD/mes; +1 USD/mes en la 1.ª y 2.ª rotación, luego nada (tope 3 USD/mes por clave) | https://aws.amazon.com/kms/pricing/ |
| Solicitudes KMS simétricas | 0,03 USD / 10 000; 20 000 gratis al mes, sumando todas las regiones | https://aws.amazon.com/kms/pricing/ |
| Claves gestionadas por AWS (`aws/sns`, `aws/secretsmanager`) | sin cargo de almacenamiento; se cobran solicitudes | https://aws.amazon.com/kms/pricing/ |
| Clave pendiente de borrado | sin cargo | https://aws.amazon.com/kms/pricing/ |
| Cuota cripto simétrica | 100 000 solicitudes/s en us-east-1, us-west-2 y eu-west-1; 20 000 en siete regiones; 10 000 en el resto. Compartida por cuenta y región, cuentan las llamadas de servicios, ajustable | https://docs.aws.amazon.com/kms/latest/developerguide/requests-per-second.html |
| Access Analyzer | externo, validación y generación de políticas gratis; acceso no usado 0,20 USD/rol o usuario/mes; interno 9 USD/recurso/región/mes; custom checks 0,002 USD/llamada | https://aws.amazon.com/iam/access-analyzer/pricing/ |
| Ventana de borrado de la CMK | 7 a 30 días, 30 por defecto (puede tardar hasta 24 h más) | https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html |

Estimación: N CMK × 1-3 USD al mes, más solicitudes. Precio, cuotas y ventana de los secretos: `aws-secrets-manager`.

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| `resources = ["*"]` o `servicio:*` "para que funcione" y dejarlo | ARN concreto; si el servicio no admite ARN, comentario con el porqué junto al `*` |
| Trust de servicio sin condición cuando el servicio documenta `aws:SourceArn` | Copiar la condición de su guía (p. ej. CodeBuild con el ARN del proyecto) |
| `alias/aws/sns` en tópicos que reciben alarmas (la alarma cambia de estado y el correo no llega) | CMK con sentencia para el principal que publica (P14) |
| `kms:Decrypt` sobre una CMK compartida sin condición | `kms:ViaService` con los servicios que cifran lo que el rol lee (P12) |
| Cambiar la política de clave sin la sentencia de la cuenta | Conservarla y agregar aparte admins, usuarios y principales de servicio (P10-P11) |
| Programar el borrado de una CMK compartida (deja ilegibles a la vez todos los servicios que cifra) | Deshabilitar, alarma de uso y ventana de 30 días (P16) |
| La app conectándose con el usuario maestro de Aurora | Usuario de app o IAM auth (P25, `aws-aurora-serverless`) |

## Checklist de revisión

- [ ] `grep -n '"\*"'` sobre el módulo tocado: cada `*` nuevo tiene comentario con el porqué.
- [ ] Trust de servicio con `aws:SourceAccount` o `aws:SourceArn` cuando la guía del servicio lo trae.
- [ ] Política de recurso para un principal de servicio con `aws:SourceArn`.
- [ ] Cada `kms:*` en IAM lleva `kms:ViaService` del servicio que realmente cifra.
- [ ] Un rol que lee un secreto: `kms:Decrypt` solo en la CMK de secretos, con `ViaService` y `SecretARN` de ese secreto.
- [ ] Si hay `aws_kms_key_policy`, conserva la sentencia de la cuenta y separa admins y usuarios.
- [ ] Tópico SNS que recibe de un servicio AWS: CMK con permiso al principal de ese servicio.
- [ ] `aws accessanalyzer validate-policy` sin errores ni security warnings en las políticas tocadas (en una cuenta de pruebas).
- [ ] La verificación del proyecto (lint, plan, pruebas) pasa.
- [ ] Un emulador local no prueba mínimo privilegio: confirmar en una cuenta real si evalúa IAM y políticas de clave.
