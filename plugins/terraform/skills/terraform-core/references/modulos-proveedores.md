# Módulos y proveedores (Terraform 1.17)

Área B de la skill `terraform-core`. Lo propio del proveedor AWS (alias `us_east_1`, `default_tags`,
`allowed_account_ids`, `region` por recurso, subida a 6.x) está en la skill `terraform-aws`; aquí solo se
enlaza.

## 1. Prácticas

Diseño de módulos
1. **Un módulo modela un concepto, no un recurso.** Si no puedes nombrarlo sin repetir el tipo de su recurso
   principal, es un envoltorio fino: usa el recurso directo. Porqué: los envoltorios suman indirección sin
   abstracción. (fuente: https://developer.hashicorp.com/terraform/language/modules/develop)
2. **Árbol plano: un solo nivel de módulos hijos, cableados en el root.** Los módulos no se llaman entre sí; el
   root conecta salidas con entradas (`module.network.private_subnet_ids`). Porqué: se recombinan mejor y se
   refactorizan sin romper. (fuente: https://developer.hashicorp.com/terraform/language/modules/develop/composition)
3. **Inversión de dependencias.** El módulo recibe lo compartido (VPC, subredes, KMS) por variables; no lo crea
   ni lo busca. Porqué: mañana el valor puede venir de un data source o de otro estado sin tocar el módulo.
   (fuente: composition)
4. **Objetos de entrada mínimos.** Si pasas un objeto, tipa solo los atributos que usas
   (`object({ id = string, arn = string })`). Porqué: el llamador puede pasar un recurso o un data source con
   esa forma. (fuente: composition)
5. **Nada de "créalo si no existe".** El llamador decide: pasa un recurso gestionado o un data source. Los
   interruptores `enable_*` son otra cosa (decisión explícita del entorno) y sí valen.
   (fuente: composition)
6. **Supuestos y garantías como validación.** Lo que un módulo asume de sus entradas va en `validation` o
   `precondition`; lo que garantiza en sus salidas, en `postcondition`/`precondition` del `output`. Porqué: falla
   antes y con mensaje claro. Detalle de sintaxis: `references/validacion-tests.md`. (fuente: composition)
7. **Estructura estándar:** `main.tf`, `variables.tf`, `outputs.tf` (aunque estén vacíos) y `README.md`. Las
   llamadas a módulos anidados se quedan en `main.tf`. (fuente: https://developer.hashicorp.com/terraform/language/modules/develop/structure)
8. **Toda variable y toda salida con `description` de 1-2 frases.** La documentación se genera de ahí.
   (fuente: structure)
9. **Módulos internos por ruta relativa** (`./` o `../`). Así son parte del mismo paquete y no se descargan
   aparte. Un submódulo sin README se considera interno (solo aviso, no se bloquea). (fuente: structure)

Proveedores dentro de módulos
10. **Ningún bloque `provider` fuera del root.** Los módulos heredan la configuración por defecto. Porqué: un
    módulo con `provider` propio no admite `count`, `for_each` ni `depends_on`, y al quitarlo se van juntos los
    recursos y el proveedor, así que no se pueden destruir. (fuente: https://developer.hashicorp.com/terraform/language/modules/develop/providers)
11. **Cada módulo declara su `required_providers`** (con `source`). Las *configuraciones* se heredan; los
    *requisitos* no. Terraform cruza todos para elegir una sola versión. (fuente: providers within modules)
12. **Alias: `configuration_aliases` en el hijo + mapa `providers` en la llamada.** Los alias nunca se heredan
    solos. Si pones `providers = {...}`, reemplaza la herencia para ese proveedor: incluye también el default.
    (fuente: providers within modules; https://developer.hashicorp.com/terraform/language/block/provider)
13. **Antes de borrar una configuración de proveedor, destruye sus recursos.** El estado recuerda qué
    configuración usó cada recurso; si falta, el plan falla hasta restaurarla. (fuente: providers within modules)
14. **El argumento `version` dentro de `provider` está deprecado.** La versión va en `required_providers`.
    (fuente: https://developer.hashicorp.com/terraform/language/block/provider)
15. **En `provider` solo valores conocidos antes del apply** (variables, locals). Nada de atributos calculados de
    recursos. Credenciales por entorno o archivo de la CLI, no en el código. (fuente: block/provider)

Versiones
16. **Restricciones según el tipo de módulo.** Reutilizable: solo mínimo con `>=`. Root: mínimo y máximo con
    `~>`. Porqué: un `~>` en cada módulo obliga a subir todos a la vez. El root es dueño del máximo.
    (fuente: https://developer.hashicorp.com/terraform/language/providers/requirements)
17. **Lee bien `~>`:** solo sube el componente más a la derecha. `~> 6.0` permite 6.x (no 7.0); `~> 6.0.4`
    solo parches 6.0.x. `>`, `>=`, `<`, `<=` y `~>` nunca eligen prereleases (`-beta`); para esas, versión exacta.
    (fuente: https://developer.hashicorp.com/terraform/language/expressions/version-constraints)
18. **Módulos de terceros: versión exacta.** Rangos solo para módulos propios con semver disciplinado.
    (fuente: version-constraints)
19. **`required_version` en el root** cuando trabajan varias personas. Aplica solo a la CLI; la versión debe
    cumplir las restricciones de todos los módulos. (fuente: https://developer.hashicorp.com/terraform/language/block/terraform)
20. **En el bloque `terraform`, `required_version` y `backend` solo admiten constantes.** `required_providers` admite
    variables `const` y locals desde 1.17.0 (`references/cli.md`, práctica 8). (fuente: block/terraform;
    https://github.com/hashicorp/terraform/blob/v1.17/CHANGELOG.md)
21. **Fuentes de módulos.** Registro: usa `version`. Git: `?ref=` con tag o SHA (`depth=1` para clon ligero); sin
    `ref` toma la rama por defecto. Las rutas locales no aceptan `version`. Cambiar `source` o `version` exige
    `terraform init` (o `init -upgrade`). (fuente: https://developer.hashicorp.com/terraform/language/modules/sources ;
    https://developer.hashicorp.com/terraform/language/block/module)
22. **`source`/`version` dinámicos solo con variables `const = true`** (desde v1.15, según el issue
    hashicorp/terraform-config-inspect#145 y el PR hashicorp/terraform#38217; la página de docs no da la versión).
    Se resuelven en `init`, antes del plan. (fuente: https://developer.hashicorp.com/terraform/language/modules/configuration)

Archivo de lock
23. **`.terraform.lock.hcl` es del root y se versiona.** Solo cubre proveedores; los módulos remotos no se
    bloquean (siempre la más nueva que cumpla: por eso la versión exacta del punto 18). (fuente: https://developer.hashicorp.com/terraform/language/files/dependency-lock)
24. **Cómo se mueve el lock.** Con entrada existente, `init` reusa esa versión aunque haya otra más nueva; con
    `-upgrade` elige la más nueva permitida y reescribe `version` y `hashes`. `constraints` del lock es solo
    informativo. Revisa el diff del lock en code review. (fuente: dependency-lock)
25. **Hashes:** `zh:` = SHA256 del zip oficial (legado); `h1:` = SHA256 del contenido (sirve para mirrors y
    directorios). Si instalas desde mirror o caché, el lock solo verifica tu plataforma: corre
    `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64 ...` por cada plataforma de CI o equipo.
    (fuente: dependency-lock)

Compartir datos entre configuraciones
26. **Evita `terraform_remote_state` si hay datos sensibles.** Leer las salidas exige leer el estado completo.
    Prefiere publicar el dato en un almacén con su propio control de acceso (SSM Parameter Store, DNS) y leerlo
    con su data source, envuelto en un módulo de solo datos. Solo expone salidas del root.
    (fuente: https://developer.hashicorp.com/terraform/language/state/remote-state-data)
27. **Módulo de solo datos con las mismas salidas que el módulo que gestiona.** Así se intercambian al
    refactorizar. (fuente: composition)

Refactor y publicación
28. **Mover recursos a un módulo o renombrar una llamada: bloque `moved`**, encadenado si hay varios renombres,
    y no se borra (borrarlo es cambio incompatible). Detalle: `references/estado.md`. (fuente: https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)
29. **Publicar en el registro** (si algún día se separa un módulo): repo GitHub público
    `terraform-<PROVEEDOR>-<NOMBRE>`, estructura estándar, tags semver `x.y.z` (con o sin `v`), `LICENSE`.
    Los `examples/` usan la `source` externa, no rutas relativas. (fuente: https://developer.hashicorp.com/terraform/registry/modules/publish ;
    structure ; https://developer.hashicorp.com/terraform/language/modules/develop/publish)

## 2. Trampas y errores frecuentes

- Poner `providers = { aws.us_east_1 = aws.us_east_1 }` y olvidar `aws = aws`: el hijo pierde la herencia del
  default para ese proveedor.
- Declarar un alias en el root sin `configuration_aliases` en el hijo: el módulo no puede referenciarlo.
- Copiar `~> 6.0` en un módulo interno: frena la subida del root; en módulos va `>=`.
- Omitir `version` en `required_providers`: Terraform acepta cualquier versión (desaconsejado).
- Omitir `source`: asume `registry.terraform.io/hashicorp/<nombre local>`; funciona con `hashicorp/*` pero es
  compatibilidad heredada.
- Declarar el proveedor `hashicorp/terraform`: es incompatible; `terraform_remote_state` usa el integrado
  `terraform.io/builtin/terraform` y no se declara.
- Borrar del código un módulo con recursos vivos y su proveedor a la vez: el plan falla o los recursos quedan
  huérfanos.
- Usar variables o funciones en `required_version` o `backend`: error, solo constantes. En `required_providers`, antes
  de 1.17.0 también.
- Usar `version` en un módulo de ruta local: no se admite.
- Generar el lock solo en Docker linux y luego correr Terraform nativo en otra plataforma con mirror o caché:
  falla la verificación de checksum.
- Prerelease con `~>` o `>=`: nunca coincide; hay que fijarlo exacto.
- `const = true` con archivos `.tftest.hcl` presentes: `init` fallaba en 1.15.7
  (hashicorp/terraform#38788, cerrado). El PR enlazado, #38950, salió en 1.16.1; el issue no nombra la versión.

## 3. Qué revisar en un repo

- Árbol plano: el root llama a los módulos y los cablea por salidas; ningún módulo llama a otro.
- Ningún bloque `provider` en los módulos hijos (así un módulo puede usar `count`); cada uno declara
  `required_providers`, incluidos los proveedores secundarios que use (p. ej. `archive`).
- Alias pedidos con `configuration_aliases` y pasados con el mapa `providers` (default incluido).
- Inversión de dependencias: subredes, SG, claves y ARN llegan por variables; los módulos no crean lo compartido.
- Root con `~>` y lock versionado; lock con `h1:` de cada plataforma que lo use si hay mirror o caché.
- Estructura estándar: `main.tf`, `variables.tf`, `outputs.tf` y `README.md`; salidas con `description`.
- Nada de `terraform_remote_state` entre entornos: cada entorno es un root independiente.

## 4. Fuentes

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://developer.hashicorp.com/terraform/language/modules | Modules overview | root/child, fases develop-distribute-provision | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop | Creating modules | cuándo escribir un módulo, envoltorios finos, árbol plano | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop/structure | Standard module structure | archivos, README, descripciones, rutas relativas, examples | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop/composition | Module composition | árbol plano, inversión de dependencias, objetos, creación condicional, solo datos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop/providers | Providers within modules | sin `provider` en hijos, herencia, `configuration_aliases`, legado | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop/publish | Publish modules | registro público/privado, otras fuentes | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop/refactoring | Refactor modules | `moved` a módulos, encadenar, no borrar | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/sources | Module sources | local, registro, git `ref`/`depth`, `init` al cambiar | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/configuration | Use modules | salidas, `-replace`, `const = true` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/module | module block reference | `source`, `version`, `providers`, meta-argumentos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/providers | Providers overview | instalación, caché, lock versionado, tiers | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/providers/requirements | Provider requirements | `required_providers`, direcciones, `>=` vs `~>`, proveedor integrado | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/provider | provider block reference | `alias`, `version` deprecado, valores conocidos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/terraform | terraform block reference | `required_version`, solo constantes | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/expressions/version-constraints | Version constraints | operadores, `~>`, prereleases, buenas prácticas | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/files/dependency-lock | Dependency lock file | alcance, `-upgrade`, `h1`/`zh`, `providers lock -platform` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/remote-state-data | terraform_remote_state | riesgo del estado completo, alternativas | 2026-11-21 |
| https://developer.hashicorp.com/terraform/registry/modules/publish | Publishing modules (registry) | nombre del repo, tags semver | 2026-11-21 |
| https://github.com/hashicorp/terraform-config-inspect/issues/145 | Issue const variables | `const` llegó en 1.15.0 | 2026-11-21 |
| https://github.com/hashicorp/terraform/issues/38788 | Issue const + tftest | fallo de `init` con `.tftest.hcl` (1.15.7) | 2026-11-21 |
