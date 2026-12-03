---
name: terraform-aws
description: Especialista en el proveedor AWS 6.x de Terraform (y en cuándo sumar awscc). Úsala al crear un entorno real con su backend S3 (use_lockfile, KMS), al tocar los bloques provider del root (un proveedor por componente con default_tags, alias us-east-1 de WAF y ACM, allowed_account_ids, assume_role, endpoint de un emulador local), al subir la versión del proveedor o atender un aviso de deprecación, al usar region por recurso, al pasar secretos de AWS sin estado (ephemeral, *_wo), al decidir awscc o CLI para lo que aws no expone y al sumar tflint-ruleset-aws o un escáner al CI. Frases "crea el entorno dev", "configura el backend", "bloqueo del estado", "sube el proveedor", "aviso de deprecación", "allowed_account_ids", "assume_role", "default_tags", "etiqueta Componente", "region en el recurso", "quitar el alias us_east_1", "awscc", "tflint-ruleset-aws", "drift". El lenguaje y la CLI van en terraform-core.
---

# Proveedor AWS 6.x de Terraform

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/terraform-aws.md`, léelo antes de aplicar esta skill: ahí
están cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo
genérico.

Detalle con fuentes: [references/practicas.md](references/practicas.md) (§1-§13; cada práctica de abajo dice
qué § leer) · [references/fuentes.md](references/fuentes.md). Léelo al crear un entorno real, al tocar un bloque
`provider` o el backend, y antes de sumar `awscc`.

**Reparto:** aquí va lo propio del proveedor AWS (bloques `provider`, backend S3, `default_tags`, `region`, recursos
`ephemeral` y `*_wo` de AWS, `awscc`, tflint con el ruleset AWS). El lenguaje y la CLI (`moved`/`removed`/`import`,
`sensitive`, `validation`, `terraform test` y `mock_provider`, `plan -out`, restricciones de versión, lock file)
van en **`terraform-core`**: no se repiten aquí. Vecinas: `aws-codebuild` (CI y rol del plan), `github` (OIDC y
Actions), `aws-s3` (bucket del estado), `aws-iam-kms-secrets` (rol de Terraform, CMK), `aws-secrets-manager`
(nombres y rotación), `aws-gamelift-servers` y `aws-bedrock-agentcore` (lo que el proveedor no expone),
`aws-observabilidad-costos` (Cost Category por etiqueta de componente).

## Patrón recomendado

- **Un root por entorno** que cablea módulos internos por ruta relativa; cada módulo declara `required_version` y
  sus proveedores. El `.terraform.lock.hcl` se versiona.
- **Un bloque `provider` por componente** (más el por defecto y los alias de us-east-1 que hagan falta), cada uno con
  `default_tags` comunes (proyecto, entorno, gestionado por, componente). Cada bloque extra es un `allowed_account_ids`
  y un `assume_role` más que mantener.
- **Emulador local**: `insecure`, `skip_*`, `s3_use_path_style` y el endpoint solo en el root local, con credenciales
  del emulador. Nunca en otro entorno.
- **Contra AWS real**: `plan` desde agentes y CI; el `apply` con aprobación humana si el equipo lo exige.
- **Secretos**: servicio gestionado (`manage_master_user_password`), valor cargado fuera de Terraform, o write-only.
  Lo que quede en el estado, con decisión escrita.

## Buenas prácticas

Estructura y versiones (§1-§3)
1. Cada módulo declara `required_providers` con `source`. Los reutilizables usan `>=` y el root `~>`, así
   Terraform elige una sola versión. Detalle de operadores en `terraform-core` (práctica 9). (fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/structure.html)
2. Solo el root tiene bloques `provider`; los módulos los reciben por `providers`. Multi-cuenta: alias +
   `assume_role`. (fuente: structure.html)
3. `required_version = ">= 1.11"`: es el mínimo para `use_lockfile` y los argumentos write-only. (fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/backend.html)
4. Recursos de "attachment" separados (`aws_vpc_security_group_*_rule`, `aws_iam_role_policy_attachment`,
   `aws_s3_bucket_*`). Mezclar inline y separado da un diff perpetuo. (fuente: structure.html)
5. Antes de subir el proveedor, lee su CHANGELOG. 6.73.0 → 6.74.0 no trae cambios incompatibles ni deprecaciones;
   sus avisos nuevos son `tags_all`, `tags` en data sources y `cluster_members`. Las mayores van en pasos (§3).
   (fuente: https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md)

Proveedor (§4-§5)
6. `allowed_account_ids` en **cada** bloque `provider "aws"`. Si las credenciales son de otra cuenta, el run se
   corta antes de tocar nada. (fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/security.html)
7. Tags comunes en `default_tags`; en el recurso solo `Name`, `Backup` y el componente de un módulo mixto. No se
   pueden excluir y `aws_autoscaling_group` no los recibe. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/resource-tagging)
8. En 6.x casi todo recurso acepta `region`. **Cambiarlo reemplaza** el recurso; quitarlo no. CloudFront, IAM,
   Route 53 y Budgets son globales. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/enhanced-region-support)
9. `data.aws_region.x.region`, no `.name` (deprecado en 6.x). (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/version-6-upgrade)
10. Credenciales temporales: perfil SSO o `aws login`, más `assume_role` con `session_name`, que queda en
    CloudTrail. Nada de `profile` en el código compartido. (fuente: security.html)
11. `insecure`, `skip_*`, `s3_use_path_style` y endpoints propios son solo para el entorno local. HashiCorp prueba
    solo contra AWS. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/custom-service-endpoints)

Estado y backend (§7)
12. Backend `s3` con `use_lockfile = true`, `encrypt = true` y `kms_key_id`; `dynamodb_table` está deprecado. Un
    bucket de estado por entorno, en la cuenta del entorno. (fuente: backend.html)
13. Bucket del estado con versionado, Block Public Access, "bucket owner enforced" y política que niega
    `aws:SecureTransport = false`. El rol de solo `plan` también necesita `<key>.tflock`. (fuente: security.html)

Secretos (§8)
14. `sensitive` no saca nada del estado (`terraform-core` práctica 10). En AWS: servicio gestionado
    (`manage_master_user_password`), `ephemeral "aws_secretsmanager_secret_version"` para leer, y `password_wo`,
    `secret_string_wo` o `value_wo` para escribir. (fuente: security.html; https://registry.terraform.io/providers/hashicorp/aws/latest/docs/ephemeral-resources/secretsmanager_secret_version)
15. Si el argumento no tiene versión write-only (p. ej. un `custom_header` de CloudFront), el valor queda en el
    estado: decisión escrita y acceso al estado acotado. (fuente: security.html)

Proveedor `awscc` (§13)
16. `awscc` sale de los esquemas de CloudFormation y usa Cloud Control API. No cubre lo que CloudFormation no
    tiene (MMDSv2 de AgentCore). No documenta `default_tags` ni `allowed_account_ids`: la etiqueta de componente
    va en cada recurso. Úsalo solo con una decisión escrita. (fuente: https://github.com/hashicorp/terraform-provider-awscc/blob/main/docs/index.md)

CI y operación (§9-§11)
17. Tests de integración (`command = apply`) solo en una cuenta de prueba con `allowed_account_ids`, o contra un
    emulador. Los unitarios con `mock_provider` están en `terraform-core`. (fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/best-practices-for-testing.html)
18. CI: `fmt -check`, `validate`, TFLint con `.tflint.hcl` que active `tflint-ruleset-aws`, y un escáner
    (Checkov o `trivy config`). (fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/version.html; security.html)
19. Drift: `plan -detailed-exitcode` programado. No uses `-refresh-only` como señal con 1.17.0 y proveedor 6.70.0
    (da 2 sin drift). (fuente: security.html)
20. Para importar un recurso de otra región, usa el id `id@region`. (fuente: enhanced-region-support)

## Cuotas, límites y costos que importan aquí

- `max_retries` del proveedor: 25 por defecto; `retry_mode` admite `standard` o `adaptive`. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- Lock S3 nativo: GA desde Terraform 1.11; el lock es el objeto `<key>.tflock`. (fuente: backend.html)
- Data events de CloudTrail sobre el bucket del estado: 0,10 USD por 100 000, sin capa gratuita. Limítalos con
  un selector avanzado. (fuente: https://aws.amazon.com/cloudtrail/pricing/)
- Bucket del estado: S3 Standard 0,023 USD/GB-mes, PUT 0,005 y GET 0,0004 USD por 1 000. CMK propia: 1 USD/mes y
  0,03 USD por 10 000 solicitudes (20 000 gratis al mes). Con un estado de pocos MB, lo que más pesa es la CMK.
  (fuente: https://aws.amazon.com/s3/pricing/ y https://aws.amazon.com/kms/pricing/)

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| Poner un secreto en `.tfvars` o en un argumento normal "porque es `sensitive`" | `ephemeral`, `*_wo` o servicio gestionado; si no hay write-only, decisión escrita (práctica 15) |
| Cambiar `region` de un recurso creyendo que es una edición | Mira el plan: es destroy + create. Para mover, `import` con `id@region` en el nuevo sitio |
| Copiar `insecure`, `skip_credentials_validation` o el endpoint del emulador al entorno real | Copia los bloques sin esos argumentos y con `allowed_account_ids` y `assume_role` |
| Agregar un bloque `provider` sin consumidor | Bórralo o pásalo a un módulo; cada bloque extra pide su propio `allowed_account_ids` |
| Un recurso `awscc_*` sin etiquetas | `tags` con el componente en el recurso: `awscc` no hereda `default_tags` |
| Subir de mayor con avisos de deprecación pendientes (p. ej. `hash_key` de GSI) | Primero cero avisos en la última menor; luego la mayor (§3) |
| `force-unlock` sin saber quién tiene el lock | Mira quién escribió `<key>.tflock`; espera con `-lock-timeout` |
| Envolver un solo recurso en un módulo que repite todos sus argumentos | Usa el recurso directo; un módulo nombra una capacidad (§1) |

## Checklist de revisión

- [ ] La verificación del proyecto pasa: `fmt -check`, `validate` y el plan sin cambios.
- [ ] `grep -rn 'provider "' <carpeta de módulos>` vacío; cada módulo tiene `required_providers` con `source`.
- [ ] Ningún secreto en `.tf`, `.tfvars` ni outputs sin `sensitive`; lo que queda en el estado tiene decisión escrita.
- [ ] Si cambió una restricción de versión: `init -upgrade`, diff del lock revisado y CHANGELOG leído.
- [ ] Recurso nuevo con su componente: proveedor del componente o `tags` con el componente en un módulo mixto.
- [ ] Recursos globales (CloudFront, IAM, Route 53, Budgets) sin `region`; WAF y ACM de CloudFront en us-east-1.
- [ ] En un entorno real: backend con `use_lockfile`, `encrypt` y `kms_key_id`; `allowed_account_ids` y
      `assume_role` con `session_name` en todos los bloques; `grep -n 'insecure\|skip_\|endpoints' versions.tf` vacío.
- [ ] Si se suma `awscc`: versión en `required_providers`, lock regenerado, componente en cada recurso y decisión
      escrita.

## Contra un emulador local

- Sí: `fmt`, `validate`, `plan`, `apply`, y `terraform test` con `command = apply` contra el emulador (mismo
  patrón que AWS documenta con LocalStack). Los unitarios con `mock_provider` no necesitan emulador.
- `allowed_account_ids` en local usaría la cuenta ficticia del emulador. El proveedor busca la cuenta con
  `iam:GetUser`, luego `sts:GetCallerIdentity` y luego `iam:ListRoles`: que el emulador lo acepte se comprueba
  antes de confiar.
- Backend S3 con `use_lockfile` y `awscc` (Cloud Control API) contra un emulador: comprobar antes; si responde 501,
  interruptor `enable_*` en el módulo.
- No: permisos IAM reales, `allowed_account_ids` contra cuentas reales, data events de CloudTrail, costo.
