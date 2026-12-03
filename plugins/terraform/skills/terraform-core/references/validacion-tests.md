# Validación y tests en Terraform (v1.17)

Área D de la skill `terraform-core`: validación de variables, precondiciones y postcondiciones, bloques `check`,
`terraform validate` y `terraform test` (incluido mocking). Lo propio del proveedor AWS (patrón de tests con
emulador, TFLint, Checkov, CI) está en la skill `terraform-aws` (prácticas 17-19) y su
`references/practicas.md`; aquí no se repite. Base de URLs: `https://developer.hashicorp.com/terraform/`.

## 1. Prácticas

### Elegir el mecanismo
1. **Cuatro mecanismos, cuatro momentos.** Orden: validación de variables → precondiciones → postcondiciones →
   `check`. Los tres primeros son errores que cortan la operación; `check` solo avisa. Elige según si debe
   bloquear y en qué fase. (fuente: https://developer.hashicorp.com/terraform/language/validate)
2. **Versiones mínimas.** Validación de variables 0.13; pre/postcondiciones 1.2; `check` 1.5; `terraform test`
   1.6; mocking 1.7; validación que referencia otros objetos 1.9; mock de recursos ephemeral 1.17.0. Con
   `>= 1.10` declarado y 1.17.x en uso, todo está disponible, salvo el mock ephemeral si alguien baja de 1.17.
   (fuente: language/validate; language/tests; https://github.com/hashicorp/terraform/blob/v1.9/CHANGELOG.md;
   https://github.com/hashicorp/terraform/blob/v1.17/CHANGELOG.md)
3. **Variable = formato y rango de un valor de entrada.** `validation { condition, error_message }` dentro de
   `variable`. Corre antes de generar el plan. Es la primera línea de defensa de un módulo reutilizable.
   (fuente: https://developer.hashicorp.com/terraform/language/block/variable#validation)
4. **Desde 1.9 la validación puede mirar otras variables del mismo módulo.** Sirve para reglas "si A entonces B"
   (p. ej. `enable_db` exige `db_sg_id`). Pon la regla en una sola de las dos variables: declararla en ambas
   crea un ciclo. (fuente: https://github.com/hashicorp/terraform/blob/v1.9/CHANGELOG.md; ciclo: issue
   https://github.com/hashicorp/terraform/issues/35846 y relacionados, comportamiento POR VERIFICAR en 1.17)
5. **Evita referenciar recursos o data sources desde `validation`.** Aunque 1.9 lo permite, hay reportes de
   resultados distintos entre el primer apply y planes siguientes. Para eso usa precondiciones.
   (fuente: https://github.com/hashicorp/terraform/issues/35846)
6. **Precondición = supuesto que debe cumplirse antes de crear el objeto.** Va en `lifecycle` de resource o data,
   o directamente en `output`. Tiene precedencia sobre los errores de argumentos del proveedor, así el mensaje es
   tuyo y no un 400 de AWS. Úsala para entradas "válidas pero incorrectas para esta app", que la validación de
   variables no ve. (fuente: https://developer.hashicorp.com/terraform/language/expressions/custom-conditions;
   https://developer.hashicorp.com/terraform/tutorials/configuration-language/custom-conditions)
7. **Postcondición = garantía sobre el resultado.** Usa `self`. Si falla, detiene lo que depende del objeto,
   pero **no deshace** lo ya aplicado. Una postcondición en un recurso con muchos dependientes puede reemplazar
   varias precondiciones. (fuente: language/validate; language/block/resource)
8. **Para comprobar un recurso gestionado con un data source, pon la condición en el recurso.** Así Terraform
   espera a que termine el cambio antes de leer. (fuente: https://developer.hashicorp.com/terraform/language/block/resource)
9. **Duplica la regla en pre y post si los módulos evolucionan por separado.** Cada lado verifica al otro.
   (fuente: language/expressions/custom-conditions)
10. **`check` = estado externo o vivo, sin bloquear.** Puede llevar un `data` anidado, visible solo dentro del
    check, que se lee al final del plan/apply. Errores de ese data también salen como aviso. Usa `depends_on` en
    el data anidado para no tener avisos falsos antes de crear lo que mide (sale "known after apply").
    Resultados en `check_results` del estado. Casos típicos: endpoint responde 200, certificado vigente.
    (fuente: https://developer.hashicorp.com/terraform/language/block/check;
    https://developer.hashicorp.com/terraform/tutorials/configuration-language/checks)
11. **Valores desconocidos difieren la evaluación.** Si la condición depende de algo "known after apply" (ARN,
    id), se evalúa en el apply, no en el plan. Prefiere condiciones sobre entradas para fallar en el plan.
    (fuente: language/validate)
12. **`error_message` en frases completas, con el valor real.** Admite plantillas y heredoc; `format` convierte
    null, listas y mapas. Terraform reporta todas las condiciones que fallan, no solo la primera.
    (fuente: language/expressions/custom-conditions; tutorial custom-conditions)
13. **Precondición en `output`: si falla, la salida no se expone ni se guarda.** Útil para que un módulo no
    entregue un valor roto aguas abajo. (fuente: https://developer.hashicorp.com/terraform/language/block/output)

### `terraform validate`
14. **`validate` revisa sintaxis y consistencia interna, no AWS.** No toca estado remoto ni APIs del proveedor.
    El `plan` incluye una validación implícita. Necesita `init`; sin backend: `init -backend=false`.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/validate)
15. **`validate -json` para CI.** Campos `valid`, `error_count`, `warning_count`, `diagnostics` con `range`.
    `format_version` 1.0; ignora propiedades nuevas. Si falla antes de validar, stdout puede no ser JSON válido.
    Códigos de salida: no documentados en la página (POR VERIFICAR). (fuente: misma)

### `terraform test`
16. **Unitario = `command = plan` + mocks; integración = `command = apply`.** El default es `apply` y crea
    infraestructura real (o en el emulador, si el proveedor apunta a uno). Terraform destruye al final del archivo lo que creó, en orden
    inverso de los `run`, y no toca el estado existente. (fuente: https://developer.hashicorp.com/terraform/language/tests)
17. **Archivos `*.tftest.hcl` en `tests/` bajo el directorio desde donde corres `terraform test`.** Se lee el
    directorio raíz y `tests/` (cambia con `-test-directory`, siempre debajo del root). Módulos auxiliares en
    `tests/setup`. Se corre desde el root module, como `plan`. (fuente:
    https://developer.hashicorp.com/terraform/cli/commands/test;
    https://developer.hashicorp.com/terraform/tutorials/configuration-language/test)
18. **Un `run` por comportamiento; `assert` con `condition` + `error_message`.** Todas las aserciones del run
    deben pasar. Las aserciones ven `output.<x>`, recursos y variables del módulo bajo prueba; un run posterior
    lee salidas previas con `run.<nombre>.<output>` (crea dependencia). (fuente: language/tests)
19. **Variables del test tienen la máxima precedencia.** Bloque `variables` a nivel de archivo y por `run` (el del
    run gana). Los `*.auto.tfvars` dentro del directorio de tests solo aplican a esos tests. (fuente: language/tests)
20. **`expect_failures` para probar las reglas.** Lista variables, recursos, data, outputs o `check` que deben
    fallar su condición. Úsalo con `command = plan`; con `apply`, una falla en el plan rompe el test aunque se
    esperara. Un objeto por run (salvo checks). Solo cuenta para condiciones tuyas: un error de tipo sigue
    rompiendo. (fuente: language/tests)
21. **`run.module` cambia el módulo bajo prueba.** Solo `source` y `version`, solo fuentes locales o de registry.
    Así un archivo en el `tests/` de un root puede probar un módulo por ruta relativa sin cablear todo el entorno. Cada
    módulo alterno tiene su propio estado (o el que indique `state_key`). (fuente: language/tests)
22. **`mock_provider "aws" {}` evita credenciales y emulador.** Mismo esquema que el real. Genera solo atributos
    computados: números 0, bool false, strings de 8 caracteres aleatorios, colecciones vacías. Los requeridos
    los pones tú. Con `override_during = plan` los valores salen ya en el plan (si no, "known after apply").
    (fuente: https://developer.hashicorp.com/terraform/language/tests/mocking)
23. **Fija con `defaults` lo que tu código parsea.** Un ARN aleatorio de 8 caracteres rompe `split(":", arn)` o
    validaciones de formato. Usa `mock_resource "aws_x" { defaults = { arn = "arn:aws:..." } }`. Comparte mocks
    en `*.tfmock.hcl` con `source = "./tests/mocks/aws"`. (fuente: mocking)
24. **`override_resource` / `override_data` / `override_module`** con `target` saltan al proveedor para ese
    objeto (también con proveedor real): útiles para lo lento o lo que el emulador no soporta. Un override en el
    `run` gana sobre el del archivo. `override_module` no crea nada del módulo. (fuente: mocking; tutorial test)
25. **Real y mock del mismo proveedor a la vez: uno con `alias`**, y cada run elige con
    `providers = { aws = aws.fake }`. No cambies de proveedor entre runs `apply` que comparten estado.
    (fuente: mocking; language/tests)
26. **Paralelo solo si no comparten estado ni salidas.** `parallel = true` en `test` o en el run; un run con
    `parallel = false` es punto de sincronización. `-run-parallelism` (10) y `-parallelism` (10).
    (fuente: language/tests; cli/commands/test)
27. **Opciones útiles:** `-filter=tests/x.tftest.hcl`, `-verbose` (imprime plan/estado de cada run), `-json`,
    `-junit-xml=<archivo>` para el reporte de CI. `-cloud-run` es HCP Terraform: fuera de alcance.
    (fuente: cli/commands/test)
28. **No pongas restricciones de versión en `provider` dentro de `.tftest.hcl`** (inválido desde 1.9).
    (fuente: https://github.com/hashicorp/terraform/blob/v1.9/CHANGELOG.md)

## 2. Trampas y errores frecuentes

- `check` no impide nada: un check fallido es aviso, y el plan sale igual. No lo uses para reglas duras.
- Postcondición fallida no revierte: el recurso queda creado; corrige la entrada y vuelve a aplicar.
- Condición sobre un valor "known after apply": no se ve en el plan; el error llega a mitad del apply.
- `expect_failures` con `command = apply`: si la regla salta en el plan, el test falla aunque se esperara.
- Aserciones después de una falla esperada: la ejecución se corta en la regla; aserta solo lo calculado antes.
- Mock que devuelve string aleatorio donde el código espera un ARN o JSON: falla rara en funciones (`split`,
  `jsondecode`). Fija `defaults`.
- Bloques repetidos y atributos anidados no se mockean por instancia: un solo `defaults` para todos.
- Validación cruzada declarada en las dos variables: `Error: Cycle`.
- `sensitive` en una variable no oculta nada en el estado (ver área C / terraform-aws práctica 14).
- `terraform test` con `command = apply` contra un recurso que el emulador no implementa: 501 en el test. Usa
  `override_resource` o el interruptor `enable_*` en las `variables` del run.
- Destrucción al final: si un módulo de setup crea un bucket donde la config bajo prueba deja objetos, el setup
  debe destruirse al final; ordena los runs con eso en mente.
- Experimentales de 1.17 (`backend` en run, `skip_cleanup`) solo existen en builds alpha: no los uses con
  1.17.2. (fuente: v1.17 CHANGELOG)

## 3. Qué revisar y ejemplo

Candidatos típicos de `validation` en un repo de infraestructura: un interruptor que exige otra variable
(`enable_db` sin `db_sg_id`); un ARN `null` que acaba en `resources = [null]` de una política IAM; pares "ambos o
ninguno" (dominio y zona); enumeraciones (`ON_DEMAND`/`SPOT`) y rangos (ventanas de borrado, capacidad, límites de
tasa; los límites de cada servicio están en las skills `aws-*`). Candidatos de unitario con `mock_provider` +
`command = plan`: cuántos recursos crea cada interruptor, nombres derivados, qué cifrado usa cada recurso.

Si un wrapper exige el emulador o fija el directorio de trabajo en el root del entorno, los tests de módulo van en
el `tests/` de ese root con `run.module`. Un test unitario no debe heredar el provider local con `insecure` y
endpoints: usa `mock_provider "aws"` (y el alias que pida cada módulo).

Patrón (validación cruzada + test unitario), con el test dentro del módulo:

```hcl
# <módulo de base de datos>/variables.tf
variable "db_sg_id" {
  type    = string
  default = null
  validation {
    condition     = !var.enable_db || var.db_sg_id != null
    error_message = "Con enable_db = true hay que pasar db_sg_id."
  }
}
```

```hcl
# <módulo de base de datos>/tests/unit.tftest.hcl
mock_provider "aws" {}
run "sin_db_no_hay_cluster" {
  command = plan
  variables {
    name        = "app-test"
    kms_key_arn = "arn:aws:kms:us-east-1:000000000000:key/test"
    enable_db   = false
  }
  assert {
    condition     = length(aws_rds_cluster.this) == 0
    error_message = "enable_db = false no debe crear el cluster."
  }
}
run "db_sin_sg_falla" {
  command = plan
  variables {
    name        = "app-test"
    kms_key_arn = "arn:aws:kms:us-east-1:000000000000:key/test"
    enable_db   = true
  }
  expect_failures = [var.db_sg_id]
}
```

## 4. Fuentes

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://developer.hashicorp.com/terraform/language/validate | Validate your configuration | Tipos, orden, bloqueo vs aviso, versiones | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/custom-conditions | Custom conditions (sirve el mismo contenido de validate) | Pre vs post, error_message, valores desconocidos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/variable | variable block | Sintaxis de validation, ephemeral 1.10, deprecated 1.15 | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/resource | resource block | lifecycle pre/postcondition, data source tras recurso | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/output | output block | precondition en output, sensitive, ephemeral | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/check | check block | data anidado, depends_on, avisos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/tests | Tests | run, variables, providers, module, estado, expect_failures, paralelo | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/tests/mocking | Provider mocking | mock_provider, defaults, override_*, override_during, tfmock | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/test | terraform test | Opciones, directorio `tests`, descubrimiento | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/validate | terraform validate | Qué revisa, init -backend=false, JSON | 2026-11-21 |
| https://developer.hashicorp.com/terraform/tutorials/configuration-language/custom-conditions | Tutorial custom conditions | Uso práctico pre/post, todas las fallas reportadas | 2026-11-21 |
| https://developer.hashicorp.com/terraform/tutorials/configuration-language/checks | Tutorial checks | check_results, casos de uso | 2026-11-21 |
| https://developer.hashicorp.com/terraform/tutorials/configuration-language/test | Tutorial test | Layout tests/setup, overrides para lo lento | 2026-11-21 |
| https://github.com/hashicorp/terraform/blob/v1.9/CHANGELOG.md | CHANGELOG v1.9 | Validación cruzada, versión en provider de tests | 2026-11-21 |
| https://github.com/hashicorp/terraform/blob/v1.17/CHANGELOG.md | CHANGELOG v1.17 | Mock de ephemeral, experimentales alpha, 1.17.2 | 2026-11-21 |
| https://github.com/hashicorp/terraform/issues/35846 | Issue 35846 | Rareza al referenciar data en validation | 2026-11-21 |
