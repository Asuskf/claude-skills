# Prácticas detalladas: Terraform + proveedor AWS 6.x

Cada práctica: regla, porqué y fuente. Lo del lenguaje y la CLI (moved/import/removed, `sensitive`, `validation`,
`terraform test`, operadores de versión, lock file) está en `terraform-core`; aquí solo se enlaza. "PG" = Prescriptive Guidance "Best practices for using the Terraform AWS
Provider" (https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/).

## 1. Estructura del código

- **Root module por entorno; módulos por capacidad.** Un módulo vale si nombra algo de la arquitectura (red, capa
  de datos); no uno por tipo de recurso ni uno que lo envuelva todo. Si el mejor nombre es el tipo de recurso
  (`s3-bucket`), no hagas módulo. Herencia plana: uno o dos niveles como máximo; el root cablea los módulos.
  (fuente: PG structure.html)
- **Archivos estándar**: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf` (required_version +
  required_providers), `providers.tf` (solo en el root), `locals.tf`, `tests/`. Partir `main.tf` solo cuando
  cueste revisarlo, por propósito (`iam.tf`), no un archivo por servicio. (fuente: PG structure.html)
- **Data sources** junto al recurso que los usa; `data.tf` solo si son muchos. (fuente: PG structure.html)
- **.tfvars**: valores no sensibles por entorno; secretos nunca en un `.tfvars` versionado, sino como variables
  efímeras desde el almacén de secretos del pipeline. (fuente: PG structure.html)
- **scripts/ vs helpers/**: lo que Terraform ejecuta (`external`, `local-exec`) en `scripts/`; lo que corre una
  persona en `helpers/`. Preferir recursos a scripts porque Terraform no rastrea lo que hace un script.
  (fuente: PG structure.html)

## 2. Variables y outputs

- `type` en todas; `description` en todas (es la documentación del módulo). (fuente: PG structure.html)
- Sin `default` cuando depende del entorno (ids, cuentas); `nullable = false` si es obligatoria. Default solo
  literal. Vacíos (`""`, `[]`) solo si la API los acepta. (fuente: PG structure.html)
- Exponer una variable solo con motivo concreto: agregar después no rompe, quitar sí. (fuente: PG structure.html)
- Booleanos con nombre positivo (`enable_*`): encaja con los interruptores de funcionalidad. Unidades en el nombre
  (`log_retention_days`). (fuente: PG structure.html)
- Outputs desde atributos (`aws_s3_bucket.this.id`), no desde `var.*`: así el llamador depende del recurso y
  Terraform respeta el orden. Al menos un output por recurso relevante. (fuente: PG structure.html)

## 3. Versiones y lock file

- Root: `~> 6.0` (cualquier 6.x, no 7.0). Para fijar una menor: `~> 6.70.0`. Módulos reutilizables: `>= 6.0`.
  Ambos `required_version = ">= 1.11"`. (fuente: PG structure.html). Cómo leer cada operador: `terraform-core`,
  `references/modulos-proveedores.md` (prácticas 16-17). Módulos internos con `~> 6.0` obligan a tocarlos todos
  en una subida mayor.
- Versiones recientes del proveedor (leído el 2026-12-22): 6.72.0 (2026-11-04), 6.73.0 (2026-11-11), 6.74.0
  (2026-11-23) y 6.75.0 (2026-12-03, la última). 6.75.0 trae un cambio incompatible: `aws_ebs_encryption_by_default` usa
  la región como `id` (https://github.com/hashicorp/terraform-provider-aws/releases). 6.74.0 no trae cambios incompatibles ni deprecaciones; avisa si se
  fija `tags_all`, `tags` en un data source que no filtra por tags o `cluster_members` en `aws_rds_cluster`: un
  grep en el código dice si afecta. (fuente: https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md)
- 6.71.0 y 6.72.0 se compilaron con Go 1.27.3 y daban `TLS handshake timeout` detrás de equipos que inspeccionan
  TLS (proxies corporativos, Network Firewall). 6.73.0 lo corrige. No fijes esas dos versiones. (fuente: CHANGELOG)
- Los recursos `aws_lambdaweb_*` (Lambda Web Functions) existen desde 6.72.0; la pregunta de usarlos es de
  `aws-lambda`. (fuente: CHANGELOG)
- Versionar `.terraform.lock.hcl` en cada root; los módulos no lo necesitan (solo se lee el del root).
  (fuente: PG version.html)
- CI: `terraform init -lockfile=readonly` para que el job falle en vez de modificar el lock. (fuente: PG version.html)
- Si devs y CI usan sistemas distintos: `terraform providers lock -platform=linux_amd64 -platform=...`. Si
  Terraform siempre corre en el mismo contenedor Linux, un solo platform basta; si el CI usa otra arquitectura
  (arm64), agregarla. (fuente: PG version.html)
- TFLint: reglas `terraform_required_version` y `terraform_required_providers`; ruleset `tflint-ruleset-aws`.
  Fallar el CI si hay proveedores sin versión. (fuente: PG version.html)
- Dependabot o Renovate para proponer subidas; revisar que el lock traiga checksums de todas las plataformas.
  (fuente: PG version.html)
- Subida mayor en pasos: última de la mayor actual → plan sin avisos → cambiar restricción + `init -upgrade` →
  plan → no-prod → prod. (fuente: PG version.html y https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/version-6-upgrade)

## 4. Configuración del proveedor

- Orden de configuración: argumentos del provider > variables de entorno > credenciales compartidas > config
  compartida > contenedor > perfil de instancia. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- `allowed_account_ids` (o `forbidden_account_ids` si una config sirve a varias cuentas; son excluyentes): evita
  aplicar en la cuenta equivocada por un `AWS_PROFILE` viejo. Con cualquiera de los dos, el proveedor busca la
  cuenta: metadata de EC2 si hay perfil de instancia; si no, `iam:GetUser`, luego `sts:GetCallerIdentity` y luego
  `iam:ListRoles`. (fuente: PG security.html; registry docs, sección "Getting the Account ID", releída 2026-11-28)
- Con un bloque `provider "aws"` por componente, al crear un entorno real cada uno necesita su
  `allowed_account_ids` y su `assume_role`: un argumento olvidado en un bloque deja ese grupo sin guarda. Una
  `local` con la cuenta y el rol, repetida en todos, evita que diverjan. (fuente: registry docs)
- `assume_role { role_arn, session_name }`; admite encadenar roles con varios bloques. `assume_role_with_web_identity`
  para OIDC. Las variables de entorno no sirven para `assume_role`. (fuente: registry docs)
- `default_tags`: los tags del recurso suman o pisan (no se pueden excluir). `tags_all` muestra el resultado.
  También por `TF_AWS_DEFAULT_TAGS_<clave>`. No aplica a `aws_autoscaling_group` (usar `aws_default_tags` + bloque
  dinámico). (fuente: registry docs y guía resource-tagging)
- PG sugiere tags `Name, AppId, AppRole, AppPurpose, Environment, Project, CostCenter`. Un juego mínimo
  `Proyecto/Entorno/GestionadoPor` es un equivalente parcial; un `CostCenter` o dueño es útil para costos.
  (fuente: PG structure.html)
- `ignore_tags` para tags que pone otro sistema; no combinar `aws_ec2_tag` con el recurso padre (diff perpetuo).
  (fuente: guía resource-tagging)
- `insecure`, `skip_credentials_validation`, `skip_requesting_account_id`, `skip_metadata_api_check`,
  `s3_use_path_style` y `endpoints` son para implementaciones compatibles/locales. El soporte de endpoints propios
  es "best effort" y HashiCorp solo prueba contra AWS. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/custom-service-endpoints)
- Orden de endpoints: `endpoints` del provider > `AWS_IGNORE_CONFIGURED_ENDPOINT_URLS` > `AWS_ENDPOINT_URL_<SERVICIO>`
  > `AWS_ENDPOINT_URL` > config compartida > endpoint por defecto. Con solo `AWS_ENDPOINT_URL`, si faltara la
  variable el proveedor iría a AWS real; montar solo las credenciales del emulador (que AWS rechazaría) baja ese
  riesgo. (fuente: misma)
- `s3_us_east_1_regional_endpoint` está deprecado y se quita en 7.0. (fuente: registry docs, guía v6)

## 5. Región por recurso (6.x)

- `region` es opcional y computado; por defecto la del provider. Validado contra la partición. (fuente:
  https://registry.terraform.io/providers/hashicorp/aws/latest/docs/guides/enhanced-region-support)
- **Cambiar** `region` fuerza reemplazo; **quitarlo** no (se usa el valor del estado). (fuente: misma)
- Importar en otra región: `id@region`. Migrar de alias por región a `region`: subir a 6.0, `apply -refresh-only`,
  luego cambiar `provider = aws.x` por `region = "..."`. (fuente: misma)
- Globales sin `region`: CloudFront, IAM (y `aws_caller_identity`), Route 53, Budgets, Organizations, Cost Explorer,
  WAF Classic. `aws_default_tags`, `aws_partition`, `aws_regions` son meta-globales. (fuente: misma)
- El alias por región sigue siendo válido (no está deprecado). WAFv2 con scope CLOUDFRONT y ACM para
  CloudFront deben ir a us-east-1. Con `region = "us-east-1"` en esos recursos, el módulo de borde no necesita un
  alias de us-east-1: se quitan bloques `provider` y `configuration_aliases`. Cada bloque menos es un
  `allowed_account_ids` y un `assume_role` menos en un entorno real. Migración según la guía: `apply -refresh-only`
  y luego cambiar `provider = aws.x` por `region`; confirmarlo con un plan sin reemplazos. Es una decisión, no un
  cambio automático. (fuente: misma)
- `data "aws_region"`: usar `.region`; `.name` está deprecado. `aws_s3_bucket`: usar `bucket_region`. (fuente:
  guía v6)

## 6. Cambios de 6.0 que suelen importar

- `aws_wafv2_web_acl`: `enable_machine_learning` de Bot Control pasa a `false` por defecto. Si se usa Bot
  Control, fijarlo explícito. (fuente: guía v6)
- `aws_instance.user_data` se guarda en claro: nunca secretos ahí. (fuente: guía v6)
- `aws_flow_log`: `log_group_name` eliminado, usar `log_destination` (si se agregan Flow Logs). (fuente: guía v6)
- `aws_guardduty_detector.datasources` deprecado: usar `aws_guardduty_detector_feature`. (fuente: guía v6)
- `aws_dynamodb_table`: en 6.73 los `hash_key`/`range_key` de `global_secondary_index` están deprecados a favor de
  `key_schema`; el `hash_key` de tabla figura como requerido. (fuente: https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/dynamodb_table — leído parcialmente, solo argumentos)

## 7. Estado y backend

- S3 con lock nativo (`use_lockfile = true`, Terraform >= 1.11). DynamoDB para lock deprecado. Migración: poner
  ambos, `init -reconfigure`, y quitar `dynamodb_table` cuando todos usen >= 1.11. (fuente: PG backend.html)
- `encrypt = true` + `kms_key_id` (sin `encrypt` se ignora la clave). Bucket Key para bajar llamadas a KMS.
  (fuente: PG backend.html y security.html)
- `assume_role` propio en el backend: separa el acceso al estado del rol que cambia recursos. (fuente: PG backend.html)
- Permisos mínimos para un estado: `s3:ListBucket` con condición `s3:prefix`; `GetObject/PutObject` en la clave;
  `GetObject/PutObject/DeleteObject` en `<key>.tflock`; `kms:Decrypt/Encrypt/GenerateDataKey`. El rol de solo
  `plan` también toma el lock. (fuente: PG security.html)
- Bucket: versionado (restaurar estados), AWS Backup opcional, política que niega `s3:*` sin TLS, BPA, ownership
  "bucket owner enforced". (fuente: PG backend.html)
- Un backend por entorno, idealmente en la cuenta del entorno; prod de solo lectura salvo pipeline y break-glass;
  workspaces no aíslan lo suficiente. (fuente: PG backend.html)
- Auditoría: data events de CloudTrail solo sobre el bucket de estado (selector avanzado `eventCategory = Data`,
  `resources.type = AWS::S3::Object`, ARN con prefijo). Alerta EventBridge cuando alguien distinto del pipeline
  borra un `.tflock`. (fuente: PG backend.html)
- `-lock-timeout=5m` para esperar el lock en vez de fallar. (fuente: PG backend.html)

## 8. Secretos fuera del estado

- `sensitive = true` oculta en CLI pero el valor queda en el estado. (fuente: PG security.html)
- Recursos efímeros (>= 1.10): `ephemeral "aws_secretsmanager_secret_version"` lee sin guardar; admite
  `version_stage` (por defecto `AWSCURRENT`) y `jsondecode`. (fuente: registry ephemeral secretsmanager_secret_version)
- Write-only (>= 1.11): `password_wo` (RDS), `secret_string_wo` (Secrets Manager), `value_wo` (SSM). Solo se envían
  cuando cambia `*_wo_version`; incrementar para rotar. (fuente: PG security.html y registry secretsmanager_secret_version)
- `aws_secretsmanager_secret_version` maneja una versión concreta: si una rotación crea otra, el recurso sigue
  apuntando a la suya. Para leer la vigente, data source o ephemeral. (fuente: registry secretsmanager_secret_version)
- Preferir secretos gestionados por el servicio (`manage_master_user_password`): Terraform nunca los ve y el
  servicio rota. No aplica a una instancia RDS origen de réplica de lectura (salvo SQL Server y Db2).
  (fuente: PG security.html)
- Una clave de API generada en Terraform: `ephemeral "random_password"` + `secret_string_wo`. Cargar el valor
  fuera de Terraform también cumple. (fuente: PG security.html)
- Excepción típica: un `random_password` que alimenta un `custom_header` de CloudFront, que no tiene write-only,
  deja el valor en el estado. Pasar el secreto a `secret_string_wo` no gana nada mientras el valor siga en el estado
  por CloudFront. Lo que mitiga es el estado cifrado y con acceso acotado, con la decisión escrita. (fuente:
  PG security.html)
- Nombres, etiquetas y rotación de los secretos: skill `aws-secrets-manager`. Qué hace `sensitive` y qué queda en
  el estado, en general: `terraform-core`, `references/estado.md`.

## 9. Refactor e importación

- La mecánica de `moved`, `removed`, `import` y `terraform query` es del lenguaje: `terraform-core`,
  `references/estado.md`. Aquí solo lo propio del proveedor AWS.
- Importar en otra región: id `id@region` (o `region` en el bloque `import`). (fuente: enhanced-region-support)
- Import con `identity` (>= 1.12) en los recursos AWS que lo soportan, como `aws_secretsmanager_secret_version`.
  (fuente: registry secretsmanager_secret_version)
- Migrar los GSI de `hash_key` a `key_schema` debe salir con plan sin destroy de tablas: revisar que el plan solo
  cambie el esquema del GSI en el estado. **POR VERIFICAR** que el cambio sea en sitio en 6.73.

## 10. Pruebas

- `validation`, condiciones, `check`, `terraform test`, `mock_provider` y `expect_failures` son del lenguaje:
  `terraform-core`, `references/validacion-tests.md` (trae un ejemplo). Lo propio de AWS:
- Con `mock_provider "aws"`, fija `defaults` para los ARN y otros valores que el código parsea; `mock_ephemeral`
  (>= 1.17) cubre `ephemeral "aws_secretsmanager_secret_version"`. (fuente: PG best-practices-for-testing.html)
- Integración: `command = apply`, cuenta de prueba aparte, provider con `allowed_account_ids` y tags que marquen
  lo creado. `terraform test` destruye lo creado incluso si falla una aserción. Separar archivos y filtrar con
  `-filter=tests/unit.tftest.hcl`. (fuente: misma)
- Patrón AWS: `terraform test` contra un emulador en Docker (LocalStack); en CI levantar el contenedor, `init`,
  `validate`, `fmt --check`, `plan`, `test`, y bajar el contenedor con `if: always()`. No correr el emulador en
  modo privilegiado. (fuente: https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/test-aws-infra-localstack-terraform.html)

## 11. Seguridad del pipeline y CI

- Rol de Terraform con mínimo privilegio; empezar vacío y agregar; Access Analyzer para generar políticas desde
  CloudTrail. (fuente: PG security.html)
- Local: perfil SSO (`aws sso login`) o `aws login` (CLI >= 2.32.0; Terraform >= 1.15 para el backend S3 y
  proveedor >= 6.23.0 lo aceptan). Seleccionar el perfil con `AWS_PROFILE`, no en el código. (fuente: PG security.html)
- Separar el rol de plan (lectura + lock) del de apply (con aprobación). Con CI en CodeBuild, un rol por cuenta:
  el detalle está en `aws-codebuild`. PG documenta GitHub Actions con OIDC (`aud`, `sub` y `ref` en la trust
  policy); ver la skill `github`. (fuente: PG security.html)
- tflint sin `.tflint.hcl` solo aplica las reglas de Terraform que trae por defecto (entre ellas
  `terraform_required_version/providers`). Para el ruleset AWS hace falta un `.tflint.hcl` con el plugin
  `tflint-ruleset-aws` y su versión fija, más `tflint --init` en el CI. (fuente: PG version.html)
- En CI: `aws accessanalyzer validate-policy` sobre las políticas que gestiona Terraform; `check-no-new-access`.
  (fuente: PG security.html)
- Escaneo estático: Checkov, `trivy config`, TFLint + ruleset AWS. Pre-commit con fmt, validate, tflint, escáner y
  terraform-docs. (fuente: PG security.html y structure.html)
- Policy as code: Sentinel, OPA o "Terraform policy" (HCL, beta); en 1.17.0 `plan -policies` sale 0 aunque falle
  una política: fallar el job leyendo el JSON. Sin HCP Terraform suelen bastar escáner + tflint.
  (fuente: PG security.html)
- Drift: `plan -detailed-exitcode` programado; no usar `-refresh-only -detailed-exitcode` (falso 2 con 1.17.0 y
  6.70.0); no usar `-minimal-refresh`. (fuente: PG security.html)

## 12. Módulos de la comunidad

- Buscar antes de escribir (namespace `aws-ia` verificado de AWS; `terraform-aws-modules` no verificado).
  Fijar versión exacta o commit SHA; el lock no cubre módulos. Revisar dependencias anidadas. (fuente:
  https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/community.html)

## 13. Proveedor `awscc` (Cloud Control)

Por qué importa: el proveedor `aws` 6.74.0 no expone el escalado de la fleet de GameLift ni `server_sdk_version`
del build. `awscc_gamelift_fleet` y `awscc_gamelift_build` sí (detalle en `aws-gamelift-servers`). La otra vía es
la CLI tras el apply.

- `awscc` se genera entero de los esquemas del registro de CloudFormation y opera con Cloud Control API. Se
  regenera cada semana. Lo que CloudFormation no tiene, `awscc` tampoco: MMDSv2 del runtime de AgentCore no sale
  por ninguno de los dos (ver `aws-bedrock-agentcore`). (fuente: https://github.com/hashicorp/terraform-provider-awscc/blob/main/docs/index.md, leído 2026-11-28)
- Argumentos: `region`, `assume_role` (con `session_name`, `tags`, `transitive_tag_keys`),
  `assume_role_with_web_identity`, `insecure`, `endpoints` (`cloudcontrolapi`, `iam`, `sso`, `sts`) y `max_retries`
  (25). `role_arn` es el rol de servicio de CloudFormation, distinto de `assume_role`. (fuente: misma)
- Su documentación no trae `default_tags` ni `allowed_account_ids`. Consecuencias:
  - La etiqueta de componente va escrita en cada recurso `awscc_*`; si no, el recurso queda sin grupo y una Cost
    Category por etiqueta no lo reparte.
  - La guarda de cuenta no aplica a `awscc`. Los recursos `aws` del mismo root sí cortan el plan si la cuenta es
    otra, siempre que compartan credenciales.
  (fuente: misma)
- Mezclar dos proveedores en un módulo: el módulo declara los dos en `required_providers` y el root le pasa
  ambos por `providers`. Cada uno tiene su restricción, su entrada en el lock y su propio ritmo de versiones;
  `init -upgrade` sube los dos. Cómo pasar proveedores a un módulo: `terraform-core`,
  `references/modulos-proveedores.md`. (fuente: PG structure.html)
- Un recurso que `aws` gestiona no se gestiona también desde `awscc`: dos dueños dan diff perpetuo (mismo
  principio que los recursos de attachment, §1). (fuente: PG structure.html)
- Contra un emulador, comprobar que implemente Cloud Control API; si responde 501, interruptor `enable_*`.
- `awscc` o CLI es una decisión: escríbela con su alternativa rechazada.
