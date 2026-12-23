# CLI y automatización (Terraform 1.17)

Área E de la skill `terraform-core`. Fuente: developer.hashicorp.com/terraform y github.com/hashicorp, leídas el
2026-11-21; versiones revisadas el 2026-11-28. Lo propio del proveedor AWS, el backend S3 con
`use_lockfile`, TFLint/Checkov y el pipeline CI están en la skill `terraform-aws` (prácticas 12, 17 y 19): aquí no
se repiten. El CI en CodeBuild está en la skill `aws-codebuild`.
Fuera de alcance: HCP Terraform, Enterprise, `terraform login`, Stacks, Terraform Policy (`-policies`).

## 1. Prácticas

init y lock file
1. `init` siempre se puede repetir. Instala módulos nuevos, respeta el lock y nunca borra configuración ni estado.
   Ante la duda, vuelve a correrlo. (fuente: https://developer.hashicorp.com/terraform/cli/commands/init)
2. `init -upgrade` es la única forma de subir proveedores: ignora el lock y elige lo más nuevo que cumpla las
   restricciones. También actualiza módulos ya instalados. Revisa el diff del lock y commitéalo.
   (fuente: https://developer.hashicorp.com/terraform/language/files/dependency-lock)
3. En CI usa `init -lockfile=readonly`: verifica checksums pero no toca el lock. Choca con `-upgrade`.
   (fuente: init)
4. El lock solo guarda **proveedores**, no módulos. Un módulo de registro se fija con restricción exacta. Los
   módulos locales van por ruta relativa y no necesitan versión. (fuente: dependency-lock)
5. Hashes: `zh:` es el hash del zip oficial (solo vale para instalar desde registro); `h1:` es el preferido y
   cubre zip, directorio y espejos. Una instalación normal desde registro deja `zh:` de todas las plataformas y `h1:`
   solo de la actual. Si alguien instala desde espejo, caché o otra arquitectura, corre antes
   `terraform providers lock -platform=linux_amd64 -platform=linux_arm64 ...`.
   (fuente: dependency-lock; https://developer.hashicorp.com/terraform/cli/commands/providers/lock)
6. Verificación TOFU: el primer checksum registrado manda. Si luego no coincide, `init` falla. No borres el lock
   para "arreglarlo": investiga por qué cambió. (fuente: dependency-lock)
7. Configuración parcial de backend: deja fuera del `.tf` lo que cambia por entorno y pásalo con
   `init -backend-config=archivo` o `-backend-config="clave=valor"`. Al cambiar de backend hay que elegir
   `-migrate-state` (copia el estado) o `-reconfigure` (no copia nada). `-force-copy` responde que sí a todo.
   (fuente: init)
8. Fuentes dinámicas: desde 1.15.0, variables y locals en `source` y `version` de un `module` (variables con
   `const = true`); desde 1.17.0, también en `required_providers` (`source` y `version`, PR #39153). Se resuelven en
   `init` y no pueden depender del plan. Rompen con versiones anteriores, y `required_version = ">= 1.10"` las
   admite: sube el mínimo si las usas. La página del bloque `terraform` aún dice "solo constantes"
   (contradicción de la doc, 2026-11-28). (fuente: init; https://github.com/hashicorp/terraform/blob/v1.15/CHANGELOG.md;
   https://github.com/hashicorp/terraform/blob/v1.17/CHANGELOG.md; https://github.com/hashicorp/terraform/pull/39153)

plan y apply
9. En automatización, flujo en dos pasos: `plan -input=false -out=tfplan` y luego `apply -input=false tfplan`.
   Así se aplica exactamente lo revisado. (fuente: https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform)
10. El plan guardado es secreto: guarda configuración, variables y valores `sensitive` en claro. No uses sufijo
    `.tf`. Con plan guardado no se aceptan otras opciones de planeación y `-auto-approve` se ignora.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/plan; https://developer.hashicorp.com/terraform/cli/commands/apply)
11. Aplicar un plan invalida los otros planes hechos sobre el mismo estado: un solo plan pendiente a la vez. Si se
    aplica en otra máquina: mismo SO y arquitectura, mismos proveedores, misma ruta absoluta y `.terraform` incluido.
    (fuente: automate-terraform)
12. `-detailed-exitcode` en `plan`: 0 sin cambios, 1 error, 2 hay cambios. Los códigos de salida y la salida
    `-json` son la interfaz estable; el texto humano no. (fuente: plan; https://developer.hashicorp.com/terraform/language/v1-compatibility-promises)
13. `-target` solo para emergencias (recuperar un error). Su uso rutinario deja drift sin detectar y estado confuso.
    La alternativa es partir la configuración. (fuente: plan)
14. `-replace=DIRECCION` sustituye a `terraform taint`: fuerza destruir y crear una instancia y se ve en el plan
    antes de aplicar. No se combina con `-destroy`. (fuente: plan)
15. Modos exclusivos: `-destroy` (plan de borrar todo) y `-refresh-only` (solo actualiza estado y outputs con lo
    real, sin tocar infraestructura). Prefiere `apply -refresh-only` a `terraform refresh` y `apply -destroy` a
    `terraform destroy`: los segundos no están en la promesa v1. (fuente: plan; v1-compatibility-promises)
16. `-refresh=false` y el nuevo `-minimal-refresh` (1.17.0) aceleran el plan pero ignoran drift. No se combinan
    entre sí ni con `-refresh-only`. No los uses al subir de proveedor: Terraform igual refresca lo que cambió de
    esquema. En un plan de verificación no van: el plan sin cambios existe para ver drift. (fuente: plan; CHANGELOG v1.17)
17. Si `apply` falla, no hay rollback: guarda lo hecho en el estado, libera el lock y sale. Arregla y vuelve a
    aplicar. (fuente: apply)
18. `-auto-approve` también aprueba destrucciones. Solo en entornos no críticos (p. ej. un entorno local).
    (fuente: apply; automate-terraform)
19. `-lock=false` es peligroso si otro proceso puede tocar el mismo estado. Prefiere `-lock-timeout=60s`.
    (fuente: plan)
20. `-var` cambia de comillas según el shell; para valores complejos usa `-var-file`. (fuente: plan)

Otros comandos
21. `fmt -check -recursive` en CI: sin `-recursive` solo mira el directorio actual. El estilo canónico puede
    cambiar un poco entre versiones: tras subir Terraform, corre `fmt` en el mismo cambio.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/fmt)
22. `validate` revisa sintaxis y coherencia interna, no APIs ni estado remoto. Necesita `init`; en CI sin
    credenciales usa `init -backend=false`. (fuente: https://developer.hashicorp.com/terraform/cli/commands/validate)
23. En scripts, `output -json` o `output -raw` (solo string, número, bool). Ambos muestran `sensitive` en claro;
    los ephemeral no salen nunca. (fuente: https://developer.hashicorp.com/terraform/cli/commands/output)
24. `show -json tfplan` es la vía estable para revisar un plan con herramientas. También muestra secretos en claro.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/show)
25. `graph -type=plan -draw-cycles | dot -Tpng` para diagnosticar ciclos. `-draw-cycles` exige `-type`.
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/graph)
26. `console` evalúa expresiones contra el estado y **toma el lock** mientras está abierta. Se puede usar sin
    interacción: `echo 'expr' | terraform console`. `-plan` evalúa contra el plan (más lento).
    (fuente: https://developer.hashicorp.com/terraform/cli/commands/console)

Entorno, configuración y depuración
27. `TF_IN_AUTOMATION` solo es cosmético: quita las sugerencias de "siguiente comando". No evita prompts. Para eso
    `-input=false` o `TF_INPUT=0`. (fuente: https://developer.hashicorp.com/terraform/cli/config/environment-variables)
28. Otras variables útiles: `TF_VAR_nombre` (se evalúa al final), `TF_CLI_ARGS` y `TF_CLI_ARGS_plan` (se insertan
    antes de los flags escritos), `TF_DATA_DIR` (igual en todos los comandos desde `init`), `TF_WORKSPACE` (solo en
    no interactivo), `TF_REGISTRY_CLIENT_TIMEOUT` (10 s por defecto), `TF_STATE_PERSIST_INTERVAL` (mínimo 20 s).
    (fuente: environment-variables)
29. Caché de plugins (`plugin_cache_dir` o `TF_PLUGIN_CACHE_DIR`): el directorio debe existir, no es seguro con
    varios `init` simultáneos y Terraform nunca limpia versiones viejas. Solo se usa si el paquete coincide con el
    lock; no actives `plugin_cache_may_break_dependency_lock_file`. En Windows, barras `/` en la ruta.
    (fuente: https://developer.hashicorp.com/terraform/cli/config/config-file)
30. Archivo de configuración de la CLI: `%APPDATA%\terraform.rc` en Windows, `~/.terraformrc` en el resto, o
    `TF_CLI_CONFIG_FILE`. No configures un `network_mirror` en el que no confíes. (fuente: config-file)
31. Depuración: `TF_LOG=TRACE|DEBUG|INFO|WARN|ERROR` a stderr; `TF_LOG_CORE` y `TF_LOG_PROVIDER` separan core y
    proveedor; `TF_LOG_PATH` necesita `TF_LOG`. El formato del log (también `TF_LOG=JSON`) no es estable.
    Que el log pueda contener secretos: la página no lo dice (releída 2026-11-28) y hasta sugiere publicarlo en un
    gist para reportar bugs. Trátalo como sensible y revísalo antes de compartirlo (POR VERIFICAR).
    (fuente: https://developer.hashicorp.com/terraform/internals/debugging)

Versiones y compatibilidad
32. 1.17 es menor de la serie 1.x: la guía de actualización no lista cambios incompatibles. Lee el CHANGELOG antes de
    subir. 1.17.0 salió el 2026-10-21, 1.17.1 el 2026-10-28, 1.17.2 el 2026-11-11 y 1.17.3 el
    2026-12-02 (dependencias y Go 1.26.11), la última estable al 2026-12-22. 1.18.0 solo traía al 2026-11-28 experimentos alpha (deferred actions con
    `-allow-deferral`, `terraform test cleanup`, `backend` y `skip_cleanup` en tests).
    (fuente: https://developer.hashicorp.com/terraform/language/upgrade-guides; CHANGELOG v1.17;
    https://github.com/hashicorp/terraform/releases; https://github.com/hashicorp/terraform/blob/main/CHANGELOG.md)
32b. 1.17.2 corrige un ciclo cuando un proveedor referencia un recurso con `destroy = false` (#39507). Si alguien
    corre 1.17.0 o 1.17.1 con un bloque `removed`, puede verlo. Otra razón para fijar la versión en un solo sitio.
    (fuente: CHANGELOG v1.17)
33. La promesa v1 cubre `init`, `validate`, `plan`, `apply`, `show`, `output`, `fmt`, `state list/pull/push/show` y
    sus flags (incluido `-target`). No cubre `destroy`, `console`, `import`, `refresh`, `state mv/rm`,
    `workspace`, el texto humano ni el log. Automatiza solo con lo protegido.
    (fuente: v1-compatibility-promises)
34. El estado puede ganar formatos nuevos: bajar de versión de Terraform no está garantizado. Sube en un entorno
    descartable primero (p. ej. el local). (fuente: v1-compatibility-promises)

## 2. Trampas y errores frecuentes

- Creer que `TF_IN_AUTOMATION=1` desactiva los prompts: no. Sin `-input=false`, un plan con variable sin valor
  espera respuesta o falla según haya stdin.
- Commitear `tfplan` o subirlo como artefacto público: lleva secretos en claro.
- Usar `-target` para "aplicar solo lo mío" a diario. Deja el resto sin revisar.
- `terraform refresh` o `plan -refresh-only` como señal de drift: ver la nota de 1.17.0 + aws 6.70 en
  `terraform-aws` (práctica 19).
- Borrar `.terraform.lock.hcl` cuando `init` se queja de checksums: oculta un proveedor alterado o un espejo roto.
- Dos `init` en paralelo con la misma caché de plugins: comportamiento indefinido.
- Dejar `terraform console` abierta: bloquea el estado y el siguiente `apply` espera o falla por lock.
- Parsear la salida de texto de `plan` o `output` en scripts: puede cambiar en cualquier versión.
- `TF_LOG_PATH` sin `TF_LOG`: no escribe nada.
- `fmt -check` sin `-recursive`: no mira los módulos.
- Cambiar de backend sin `-migrate-state`: el entorno parece vacío y el plan quiere crear todo.
- `-auto-approve` en un entorno real: aprueba también los destroy.
- Usar variables en `source` de un módulo (1.15) o en `required_providers` (1.17) con un `required_version` que
  admite versiones anteriores: el error aparece en quien tenga Terraform viejo.
- Probar los experimentos de 1.18 (`-allow-deferral`, `skip_cleanup`): solo existen en builds alpha.

## 3. Qué revisar en un wrapper o CI

- Versión de Terraform fijada en un solo sitio (imagen oficial en Docker o similar) y la misma en el CI.
- Entorno como lista cerrada y ruta resuelta comparada antes de correr.
- `-input=false` o `TF_INPUT=0` siempre: con `docker -i`, un plan con una variable sin valor se queda esperando
  en vez de fallar. `TF_IN_AUTOMATION` no lo evita (práctica 27).
- `fmt -check -recursive`, `validate` y drift por código de salida (`plan -detailed-exitcode`).
- `init -lockfile=readonly` también en la verificación local, no solo en el CI.
- `-lock=false` solo con motivo escrito y nunca contra un backend compartido; mejor `-lock-timeout`.
- Caché de plugins compartida entre corridas paralelas: comportamiento indefinido.
- Reenviar `TF_LOG`, `TF_LOG_PATH` y `TF_VAR_*` al contenedor si se depura con ellos.
- Lock con `h1:` de todas las plataformas que lo usen (`providers lock -platform=...`).
- Planes guardados y estado ignorados por git (`*.tfplan`, `tfplan`, `*.plan`, `*.tfstate`, `*.tfstate.*`).

Receta para un entorno real (POR VERIFICAR contra los hooks del proyecto):
`init -input=false -lockfile=readonly -backend-config=...` → `plan -input=false -lock-timeout=60s -out=tfplan
-detailed-exitcode` → `show -json tfplan` para revisar → `apply -input=false tfplan` lo ejecuta una persona.

## 4. Fuentes

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://developer.hashicorp.com/terraform/cli/commands/init | Command: init | `-upgrade`, `-lockfile=readonly`, `-backend-config`, `-migrate-state`/`-reconfigure`, `const`, idempotencia | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/plan | Command: plan | modos, `-target`, `-replace`, `-out`, `-detailed-exitcode`, `-lock`, `-minimal-refresh` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/apply | Command: apply | plan guardado, `-auto-approve`, sin rollback | 2026-11-21 |
| https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform | Running Terraform in automation | flujo no interactivo, un plan pendiente, plan en otra máquina | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/config/environment-variables | Environment variables | `TF_*`, `TF_IN_AUTOMATION` cosmético, `TF_INPUT` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/config/config-file | CLI configuration file | caché de plugins, `provider_installation`, ubicación en Windows | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/files/dependency-lock | Dependency lock file | alcance, `h1:`/`zh:`, TOFU, `-upgrade` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/providers/lock | Command: providers lock | `-platform`, espejos, `-enable-plugin-cache` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/fmt | Command: fmt | `-check`, `-recursive`, estilo cambia entre versiones | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/validate | Command: validate | qué revisa, `init -backend=false` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/output | Command: output | `-json`, `-raw`, secretos en claro | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/show | Command: show | `-json` de plan y estado | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/graph | Command: graph | `-type`, `-draw-cycles` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/cli/commands/console | Command: console | lock, uso por tubería, `-plan` | 2026-11-21 |
| https://developer.hashicorp.com/terraform/internals/debugging | Debugging Terraform | niveles de `TF_LOG`, core/proveedor, log no estable | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/v1-compatibility-promises | Terraform v1.x compatibility promises | comandos protegidos, interfaces estables | 2026-11-21 |
| https://developer.hashicorp.com/terraform/language/upgrade-guides | Upgrading to Terraform v1.17 | sin cambios incompatibles | 2026-11-21 |
| https://github.com/hashicorp/terraform/blob/v1.17/CHANGELOG.md | CHANGELOG v1.17 | fechas, `-minimal-refresh`, variables en requisitos de proveedor, 1.17.1, fix #39507 en 1.17.2, 1.17.3 sin entradas | 2026-11-28 |
| https://github.com/hashicorp/terraform/releases | Releases | 1.17.2 marcada "Latest"; sin 1.18 publicada | 2026-11-28 |
| https://github.com/hashicorp/terraform/blob/main/CHANGELOG.md | CHANGELOG main | 1.18.0 sin publicar, solo experimentos alpha | 2026-11-28 |
| https://github.com/hashicorp/terraform/blob/v1.15/CHANGELOG.md | CHANGELOG v1.15 | variables en `source`/`version` de módulos (#38217), `deprecated` | 2026-11-28 |
| https://github.com/hashicorp/terraform/pull/39153 | PR dynamic provider sources | variables `const` y locals en `required_providers` | 2026-11-28 |
