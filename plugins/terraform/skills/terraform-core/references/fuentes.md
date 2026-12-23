# Fuentes de terraform-core

Unión de las tablas de fuentes de cada `references/<area>.md` (leídas el 2026-11-21). Solo
developer.hashicorp.com/terraform y github.com/hashicorp. Área: A lenguaje · B módulos y proveedores · C estado ·
D validación y tests · E CLI.

| URL | Título | Qué se tomó (primera área que la citó) | Áreas |
|---|---|---|---|
| https://developer.hashicorp.com/terraform/language | Configuration Language | índice, versión v1.17.x | A |
| https://developer.hashicorp.com/terraform/language/style | Style Guide | formato, archivos, nombres, orden, variables, outputs, locals, count vs for_each, comentarios | A |
| https://developer.hashicorp.com/terraform/language/syntax/configuration | Syntax | UTF-8, LF, identificadores, comentarios | A |
| https://developer.hashicorp.com/terraform/language/files | Files and configuration structure | directorio = módulo, documento único, root module | A |
| https://developer.hashicorp.com/terraform/language/block/resource | resource block | meta-argumentos, lifecycle `destroy`, `action_trigger`, `terraform_data` | A, D |
| https://developer.hashicorp.com/terraform/language/meta-arguments | Meta-arguments | panorama de los seis meta-argumentos | A |
| https://developer.hashicorp.com/terraform/language/meta-arguments/count | count | conocido en el plan, `count.index`, condicional | A |
| https://developer.hashicorp.com/terraform/language/meta-arguments/for_each | for_each | tipos, `toset`, sensibles, funciones impuras, encadenado | A |
| https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle | lifecycle | literales, create_before_destroy, prevent_destroy, ignore_changes, replace_triggered_by, condiciones, action_trigger | A |
| https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on | depends_on | último recurso, efecto en el plan | A |
| https://developer.hashicorp.com/terraform/language/block/variable | variable block | argumentos, sensitive, nullable, ephemeral (1.10), const, deprecated (1.15) | A, D |
| https://developer.hashicorp.com/terraform/language/values/variables | Input variables | precedencia de valores, avisos de no declaradas | A |
| https://developer.hashicorp.com/terraform/language/block/output | output block | type, sensitive, ephemeral solo en hijos, deprecated | A, D |
| https://developer.hashicorp.com/terraform/language/block/locals | locals block | sintaxis y alcance | A |
| https://developer.hashicorp.com/terraform/language/block/data | data block | meta-argumentos, condiciones | A |
| https://developer.hashicorp.com/terraform/language/data-sources | Data sources | lectura en plan vs. diferida al apply | A |
| https://developer.hashicorp.com/terraform/language/resources/ephemeral | Ephemeral resources | no van al estado; write-only `_wo` | A |
| https://developer.hashicorp.com/terraform/language/expressions/references | References to named values | path.*, workspace, formas de count/for_each, sensibles, desconocidos | A |
| https://developer.hashicorp.com/terraform/language/expressions/type-constraints | Type constraints | colecciones, estructurales, `any`, `optional()` | A |
| https://developer.hashicorp.com/terraform/language/expressions/conditionals | Conditional expressions | unificación de tipos, `one()` | A |
| https://developer.hashicorp.com/terraform/language/expressions/for | for expressions | tupla vs. objeto, `if`, agrupado, orden | A |
| https://developer.hashicorp.com/terraform/language/expressions/splat | Splat expressions | `[*]`, valor único, forma vieja `.*` | A |
| https://developer.hashicorp.com/terraform/language/expressions/dynamic-blocks | dynamic blocks | sintaxis, límites, no abusar | A |
| https://developer.hashicorp.com/terraform/language/functions | Functions | categorías, funciones de proveedor, deprecadas | A |
| https://developer.hashicorp.com/terraform/language/modules | Modules overview | root/child, fases develop-distribute-provision | B |
| https://developer.hashicorp.com/terraform/language/modules/develop | Creating modules | cuándo escribir un módulo, envoltorios finos, árbol plano | B |
| https://developer.hashicorp.com/terraform/language/modules/develop/structure | Standard module structure | archivos, README, descripciones, rutas relativas, examples | B |
| https://developer.hashicorp.com/terraform/language/modules/develop/composition | Module composition | árbol plano, inversión de dependencias, objetos, creación condicional, solo datos | B |
| https://developer.hashicorp.com/terraform/language/modules/develop/providers | Providers within modules | sin `provider` en hijos, herencia, `configuration_aliases`, legado | B |
| https://developer.hashicorp.com/terraform/language/modules/develop/publish | Publish modules | registro público/privado, otras fuentes | B |
| https://developer.hashicorp.com/terraform/language/modules/develop/refactoring | Refactor modules | `moved` a módulos, encadenar, no borrar | B, C |
| https://developer.hashicorp.com/terraform/language/modules/sources | Module sources | local, registro, git `ref`/`depth`, `init` al cambiar | B |
| https://developer.hashicorp.com/terraform/language/modules/configuration | Use modules | salidas, `-replace`, `const = true` | B |
| https://developer.hashicorp.com/terraform/language/block/module | module block reference | `source`, `version`, `providers`, meta-argumentos | B |
| https://developer.hashicorp.com/terraform/language/providers | Providers overview | instalación, caché, lock versionado, tiers | B |
| https://developer.hashicorp.com/terraform/language/providers/requirements | Provider requirements | `required_providers`, direcciones, `>=` vs `~>`, proveedor integrado | B |
| https://developer.hashicorp.com/terraform/language/block/provider | provider block reference | `alias`, `version` deprecado, valores conocidos | B |
| https://developer.hashicorp.com/terraform/language/block/terraform | terraform block reference | `required_version`, solo constantes | B |
| https://developer.hashicorp.com/terraform/language/expressions/version-constraints | Version constraints | operadores, `~>`, prereleases, buenas prácticas | B |
| https://developer.hashicorp.com/terraform/language/files/dependency-lock | Dependency lock file | alcance, `-upgrade`, `h1`/`zh`, `providers lock -platform` | B, E |
| https://developer.hashicorp.com/terraform/language/state/remote-state-data | terraform_remote_state | riesgo del estado completo, alternativas | B |
| https://developer.hashicorp.com/terraform/registry/modules/publish | Publishing modules (registry) | nombre del repo, tags semver | B |
| https://github.com/hashicorp/terraform-config-inspect/issues/145 | Issue const variables | `const` llegó en 1.15.0 | B |
| https://github.com/hashicorp/terraform/issues/38788 | Issue const + tftest | fallo de `init` con `.tftest.hcl` (1.15.7) | B |
| https://developer.hashicorp.com/terraform/language/state | State | Propósito, no editar JSON, usar -json | C |
| https://developer.hashicorp.com/terraform/language/state/purpose | Purpose of state | Uno a uno, metadatos, caché, equipos | C |
| https://developer.hashicorp.com/terraform/language/state/locking | State locking | Bloqueo automático, -lock=false, force-unlock | C |
| https://developer.hashicorp.com/terraform/language/state/sensitive-data | Sensitive data in state | sensitive vs ephemeral vs write-only, versiones | C |
| https://developer.hashicorp.com/terraform/language/state/workspaces | Workspaces | Qué son, backends que las soportan | C |
| https://developer.hashicorp.com/terraform/cli/workspaces | CLI workspaces | Cuándo no usarlas, alternativa root por entorno | C |
| https://developer.hashicorp.com/terraform/language/state/remote | Remote state | Compartir salidas, bloqueo remoto | C |
| https://developer.hashicorp.com/terraform/language/state/refactor | Refactor state | removed + import entre estados, 1.7+ | C |
| https://developer.hashicorp.com/terraform/language/state/remove | Remove a resource from state | removed con destroy = false | C |
| https://developer.hashicorp.com/terraform/language/backend | Backend block | Reglas, parcial, migración, secretos en .terraform | C |
| https://developer.hashicorp.com/terraform/language/backend/local | local backend | path, workspace_dir, flags legados | C |
| https://developer.hashicorp.com/terraform/language/backend/s3 | s3 backend | use_lockfile, permisos, cifrado, endpoints, best effort | C |
| https://developer.hashicorp.com/terraform/language/block/moved | moved block | from/to, renombre antes del plan | C |
| https://developer.hashicorp.com/terraform/language/block/removed | removed block | lifecycle.destroy, provisioners de destrucción | C |
| https://developer.hashicorp.com/terraform/language/import | Import overview | Flujos individual, masivo y generado | C |
| https://developer.hashicorp.com/terraform/language/block/import | import block | to, id/identity, for_each, provider | C |
| https://developer.hashicorp.com/terraform/language/import/single-resource | Import a single resource | Pasos, idempotencia, módulos, dejar el bloque | C |
| https://developer.hashicorp.com/terraform/language/import/generating-configuration | Generate configuration | -generate-config-out, experimental, conflictos | C |
| https://developer.hashicorp.com/terraform/language/manage-sensitive-data/ephemeral | Ephemeral values | Recursos efímeros y write-only con ejemplos | C |
| https://developer.hashicorp.com/terraform/language/block/ephemeral | ephemeral block | Dónde se pueden usar, open/renew/close | C |
| https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only | Write-only arguments | 1.11+, *_wo_version, rotación | C |
| https://developer.hashicorp.com/terraform/cli/commands/state/mv | terraform state mv | Uso, -dry-run, -lock-timeout, mismo tipo | C |
| https://developer.hashicorp.com/terraform/cli/commands/state/rm | terraform state rm | Uso, preferir removed, comillas por shell | C |
| https://developer.hashicorp.com/terraform/cli/commands/state/list | terraform state list | Filtros por dirección e -id | C |
| https://developer.hashicorp.com/terraform/cli/commands/state/show | terraform state show | Uso, -json desde 1.16 | C |
| https://developer.hashicorp.com/terraform/language/validate | Validate your configuration | Tipos, orden, bloqueo vs aviso, versiones | D |
| https://developer.hashicorp.com/terraform/language/expressions/custom-conditions | Custom conditions (sirve el mismo contenido de validate) | Pre vs post, error_message, valores desconocidos | D |
| https://developer.hashicorp.com/terraform/language/block/check | check block | data anidado, depends_on, avisos | D |
| https://developer.hashicorp.com/terraform/language/tests | Tests | run, variables, providers, module, estado, expect_failures, paralelo | D |
| https://developer.hashicorp.com/terraform/language/tests/mocking | Provider mocking | mock_provider, defaults, override_*, override_during, tfmock | D |
| https://developer.hashicorp.com/terraform/cli/commands/test | terraform test | Opciones, directorio `tests`, descubrimiento | D |
| https://developer.hashicorp.com/terraform/cli/commands/validate | terraform validate | Qué revisa, init -backend=false, JSON | D, E |
| https://developer.hashicorp.com/terraform/tutorials/configuration-language/custom-conditions | Tutorial custom conditions | Uso práctico pre/post, todas las fallas reportadas | D |
| https://developer.hashicorp.com/terraform/tutorials/configuration-language/checks | Tutorial checks | check_results, casos de uso | D |
| https://developer.hashicorp.com/terraform/tutorials/configuration-language/test | Tutorial test | Layout tests/setup, overrides para lo lento | D |
| https://github.com/hashicorp/terraform/blob/v1.9/CHANGELOG.md | CHANGELOG v1.9 | Validación cruzada, versión en provider de tests | D |
| https://github.com/hashicorp/terraform/blob/v1.17/CHANGELOG.md | CHANGELOG v1.17 | Mock de ephemeral, experimentales alpha, 1.17.2; releído el 2026-12-22: 1.17.3 y variables `const` en `required_providers` | D, E |
| https://raw.githubusercontent.com/hashicorp/terraform/v1.7/CHANGELOG.md | CHANGELOG v1.7 | `import` con `for_each` desde 1.7.0 (leído el 2026-12-22) | C |
| https://github.com/hashicorp/terraform/issues/38788 | Issue 38788 | Cerrado; PR enlazado #38950 en 1.16.1 (leído el 2026-12-22) | E |
| https://github.com/hashicorp/terraform/issues/35846 | Issue 35846 | Rareza al referenciar data en validation | D |
| https://developer.hashicorp.com/terraform/cli/commands/init | Command: init | `-upgrade`, `-lockfile=readonly`, `-backend-config`, `-migrate-state`/`-reconfigure`, `const`, idempotencia | E |
| https://developer.hashicorp.com/terraform/cli/commands/plan | Command: plan | modos, `-target`, `-replace`, `-out`, `-detailed-exitcode`, `-lock`, `-minimal-refresh` | E |
| https://developer.hashicorp.com/terraform/cli/commands/apply | Command: apply | plan guardado, `-auto-approve`, sin rollback | E |
| https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform | Running Terraform in automation | flujo no interactivo, un plan pendiente, plan en otra máquina | E |
| https://developer.hashicorp.com/terraform/cli/config/environment-variables | Environment variables | `TF_*`, `TF_IN_AUTOMATION` cosmético, `TF_INPUT` | E |
| https://developer.hashicorp.com/terraform/cli/config/config-file | CLI configuration file | caché de plugins, `provider_installation`, ubicación en Windows | E |
| https://developer.hashicorp.com/terraform/cli/commands/providers/lock | Command: providers lock | `-platform`, espejos, `-enable-plugin-cache` | E |
| https://developer.hashicorp.com/terraform/cli/commands/fmt | Command: fmt | `-check`, `-recursive`, estilo cambia entre versiones | E |
| https://developer.hashicorp.com/terraform/cli/commands/output | Command: output | `-json`, `-raw`, secretos en claro | E |
| https://developer.hashicorp.com/terraform/cli/commands/show | Command: show | `-json` de plan y estado | E |
| https://developer.hashicorp.com/terraform/cli/commands/graph | Command: graph | `-type`, `-draw-cycles` | E |
| https://developer.hashicorp.com/terraform/cli/commands/console | Command: console | lock, uso por tubería, `-plan` | E |
| https://developer.hashicorp.com/terraform/internals/debugging | Debugging Terraform | niveles de `TF_LOG`, core/proveedor, log no estable | E |
| https://developer.hashicorp.com/terraform/language/v1-compatibility-promises | Terraform v1.x compatibility promises | comandos protegidos, interfaces estables | E |
| https://developer.hashicorp.com/terraform/language/upgrade-guides | Upgrading to Terraform v1.17 | sin cambios incompatibles | E |
