---
name: terraform-core
description: Especialista en el lenguaje y la CLI de Terraform 1.17 (docs de HashiCorp). Úsala al escribir o revisar HCL (variables, outputs, count/for_each, lifecycle, depends_on, dynamic, funciones), al diseñar módulos y pasarles proveedores, al renombrar sin recrear (moved, removed, import), al decidir qué queda en el estado (sensitive, ephemeral, write-only), al agregar validation, precondition, check o terraform test con mock_provider, y al tocar el wrapper o el CI que corre Terraform (init, lock file, plan -out, -detailed-exitcode, -input=false, TF_*). Frases "agrega una validación", "si enable_x exige otra variable", "precondición", "check block", "test de Terraform", "tftest", "mock_provider", "count o for_each", "renombrar sin recrear", "soltar un recurso del estado", "el secreto queda en el estado", "nullable", "prevent_destroy", "configuration_aliases", "const = true", "plan guardado", "-target", "se colgó el plan", "sube Terraform". El proveedor AWS va en terraform-aws.
---

# Terraform 1.17 (lenguaje y CLI)

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/terraform-core.md`, léelo antes de aplicar esta skill: ahí
están cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo
genérico.

Base de URLs: `https://developer.hashicorp.com/terraform/` (`tf/`). Cada práctica de abajo dice qué reference leer.

| Reference | Léela cuando... |
|---|---|
| [lenguaje.md](references/lenguaje.md) | escribas variables, outputs, `count`/`for_each`, `lifecycle`, expresiones o funciones |
| [modulos-proveedores.md](references/modulos-proveedores.md) | crees un módulo, le pases un alias de proveedor, cambies una restricción de versión o el lock |
| [estado.md](references/estado.md) | renombres, sueltes o adoptes un recurso, o un secreto pueda acabar en el estado |
| [validacion-tests.md](references/validacion-tests.md) | agregues `validation`, `precondition`, `check` o un `.tftest.hcl` (trae un ejemplo listo) |
| [cli.md](references/cli.md) | toques el wrapper que corre Terraform, el CI o subas de versión de Terraform |
| [fuentes.md](references/fuentes.md) | necesites la URL exacta de una práctica (unas 100 páginas) |

**Reparto:** el proveedor AWS (bloques `provider`, backend S3, `default_tags`, `region`, `ephemeral` y `*_wo` de
AWS, `awscc`, tflint-ruleset-aws) está en `terraform-aws`. Vecinas: `aws-codebuild` (CI en CodeBuild).
Fuera de alcance: HCP Terraform, Enterprise, Stacks, Terraform Policy (`-policies`), proveedores propios y CDKTF.

## Patrón recomendado

- Versión de Terraform fijada en un solo sitio (p. ej. imagen oficial en Docker) y la misma en el CI.
- Un root module por entorno, que cablea módulos internos por ruta relativa en árbol plano y pasa a cada uno el
  proveedor que le toca. Sin workspaces para separar entornos.
- Lo opcional se enciende con `enable_*` + `count` sobre un `bool`, nunca sobre un ARN.
- Verificación: `fmt -check -recursive`, `validate`, `plan -detailed-exitcode` (solo vale 0) y `terraform test`.
- CI: `fmt -check`, `init -backend=false -input=false -lockfile=readonly`, `validate` y tflint.

## Buenas prácticas (las que más pesan)

Lenguaje ([lenguaje.md](references/lenguaje.md))
1. `count` y las claves de `for_each` deben conocerse en el plan: usa un `bool` o claves literales. Usa `for_each`
   con claves estables cuando los elementos tienen identidad (una AZ, un bucket). (fuente: tf/language/meta-arguments/for_each)
2. `lifecycle` solo admite literales: `prevent_destroy` no puede depender de una variable, y deja de proteger si
   se borra el bloque. Para datos, usa `deletion_protection` del servicio. (fuente: tf/language/meta-arguments/lifecycle)
3. `depends_on` es el último recurso: vuelve el plan más conservador y difiere los data sources al apply. Lleva un
   comentario con la dependencia oculta que cubre. (fuente: tf/language/meta-arguments/depends_on)
4. Variables y outputs con `type` y `description`, sin `type = any`. Pon `nullable = false` donde un `null` rompería
   la lógica (interruptores `bool`, `""` como "apagado"). (fuente: tf/language/style · tf/language/block/variable)
5. Dentro de un módulo hijo, rutas con `path.module`, no `path.root`. (fuente: tf/language/expressions/references)
6. `try()` y `can()` se tragan cualquier error. Si esperas un `null`, compáralo explícitamente.
   (fuente: tf/language/functions)

Módulos y proveedores ([modulos-proveedores.md](references/modulos-proveedores.md))
7. Ningún bloque `provider` en módulos hijos; cada uno declara su `required_providers`. Los alias se piden con
   `configuration_aliases` y se pasan con el mapa `providers`, que anula la herencia: incluye también el default.
   (fuente: tf/language/modules/develop/providers)
8. Árbol plano: el root compone y los módulos reciben lo compartido por variables. Nada de
   `terraform_remote_state` entre entornos. (fuente: tf/language/modules/develop/composition · tf/language/state/remote-state-data)
9. Versiones: HashiCorp pide `>=` en módulos reutilizables y `~>` solo en el root (`~> 6.0` admite 6.x, no 7.0).
   Un repo puede elegir `~>` también en módulos internos, con el costo de tocarlos todos en una mayor. El
   `.terraform.lock.hcl` se versiona y solo cubre proveedores: sube con `init -upgrade` y revisa su diff.
   (fuente: tf/language/providers/requirements · tf/language/expressions/version-constraints · tf/language/files/dependency-lock)

