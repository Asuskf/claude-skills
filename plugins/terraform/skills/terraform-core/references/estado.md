# Estado y refactor (Terraform 1.17)

Área C de la skill `terraform-core`. Lenguaje y CLI según developer.hashicorp.com. Lo propio del proveedor AWS
(bucket de estado endurecido, `allowed_account_ids`, `ephemeral "aws_secretsmanager_secret_version"`, `*_wo` de
recursos AWS) ya está en la skill `terraform-aws` (prácticas 12-16); aquí no se repite.
Fuera de alcance: HCP Terraform / Enterprise (`cloud` block, `tfe_outputs`), desarrollo de proveedores.

## 1. Prácticas

Propósito y manejo del estado
1. El estado liga cada objeto remoto a **una sola** instancia de recurso. Nunca importes el mismo objeto en dos
   direcciones ni en dos estados. Porque Terraform asume esa relación uno a uno y se comporta mal si se rompe.
   (fuente: https://developer.hashicorp.com/terraform/language/state/purpose)
2. El estado guarda además el orden de dependencias y qué configuración de proveedor (alias) usó cada recurso.
   Por eso borrar un recurso del código destruye en el orden correcto y un cambio de alias se nota en el plan.
   (fuente: misma)
3. No edites el JSON del estado a mano. Para automatizar, lee `terraform output -json` o `terraform show -json`;
   el formato interno cambia entre versiones. (fuente: https://developer.hashicorp.com/terraform/language/state)
4. Guarda el estado remoto, cifrado, con control de acceso y auditoría. No lo pongas en Git: no tiene bloqueo ni
   control de acceso, y contiene secretos. (fuente: https://developer.hashicorp.com/terraform/language/state/sensitive-data)

Bloqueo
5. Con un backend que bloquea, todo comando que puede escribir estado lo bloquea solo. No uses `-lock=false`
   salvo que nadie más pueda correr contra ese estado. (fuente: https://developer.hashicorp.com/terraform/language/state/locking)
6. `force-unlock LOCK_ID` solo para liberar **tu** lock que quedó colgado. El ID lo imprime el error. Si otro
   proceso aún lo tiene, quedan dos escritores. (fuente: misma)
7. En CI usa `-lock-timeout=<n>s` para esperar el lock en vez de fallar al instante (formato número + unidad).
   (fuente: https://developer.hashicorp.com/terraform/cli/commands/state/mv)

Datos sensibles
8. `sensitive = true` solo oculta en pantalla. El valor queda en estado y plan, y `output -json`/`-raw` lo
   imprime en claro. (fuente: https://developer.hashicorp.com/terraform/language/state/sensitive-data)
9. Para que un secreto no toque el estado: recurso `ephemeral` (Terraform 1.10+), variable o salida de módulo
   hijo con `ephemeral = true`, o argumento write-only (1.11+). (fuente: misma)
10. Un valor efímero solo se puede usar en: argumentos write-only, otro `ephemeral`, `locals`, variables
    `ephemeral`, salidas de módulo hijo `ephemeral`, bloque `provider` y provisioners. En otro lugar el plan
    falla. Las salidas del **root** no pueden ser `ephemeral`.
    (fuente: https://developer.hashicorp.com/terraform/language/block/ephemeral)
11. Ciclo del recurso efímero: open (si se necesita), renew (si expira antes de terminar), close (al acabar la
    fase). Si su entrada aún no se conoce en el plan, se difiere al apply. (fuente: misma)
12. Write-only: el valor no va a estado ni plan, así que no hay diff. Para rotarlo, cambia el valor **y** sube
    `*_wo_version`; esa versión sí se guarda y es lo que dispara el cambio. Acepta valores efímeros o normales;
    se recomiendan efímeros. Si necesitas recuperar el valor, guárdalo en otro sistema (Secrets Manager).
    (fuente: https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only)
13. Los archivos de plan guardados (`-out`) y `.terraform/terraform.tfstate` contienen la config del backend en
    claro. No los subas a Git ni los compartas. (fuente: https://developer.hashicorp.com/terraform/language/backend)

Backends
14. Un solo bloque `backend` por configuración. No acepta variables, locals ni data sources, y nada lo puede
    referenciar. Incompatible con un bloque `cloud`. (fuente: misma)
15. Configuración parcial: deja en el bloque solo lo fijo y pasa el resto en `init` con
    `-backend-config=archivo` o `-backend-config="clave=valor"`. Las credenciales **no** van ahí: por variables
    de entorno o archivo de credenciales. (fuente: misma)
16. Cambiar de backend: edita el bloque y vuelve a correr `init`; Terraform ofrece migrar el estado (todas las
    workspaces). Respalda `terraform.tfstate` antes. Quitar el bloque devuelve a `local`. (fuente: misma)
17. Backend `local`: `path` (por defecto `terraform.tfstate` del root) y `workspace_dir`. Bloquea con APIs del
    sistema. `-state`, `-state-out` y `-backup` son flags legados; con ellos el workspace deja de influir en el
    nombre. (fuente: https://developer.hashicorp.com/terraform/language/backend/local)
18. Backend `s3`: `use_lockfile = true` (archivo `<key>.tflock`) es el bloqueo recomendado; `dynamodb_table` está
    deprecado y se quitará en una versión menor futura. Activa versionado del bucket para recuperar estado.
    `encrypt` y `kms_key_id` cifran estado y lock. (fuente: https://developer.hashicorp.com/terraform/language/backend/s3)
19. Permisos mínimos del backend s3 (workspace `default`): `s3:ListBucket` en el bucket, `GetObject`/`PutObject` en
    la key y `GetObject`/`PutObject`/`DeleteObject` en `<key>.tflock`. Con workspaces se suma `DeleteObject` en
    las keys. (fuente: misma)
20. `s3` contra algo que no es Amazon S3 es "best effort": HashiCorp solo prueba contra AWS. Opciones útiles para
    un emulador: `endpoints { s3 = ... }` o `AWS_ENDPOINT_URL_S3`, `use_path_style` (`force_path_style` deprecado),
    `skip_credentials_validation`, `skip_requesting_account_id`, `skip_s3_checksum`, `insecure`. (fuente: misma)

Workspaces
21. Workspaces CLI = varios estados con el **mismo** backend y las mismas credenciales. Sirven para copias
    paralelas efímeras (probar una rama). No sirven para separar dev/prod ni componentes con distintos accesos.
    (fuente: https://developer.hashicorp.com/terraform/cli/workspaces)
22. Alternativa recomendada: un root module por entorno, con su backend, que solo tiene el `backend` y llamadas
    `module` (un directorio por entorno). (fuente: misma)
23. En s3, una workspace no `default` vive en `<workspace_key_prefix>/<nombre>/<key>` (prefijo por defecto
    `env:`). (fuente: https://developer.hashicorp.com/terraform/language/backend/s3)

Refactor: `moved`
24. Cambiar la dirección de un recurso (nombre, módulo, `count`↔`for_each`) sin `moved` = destruir y crear.
    Con `moved { from = ..., to = ... }` Terraform renombra en el estado antes de planear.
    (fuente: https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)
25. Agregar `count` a un recurso que no lo tenía mueve solo a `[0]`; aun así escribe el `moved` explícito.
    Pasar de `count` a `for_each` exige un `moved` por índice: `a[0]` → `a["x"]`. (fuente: misma)
26. Renombrar una llamada `module` (o ponerle `count`) también se hace con `moved` sobre `module.a` → `module.b`
    o `module.a[0]`. Si el destino tiene `count`/`for_each`, el `moved` lleva la clave. (fuente: misma)
27. Un módulo solo escribe `moved` para sus objetos y los de sus hijos. Para mover N veces, encadena
    `a→b`, `b→c`. (fuente: misma)
28. Quitar un `moved` es un cambio que rompe a quien no aplicó. En módulos internos se puede borrar cuando todos
    los estados ya aplicaron; si hay duda, déjalo. (fuente: misma)
29. `moved` no cambia el tipo de recurso salvo que el proveedor lo soporte, y no convierte un recurso gestionado
    en data source. No cruza estados: para eso, `removed` + `import`. (fuente: misma y
    https://developer.hashicorp.com/terraform/language/state/refactor)

Refactor: `removed` e `import`
30. Para soltar un recurso sin destruirlo: borra el `resource`, pon `removed { from = tipo.nombre; lifecycle {
    destroy = false } }`, quita las referencias (`validate` las encuentra) y aplica. Sin `destroy = false` el
    default es destruir. `from` va sin clave de instancia.
    (fuente: https://developer.hashicorp.com/terraform/language/state/remove)
31. `removed` solo admite provisioners de destrucción (`when = destroy`).
    (fuente: https://developer.hashicorp.com/terraform/language/block/removed)
32. Para adoptar un recurso: `resource` + `import { to = ..., id = ... }`, `plan`, ajustar hasta que no haya
    cambios, `apply`. El bloque es idempotente; se recomienda dejarlo como historia.
    (fuente: https://developer.hashicorp.com/terraform/language/import/single-resource)
33. `import`: `to` puede apuntar dentro de un módulo; `id` o `identity` (excluyentes); `id` acepta expresiones
    pero debe conocerse en el plan; `for_each` sobre lista o mapa; `provider = aws.alias`.
    (fuente: https://developer.hashicorp.com/terraform/language/block/import)
34. `plan -generate-config-out=nuevo.tf` escribe el HCL de los `import` sin `resource`. El archivo no debe
    existir. Es experimental y puede generar argumentos en conflicto: revisa, limpia y vuelve a planear.
    (fuente: https://developer.hashicorp.com/terraform/language/import/generating-configuration)
35. Mover un recurso con datos entre estados: en el origen `removed` con `destroy = false`, en el destino
    `import`; `plan` sin cambios en ambos. Respalda antes con `terraform state pull`. Requiere 1.7+.
    (fuente: https://developer.hashicorp.com/terraform/language/state/refactor)

Comandos `state`
36. `state list [dirección]` y `state show DIRECCIÓN` para inspeccionar (solo lectura). `state show -json`
    requiere 1.16+. `state list -id=<id>` encuentra la dirección de un objeto.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/state/list ·
    https://developer.hashicorp.com/terraform/cli/commands/state/show)
37. Prefiere bloques a `state mv`/`state rm`: los bloques se ven en el plan, se revisan en PR y quedan escritos.
    `state rm` y `state mv` cambian el estado sin plan previo. Si no hay más remedio, usa `-dry-run` primero.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/state/rm ·
    https://developer.hashicorp.com/terraform/cli/commands/state/mv)
38. `state mv` solo entre direcciones del mismo tipo de recurso; en equipo nadie debe aplicar entre el cambio de
    código y el `mv`. (fuente: https://developer.hashicorp.com/terraform/cli/commands/state/mv)

## 2. Trampas y errores frecuentes

- Creer que `sensitive` protege el estado. No: solo la pantalla (práctica 8).
- Subir `*.tfplan` o `.terraform/` a Git: llevan backend y valores en claro.
- Rotar un write-only cambiando solo el valor: sin subir `*_wo_version` no pasa nada.
- `removed` sin `lifecycle { destroy = false }`: destruye el recurso real.
- `state rm` deja el objeto vivo y el siguiente plan intenta crearlo otra vez; choca por nombre.
- En PowerShell, `aws_x.y["k"]` en `state rm/show` necesita comillas distintas a bash. Usa `'aws_x.y[\"k\"]'`
  o, mejor, bloques. Forma exacta en PowerShell 5.1: **POR VERIFICAR**.
- `count` por posición: si cambia la lista (p. ej. AZ), cambian los índices y Terraform reemplaza recursos.
  `for_each` con claves estables lo evita; la migración necesita un `moved` por índice.
- Poner `count` a un `module` existente sin `moved` explícito: confía en el movimiento implícito a `[0]`; mejor
  escribirlo.
- Borrar `moved` antiguos demasiado pronto: un estado viejo planea destruir.
- Variables en el bloque `backend`: error en `init`. Lo variable va por `-backend-config`.
- Workspaces para dev/prod: comparten backend y credenciales; un `select` equivocado aplica en el entorno malo.
- `-generate-config-out` sobre un archivo existente: error. Y el HCL generado puede no validar.
- `force-unlock` con un apply ajeno aún vivo: corrupción del estado.
- Mínimo de versión de `import` con `for_each` y de `removed`: la doc 1.17 no lo indica en esas páginas; la
  guía de refactor exige 1.7+ para el flujo `removed` + `import`. Versión exacta de `for_each` en `import`:
  **POR VERIFICAR**.

## 3. Qué revisar en un repo

- Estado, backups y planes fuera de Git (`*.tfstate`, `*.tfstate.*`, `*.tfplan`, `.terraform/`).
- Secretos gestionados por el servicio o cargados fuera de Terraform; ningún data source lee valores de secretos y
  ninguna salida del root los expone.
- Entornos por directorio, no por workspaces.
- Claves estables en `for_each`; un `count` indexado por AZ reemplaza recursos si cambia la lista: pasar a
  `for_each` exige un `moved` por índice (práctica 25).
- Un módulo con `count` como interruptor: quitarlo exige `moved { from = module.x[0]; to = module.x }`.
- Un estado local desechable (emulador) se puede borrar y reaplicar; en un entorno real nunca: `removed`/`import`.
- `-lock=false` no se copia a un backend compartido.
- Contra un emulador, `moved`, `import` y `removed` son operaciones del estado y del plan, sin API nueva (no
  probado: **POR VERIFICAR**); `import` sí llama a `Read` del recurso.

## 4. Fuentes

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://developer.hashicorp.com/terraform/language/state | State | Propósito, no editar JSON, usar -json | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/purpose | Purpose of state | Uno a uno, metadatos, caché, equipos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/locking | State locking | Bloqueo automático, -lock=false, force-unlock | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/sensitive-data | Sensitive data in state | sensitive vs ephemeral vs write-only, versiones | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/workspaces | Workspaces | Qué son, backends que las soportan | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/workspaces | CLI workspaces | Cuándo no usarlas, alternativa root por entorno | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/remote | Remote state | Compartir salidas, bloqueo remoto | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/refactor | Refactor state | removed + import entre estados, 1.7+ | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/state/remove | Remove a resource from state | removed con destroy = false | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/backend | Backend block | Reglas, parcial, migración, secretos en .terraform | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/backend/local | local backend | path, workspace_dir, flags legados | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/backend/s3 | s3 backend | use_lockfile, permisos, cifrado, endpoints, best effort | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/modules/develop/refactoring | Refactoring modules | moved: count/for_each, módulos, cadenas, borrado | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/moved | moved block | from/to, renombre antes del plan | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/removed | removed block | lifecycle.destroy, provisioners de destrucción | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/import | Import overview | Flujos individual, masivo y generado | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/import | import block | to, id/identity, for_each, provider | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/import/single-resource | Import a single resource | Pasos, idempotencia, módulos, dejar el bloque | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/import/generating-configuration | Generate configuration | -generate-config-out, experimental, conflictos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/manage-sensitive-data/ephemeral | Ephemeral values | Recursos efímeros y write-only con ejemplos | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/block/ephemeral | ephemeral block | Dónde se pueden usar, open/renew/close | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only | Write-only arguments | 1.11+, *_wo_version, rotación | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/state/mv | terraform state mv | Uso, -dry-run, -lock-timeout, mismo tipo | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/state/rm | terraform state rm | Uso, preferir removed, comillas por shell | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/state/list | terraform state list | Filtros por dirección e -id | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/state/show | terraform state show | Uso, -json desde 1.16 | 2026-11-21 |
