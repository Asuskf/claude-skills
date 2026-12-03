# Lenguaje de Terraform (v1.17)

Alcance: sintaxis, bloques, meta-argumentos, valores (variables, outputs, locals), expresiones, funciones y guía
de estilo. Lo propio del proveedor AWS (default_tags, region por recurso, `ephemeral` de Secrets Manager, `*_wo`)
está en la skill `terraform-aws`; aquí no se repite.

## 1. Prácticas

Sintaxis y archivos
1. Archivos `.tf` en UTF-8 con fin de línea LF. CRLF se acepta, pero LF es lo idiomático. Porqué: si el repo se
   edita en Windows, `fmt` no lo corrige. (fuente: https://developer.hashicorp.com/terraform/language/syntax/configuration)
2. Un directorio = un módulo; todos sus `.tf` se evalúan como un solo documento. Los subdirectorios son módulos
   aparte. Dividir en archivos solo sirve para leer. (fuente: https://developer.hashicorp.com/terraform/language/files)
3. Nombres de archivo estándar: `main.tf`, `variables.tf` y `outputs.tf` (ambos en orden alfabético),
   `locals.tf` solo si los locals se usan en varios archivos, `providers.tf`, `backend.tf` y `terraform.tf`
   (un único bloque `terraform`). (fuente: https://developer.hashicorp.com/terraform/language/style)
4. Comentarios solo con `#`. `//` y `/* */` existen por compatibilidad, no son idiomáticos. Comenta solo lo que
   no se entiende leyendo el código. (fuente: style)

Formato y nombres
5. Dos espacios por nivel, `=` alineados, argumentos antes que bloques anidados, una línea en blanco entre
   bloques de primer nivel. `terraform fmt -recursive` antes de cada commit. (fuente: style)
6. Orden dentro de un recurso: `count`/`for_each` → argumentos simples → bloques → `lifecycle` → `depends_on`.
   (fuente: style)
7. Nombre del recurso: sustantivo descriptivo con guion bajo, sin repetir el tipo (`aws_vpc.this` o
   `aws_sns_topic.alerts`, no `aws_sns_topic.alerts_topic`). Sin camelCase ni guiones. (fuente: style)
8. Data sources antes de los recursos que los usan: el código "se construye sobre sí mismo". El orden no cambia
   el plan, solo la lectura. (fuente: style)

Variables
9. Toda variable con `type` y `description`; las opcionales con `default` razonable. Orden: `type`,
   `description`, `default`, `sensitive`, `nullable`, `validation`. (fuente: style)
10. No expongas como variable lo que no cambia entre despliegues. (fuente: style)
11. `default` debe ser literal: no puede referenciar otros objetos. (fuente: https://developer.hashicorp.com/terraform/language/block/variable)
12. `sensitive = true` solo oculta en plan/apply; el valor queda en texto plano en el estado. Para no guardarlo
    usa `ephemeral = true` (desde v1.10) y consúmelo en argumentos write-only, recursos `ephemeral`, bloques
    `provider` u outputs efímeros. Detalle AWS en terraform-aws, prácticas 14-15. (fuente: block/variable)
13. `nullable` vale `true` por defecto: un llamador que pasa `null` **pisa** el `default`. Pon `nullable = false`
    en variables con default que nunca deben ser null (interruptores `enable_*`, listas). (fuente: block/variable)
14. Evita `any`: la doc dice que casi nunca es la restricción correcta. Usa `object({...})` con
    `optional(tipo, default)`; con default no nulo el atributo nunca llega null al módulo.
    (fuente: https://developer.hashicorp.com/terraform/language/expressions/type-constraints)
15. `validation` solo para requisitos realmente restrictivos (enumeraciones, rangos con sentido de negocio), no
    para chequeos rutinarios. Se evalúa en el plan. (fuente: style; block/variable)
16. Atributos nuevos de v1.15+: `deprecated = "<motivo>"` en variables y outputs de módulos hijos; `const = true`
    permite usar la variable en `init` y en `source`/`version` de módulos. (fuente: block/variable,
    https://developer.hashicorp.com/terraform/language/block/output)
17. Precedencia de valores en el root (de mayor a menor): `-var`/`-var-file` en orden → `*.auto.tfvars` en orden
    léxico → `terraform.tfvars.json` → `terraform.tfvars` → `TF_VAR_*` → `default`. Un `-var` no declarado es
    error; en un `.tfvars` solo avisa. (fuente: https://developer.hashicorp.com/terraform/language/values/variables)

Outputs y locals
18. Outputs con `type` y `description` (orden: `type`, `description`, `value`, `sensitive`). Un output que usa
    un valor sensible debe marcarse `sensitive`. `terraform output -json/-raw` lo muestra igual en claro.
    (fuente: style; block/output; https://developer.hashicorp.com/terraform/language/expressions/references)
19. `ephemeral` en outputs solo vale en módulos hijos, nunca en el root. (fuente: block/output)
20. `depends_on` en un output casi nunca hace falta; si se pone, comentario con el porqué. (fuente: block/output;
    https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on)
21. Locals con moderación: para no repetir una expresión o nombrar un valor calculado. Son visibles solo en su
    módulo. (fuente: style; https://developer.hashicorp.com/terraform/language/block/locals)

Meta-argumentos
22. `count` para instancias casi idénticas y para encender/apagar (`var.enable_x ? 1 : 0`); `for_each` cuando
    cada instancia necesita valores que un entero no expresa. No se combinan en un bloque.
    (fuente: https://developer.hashicorp.com/terraform/language/meta-arguments/count; style)
23. `count` y las claves de `for_each` deben conocerse en el plan: nada de ids, ARN ni funciones impuras
    (`uuid`, `timestamp`, `bcrypt`). Por eso se usa un `bool` de entrada (p. ej. `enable_db`). (fuente: count;
    https://developer.hashicorp.com/terraform/language/meta-arguments/for_each)
24. `for_each` acepta map o set de strings; una lista hay que pasarla por `toset()` (pierde orden y duplicados).
    Valores sensibles no se aceptan: construye un set de claves con `for`. (fuente: for_each)
25. Recursos 1:1 se encadenan con `for_each = aws_x.this`: las claves cambian juntas. (fuente: for_each)
26. `depends_on` es último recurso: solo para dependencias ocultas (permiso IAM que el servicio usa sin que el
    recurso lo referencie). Vuelve el plan más conservador y deja más "(known after apply)"; en un data source
    difiere la lectura al apply. Solo acepta referencias a objetos enteros. (fuente: depends_on;
    https://developer.hashicorp.com/terraform/language/data-sources)
27. `lifecycle` solo acepta literales (se procesa antes de evaluar expresiones): no se puede hacer
    `prevent_destroy = var.x`. Para variar por entorno usa el argumento del proveedor (`deletion_protection`).
    (fuente: https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle)
28. `create_before_destroy`: revisa que el tipo admita dos objetos con el mismo nombre; se propaga a las
    dependencias y no se puede apagar en ellas. (fuente: lifecycle)
29. `prevent_destroy` no protege si se borra el bloque del código: para soltar sin destruir usa
    `lifecycle { destroy = false }` o un bloque `removed` (área de estado). (fuente: lifecycle;
    https://developer.hashicorp.com/terraform/language/block/resource)
30. `ignore_changes` solo afecta updates (no la creación); admite rutas como `tags["Name"]` o `all`. Úsalo
    cuando un proceso externo gestiona ese atributo. (fuente: lifecycle)
31. `replace_triggered_by` solo acepta recursos o sus atributos; para disparar con una variable o local,
    envuélvela en `terraform_data`. Con `count`/`for_each`, empareja por `count.index`/`each.key`. (fuente: lifecycle)
32. `precondition`/`postcondition` dan errores en contexto (`self` en la postcondición). No los dupliques en un
    `resource` y un `data` del mismo objeto. Detalle en el área de validación. (fuente: lifecycle)
33. `action_trigger` (nuevo en 1.x, solo en `resource`) invoca acciones del proveedor en eventos de
    create/update/destroy; `on_failure` = `halt` (defecto), `continue` o `taint`. Soporte en un emulador local:
    **POR VERIFICAR**. (fuente: lifecycle)

Expresiones
34. Condicional: ambas ramas del mismo tipo; si no, Terraform convierte en silencio (`x ? 12 : "a"` da string).
    Convierte explícito (`tostring`). (fuente: https://developer.hashicorp.com/terraform/language/expressions/conditionals)
35. Para leer un recurso con `count` que puede no existir: `one(aws_x.this[*].id)` devuelve null si hay 0.
    (fuente: conditionals)
36. `for`: `[...]` da tupla, `{k => v}` da objeto; `if` filtra; claves duplicadas son error salvo modo
    agrupado `...`. Maps y sets de strings salen ordenados léxicamente. (fuente: https://developer.hashicorp.com/terraform/language/expressions/for)
37. Splat `[*]` solo en listas, sets y tuplas: recursos con `count`. Con `for_each` (map) usa `values(x)[*]` o un
    `for`. No uses la forma vieja `.*.`. `var.x[*]` convierte un valor único en lista de 0 o 1 (útil en
    `dynamic`). (fuente: https://developer.hashicorp.com/terraform/language/expressions/splat; references)
38. `dynamic` solo genera bloques anidados del recurso, nunca `lifecycle` ni `provisioner`. Úsalo con
    moderación: los bloques literales se leen mejor. (fuente: https://developer.hashicorp.com/terraform/language/expressions/dynamic-blocks)
39. En módulos hijos usa solo `path.module`; `path.root`, `path.cwd` y `terraform.workspace` acoplan el módulo
    al root. No escribas archivos bajo `path.module` en módulos compartidos. (fuente: references)

Funciones
40. No hay funciones de usuario; las de proveedor se llaman `provider::<nombre>::<fn>()`. Pruébalas en
    `terraform console`. Útiles aquí: `cidrsubnet`, `toset`, `compact`, `merge`, `one`, `try`, `can`,
    `jsonencode`, `templatefile`, `nonsensitive`, `ephemeralasnull`. `list()` y `map()` están deprecadas.
    (fuente: https://developer.hashicorp.com/terraform/language/functions)

## 2. Trampas y errores frecuentes

- `count` o clave de `for_each` derivada de un ARN/id: "Invalid count/for_each argument". Usa un `bool` o claves
  literales.
- Quitar un elemento del medio de una lista con `count` reindexa y recrea los siguientes; con `for_each` cada
  instancia se identifica por clave.
- Pasar una lista a `for_each` sin `toset()`: error de tipo.
- Splat sobre un recurso con `for_each`: no funciona, es un map.
- `prevent_destroy = var.algo`: error, `lifecycle` solo admite literales.
- Confiar en `sensitive` para "proteger" un secreto: sigue en el estado y en `output -json`.
- `nullable` por defecto: `module { enable_x = null }` anula el default y puede romper `count`.
- `try()` atrapa cualquier error de la expresión, no solo el null esperado: puede ocultar un nombre mal escrito.
- `depends_on` sobre un módulo entero ordena todos sus recursos y data sources: planes más lentos y más
  "known after apply".
- Condicional con tipos distintos en las ramas: conversión implícita sorprendente.
- `ignore_changes` creyendo que evita la recreación: solo afecta updates.
- Generar `lifecycle` con `dynamic`: no se puede.

## 3. Qué revisar en un repo

- Interruptores `enable_*` con `count = var.x ? 1 : 0` y salidas condicionales; interruptores con
  `nullable = false` (un `null` del llamador pisa el default y rompe el condicional).
- `for_each` sobre literales con `toset` o encadenado 1:1 sobre otro recurso.
- `dynamic` con `[x]` o `[]` para un bloque opcional.
- `deletion_protection` como variable en vez de un `prevent_destroy` que no puede variar por entorno.
- `depends_on` solo por dependencias ocultas reales y con un comentario que lo explique.
- Outputs con `description` (y `type` donde aplique); enumeraciones y rangos con `validation`.
- `try()` que lee la salida de un módulo apagado: mejor la condición explícita
  (`var.enable_x ? module.x.valor : null`).
- Módulos hijos que escriben en `path.root`: acopla el módulo al root que lo llama.
- Comparar con `""` en una variable que admite `null`: `null != ""` es `true`.
- Comentarios con `#`; sin `//` ni `/* */`. Ningún `type = any`.

## 4. Fuentes

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://developer.hashicorp.com/terraform/language | Configuration Language | índice, versión v1.17.x | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/style | Style Guide | formato, archivos, nombres, orden, variables, outputs, locals, count vs for_each, comentarios | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/syntax/configuration | Syntax | UTF-8, LF, identificadores, comentarios | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/files | Files and configuration structure | directorio = módulo, documento único, root module | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/resource | resource block | meta-argumentos, lifecycle `destroy`, `action_trigger`, `terraform_data` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/meta-arguments | Meta-arguments | panorama de los seis meta-argumentos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/meta-arguments/count | count | conocido en el plan, `count.index`, condicional | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/meta-arguments/for_each | for_each | tipos, `toset`, sensibles, funciones impuras, encadenado | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle | lifecycle | literales, create_before_destroy, prevent_destroy, ignore_changes, replace_triggered_by, condiciones, action_trigger | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on | depends_on | último recurso, efecto en el plan | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/variable | variable block | argumentos, sensitive, nullable, ephemeral (1.10), const, deprecated (1.15) | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/values/variables | Input variables | precedencia de valores, avisos de no declaradas | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/output | output block | type, sensitive, ephemeral solo en hijos, deprecated | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/locals | locals block | sintaxis y alcance | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/data | data block | meta-argumentos, condiciones | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/data-sources | Data sources | lectura en plan vs. diferida al apply | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/resources/ephemeral | Ephemeral resources | no van al estado; write-only `_wo` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/references | References to named values | path.*, workspace, formas de count/for_each, sensibles, desconocidos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/type-constraints | Type constraints | colecciones, estructurales, `any`, `optional()` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/conditionals | Conditional expressions | unificación de tipos, `one()` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/for | for expressions | tupla vs. objeto, `if`, agrupado, orden | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/splat | Splat expressions | `[*]`, valor único, forma vieja `.*` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/dynamic-blocks | dynamic blocks | sintaxis, límites, no abusar | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/functions | Functions | categorías, funciones de proveedor, deprecadas | 2026-11-21 |