Estado y refactor ([estado.md](references/estado.md))
10. `sensitive` solo oculta en pantalla: el valor queda en el estado y en `output -json`. Para no guardarlo, usa
    `ephemeral` (1.10+) o argumentos write-only (1.11+), y rota subiendo `*_wo_version`.
    (fuente: tf/language/manage-sensitive-data)
11. Todo cambio de dirección se declara con `moved` (renombre, `count` a `for_each` con un `moved` por índice,
    mover a un módulo). No borres un `moved` mientras algún estado no lo haya aplicado. (fuente: tf/language/block/moved)
12. Para soltar un recurso sin destruirlo: `removed { lifecycle { destroy = false } }`. Para adoptarlo: bloque
    `import`. Se prefieren a `state rm` y `state mv` porque se ven en el plan. (fuente: tf/language/block/removed · tf/language/block/import)
13. Un entorno = un root module con su backend. Las workspaces comparten backend y credenciales: no separan dev de
    prod. (fuente: tf/cli/workspaces)

Validación y tests ([validacion-tests.md](references/validacion-tests.md))
14. Elige el mecanismo: `validation` (entrada, corta el plan), `precondition`/`postcondition` (supuestos de un
    recurso; cortan, pero una postcondición no deshace lo aplicado) o `check` (solo avisa). (fuente: tf/language/validate)
15. Desde 1.9 una `validation` puede mirar otras variables ("si `enable_db`, exige `db_sg_id`"). Pon la regla
    en una sola de las dos variables. (fuente: CHANGELOG v1.9 en github.com/hashicorp/terraform)
16. Test unitario = `command = plan` + `mock_provider "aws" {}`: sin emulador ni credenciales. Fija `defaults` para
    los ARN que se parsean y usa `expect_failures` siempre con `command = plan`. (fuente: tf/language/tests · tf/language/tests/mocking)

CLI y automatización ([cli.md](references/cli.md))
17. En scripts, `-input=false` (o `TF_INPUT=0`). `TF_IN_AUTOMATION` solo cambia los mensajes. (fuente: tf/cli/commands/plan · tf/cli/config/environment-variables)
18. Contra un entorno real: `plan -out=tfplan` y luego `apply tfplan`. El plan guardado lleva configuración y
    valores en claro: no se commitea ni se publica. (fuente: tf/cli/commands/plan · tutorials/automation/automate-terraform)
19. Los scripts solo dependen de interfaces estables: códigos de salida, `-json` y `-raw`. `-target` solo en
    emergencias, y `-replace` en vez de `taint`. (fuente: tf/language/v1-compatibility-promises · tf/cli/commands/plan)
20. Novedades de 1.17 con cuidado: `-minimal-refresh` ignora el drift de lo que no cambia (no lo uses al subir el
    proveedor) y las variables en `required_providers` rompen con Terraform < 1.17. (fuente: tf/cli/commands/plan · CHANGELOG v1.17)

## Antipatrones y errores frecuentes

| No hagas | En su lugar |
|---|---|
| Confiar en `sensitive = true` para sacar un secreto del estado | `ephemeral`, write-only o un servicio gestionado (práctica 10) |
| `count = length(var.lista)` sobre cosas con identidad | `for_each` con claves estables; al migrar, un `moved` por índice |
| `prevent_destroy = var.x` (es un error) | Literal en `lifecycle` o `deletion_protection` del recurso |
| `expect_failures` con `command = apply` | `command = plan` en ese `run` |
| Borrar un `moved` o `removed` "porque ya se aplicó" | Dejarlo hasta que todos los estados lo hayan aplicado |
| `state rm` / `state mv` a mano | Bloques `removed`, `moved` e `import`, que salen en el plan |
| Workspaces para separar dev y prod | Un directorio por entorno con su backend |
| `-target` como flujo normal | Partir la configuración; `-target` solo para recuperar un error |
| `terraform_remote_state` para leer otro entorno (expone todo su estado) | Publicar el dato en Parameter Store y leerlo con su data source |
| Copiar `-lock=false` de la verificación local a un entorno con backend compartido | `-lock-timeout=60s` con el backend S3 |

## Checklist de revisión

- [ ] `count` y `for_each` dependen de `bool` o de claves literales (nada `known after apply`).
- [ ] Cada variable nueva tiene `type` y `description`; las que dependen de otra llevan `validation`; los
      interruptores, `nullable = false`.
- [ ] Cada output nuevo tiene `description`; si toca un secreto, `sensitive = true` y una decisión escrita.
- [ ] `grep -rn 'provider "' <carpeta de módulos>` no imprime nada; los alias llegan por `configuration_aliases`.
- [ ] Un renombre o cambio de dirección lleva `moved`, y el plan dice "has moved to", no destroy/create.
- [ ] Cada `depends_on` nuevo tiene un comentario en la misma línea o encima.
- [ ] Cada regla nueva (`validation` o `precondition`) tiene un `run` con `expect_failures` en un `.tftest.hcl`.
- [ ] Si cambió una restricción de versión: `init -upgrade` y el diff del lock revisado.
- [ ] Para un entorno real: `-input=false`, `plan -out` y `apply` de ese plan, sin `-lock=false`.
- [ ] La verificación del proyecto (fmt, validate, plan sin cambios, tests) pasa.

## Contra un emulador local

- `fmt`, `validate`, `plan` y `apply` funcionan si el emulador implementa los servicios.
- Los tests con `mock_provider` no necesitan el emulador (cuidado si el wrapper lo exige igual).
- `moved`, `import` y `removed`, y el backend S3 con `use_lockfile`, contra un emulador: comprobar antes de confiar.
- Si `TF_LOG` vuelca secretos: la página de depuración no lo dice. **POR VERIFICAR**; no se activa en CI sin revisarlo.
