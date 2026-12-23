# Docker: prácticas con fuente

Leído el 2026-12-03. Las fuentes se citan con la ruta tras `https://docs.docker.com/`, p. ej. `(reference/dockerfile/#run)`
es https://docs.docker.com/reference/dockerfile/#run. Lo dudoso o contradictorio está marcado **POR VERIFICAR** y
reunido en §13.

## §1 Dockerfile: directivas e instrucciones

### 1.1 Directivas del parser
- Solo al inicio del archivo, una vez cada una. Después de un comentario normal o una instrucción ya no son
  directivas. (reference/dockerfile/#parser-directives)
- `# syntax=docker/dockerfile:1` fija el frontend; sin ella BuildKit usa el que trae incluido. `docker/dockerfile:1-labs`
  trae funciones no estables (`FROM --reset`, `ENV --unset`, `LABEL --unset`, `VOLUME --unset`).
  (reference/dockerfile/#syntax, reference/dockerfile/#from---reset)
- `# escape=`` ` `` cambia el escape a backtick, pensado para Windows. (reference/dockerfile/#escape)
- `# check=skip=<reglas|all>` y `# check=error=true`, combinables con `;`. Desde Dockerfile 1.8. Con `error=true`
  fijar `syntax` a una versión concreta (`docker/dockerfile:1.N`): un check nuevo podría romper el build.
  (reference/dockerfile/#check)

### 1.2 Instrucciones: lo que más falla
- **FROM**: sin tag usa `latest`; admite `@sha256:...`. Cada FROM empieza una etapa limpia. Solo `ARG` puede ir antes.
  (reference/dockerfile/#from)
- **RUN --mount** (Dockerfile 1.2+):
  - `bind` (tipo por defecto): solo lectura; con `rw` los cambios se descartan. No queda en la imagen.
    (reference/dockerfile/#run---mounttypebind)
  - `cache`: `id`, `sharing=shared|private|locked`. No se exporta con `--cache-to` y en un runner nuevo empieza vacía:
    el build no debe depender de ella. (reference/dockerfile/#run---mounttypecache)
  - `secret`: `id`, `target` (por defecto `/run/secrets/<id>`), `env` (1.10+), `required`, `mode` 0400.
    (reference/dockerfile/#run---mounttypesecret)
  - `ssh`: `id` por defecto `default`. (reference/dockerfile/#run---mounttypessh)
  - `tmpfs` con `size`. (reference/dockerfile/#run---mounttypetmpfs)
- **RUN --network=default|none|host** (1.3+); `host` exige el entitlement `network.host`.
  **RUN --security=insecure** (1.20+) equivale a `--privileged` y exige `security.insecure`.
  (reference/dockerfile/#run---network, reference/dockerfile/#run---security)
- La caché de un RUN no se invalida sola (p. ej. `apt-get dist-upgrade -y`); `--no-cache` la invalida.
  (reference/dockerfile/#run)
- **COPY**:
  - `--from=<etapa|imagen|contexto>`; la ruta se resuelve desde la raíz de ese origen. (reference/dockerfile/#copy---from)
  - `--chown`: sin él, UID/GID 0. Con nombres, BuildKit lee `/etc/passwd` y `/etc/group` de la imagen y falla si no
    existen. Con `--link` usar IDs numéricos. (reference/dockerfile/#copy---chown)
  - `--chmod` octal, o simbólico desde 1.14. Ni `--chmod` ni `--chown` existen en Windows. (reference/dockerfile/#copy---chmod)
  - `--link` (1.4): capa independiente, no lee el estado anterior. (reference/dockerfile/#copy---link)
  - `--exclude` (1.19), `--parents` (1.20). (reference/dockerfile/#copy---exclude, reference/dockerfile/#copy---parents)
  - Con varios orígenes o comodines, el destino debe terminar en `/`. (reference/dockerfile/#copy)
- **ADD**: igual que COPY más URLs, git y tar. Un tar local se desempaqueta; una URL no (`--unpack`, 1.17).
  `--checksum=sha256:...` (1.6) para URLs; en git, un commit. `.git` se excluye salvo `--keep-git-dir`. ADD no
  autentica con credenciales en la URL: usar los secretos de build `HTTP_AUTH_TOKEN_<host>` o
  `HTTP_AUTH_HEADER_<host>`, o RUN con curl y un secreto. (reference/dockerfile/#add---checksum,
  reference/dockerfile/#adding-files-from-a-url)
- **COPY o ADD**: COPY para archivos locales y entre etapas; ADD para descargas remotas con checksum; para archivos que
  solo necesita un RUN, mejor un bind mount. (build/building/best-practices/)
- **WORKDIR**: lo crea si no existe; las rutas relativas se acumulan; por defecto `/` pero la base puede cambiarlo:
  fijarlo absoluto. (reference/dockerfile/#workdir, reference/build-checks/)
- **USER**: aplica a RUN, ENTRYPOINT y CMD. (reference/dockerfile/#user) Crear el usuario con UID/GID explícito (la
  asignación no es determinista), evitar sudo, `useradd --no-log-init` con UIDs grandes. (build/building/best-practices/)
- **EXPOSE** solo documenta; no publica. (reference/dockerfile/#expose)
- **HEALTHCHECK**: por defecto `--interval=30s`, `--timeout=30s`, `--start-period=0s`, `--start-interval=5s` (Engine
  25+), `--retries=3`. Salida 0 sano, 1 no sano. Solo cuenta el último. (reference/dockerfile/#healthcheck)
- **STOPSIGNAL**: SIGTERM por defecto. (reference/dockerfile/#stopsignal)
- **LABEL**: comillas dobles (las simples no interpolan). **MAINTAINER** está deprecado: usar
  `LABEL org.opencontainers.image.authors`. (reference/dockerfile/#label, reference/dockerfile/#maintainer-deprecated)
- **ONBUILD** se ejecuta en el FROM de quien use la imagen y no pasa a los nietos. (reference/dockerfile/#onbuild)

### 1.3 Forma shell o exec, CMD y ENTRYPOINT
- Exec es JSON con comillas dobles y sin shell: `["echo","$HOME"]` no expande. Shell usa `/bin/sh -c`.
  (reference/dockerfile/#shell-and-exec-form)
- Con ENTRYPOINT en forma shell el proceso no es PID 1 y no recibe SIGTERM: `docker stop` termina en SIGKILL tras el
  timeout. Usar forma exec, o `exec` en el script de arranque. (reference/dockerfile/#entrypoint)
- ENTRYPOINT exec + CMD exec se concatenan (CMD son los argumentos por defecto). ENTRYPOINT shell ignora CMD. Si la
  base tiene CMD y defines ENTRYPOINT, el CMD se vacía. (reference/dockerfile/#understand-how-cmd-and-entrypoint-interact)
- La regla `JSONArgsRecommended` avisa de CMD/ENTRYPOINT en forma shell. (reference/build-checks/)

### 1.4 ARG, ENV y plataforma
- Un ARG declarado antes de FROM solo sirve para FROM; dentro de la etapa hay que redeclararlo sin valor. Una etapa
  hereda los ARG de sus etapas padre. (reference/dockerfile/#understand-how-arg-and-from-interact)
- ARG no persiste en la imagen, pero se ve en `docker history` y en la attestation de provenance `max`. ENV persiste
  aunque luego se haga unset en otra capa. Ningún secreto en ARG ni ENV. (reference/dockerfile/#arg,
  build/building/best-practices/, build/building/secrets/)
- ENV gana sobre un ARG del mismo nombre. `ENV X=${X:-default}` persiste el valor del ARG. (reference/dockerfile/#using-arg-variables)
- Cambiar un ARG invalida la caché desde su primer uso. (reference/dockerfile/#impact-on-build-caching)
- Los proxies (`HTTP_PROXY`, `NO_PROXY`...) son ARG predefinidos que no van al historial salvo que se declaren.
  (reference/dockerfile/#predefined-args)
- `TARGETPLATFORM`, `TARGETOS`, `TARGETARCH`, `BUILDPLATFORM`...: ámbito global; redeclarar sin valor para usarlos en la
  etapa. (reference/dockerfile/#automatic-platform-args-in-the-global-scope)
- `ENV k v` (sin `=`) está desaconsejado; la regla `LegacyKeyValueFormat` lo marca. (reference/dockerfile/#env)

### 1.5 Heredocs y sustitución
- `RUN <<EOT bash ... EOT` y `COPY <<EOF archivo`. Delimitador entre comillas = sin expansión. (reference/dockerfile/#here-documents)
- `${var:-x}`, `${var:+x}` funcionan en ADD, COPY, ENV, EXPOSE, FROM, LABEL, USER, VOLUME, WORKDIR...; en RUN, CMD y
  ENTRYPOINT expande el shell. (reference/dockerfile/#environment-replacement)

## §2 Build checks
- Desde Dockerfile 1.8 / Buildx 0.15, cada build valida el Dockerfile; los fallos son avisos con exit 0.
  `docker build --check .` solo valida y sale distinto de 0 si hay violaciones. (build/checks/)
- Hacer fallar el build: `# check=error=true` o `--build-arg BUILDKIT_DOCKERFILE_CHECK=error=true`. Saltar:
  `# check=skip=Regla1,Regla2`. Experimentales con `# check=experimental=all`. (build/checks/)
- Reglas (reference/build-checks/):
  - Nombres y formato: `StageNameCasing`, `FromAsCasing`, `ConsistentInstructionCasing`, `DuplicateStageName`,
    `ReservedStageName`, `NoEmptyContinuation`, `LegacyKeyValueFormat`, `ExposeProtoCasing`, `ExposeInvalidFormat`.
  - Semántica: `JSONArgsRecommended`, `MaintainerDeprecated`, `UndefinedArgInFrom`, `InvalidDefaultArgInFrom`,
    `UndefinedVar`, `WorkdirRelativePath`, `MultipleInstructionsDisallowed`, `CopyIgnoredFile`.
  - Plataforma: `RedundantTargetPlatform`, `FromPlatformFlagConstDisallowed`.
  - Seguridad: `SecretsUsedInArgOrEnv`.
  - Experimental: `InvalidDefinitionDescription`.

## §3 Buenas prácticas de imagen
- Imagen base oficial o verificada y pequeña; una imagen para build/test y otra delgada para producción.
  (build/building/best-practices/)
- Fijar por digest (`FROM alpine:3.21@sha256:...`) da reproducibilidad pero renuncia a parches automáticos: actualizar
  con Dependabot (`package-ecosystem: "docker"`). (build/building/best-practices/)
- `docker build --pull` trae la base nueva; `--no-cache` reejecuta pasos. Uno no implica el otro. (build/building/best-practices/)
- Multi-stage: compilar en una etapa y copiar solo el artefacto; la final puede ser `FROM scratch`. Las etapas que no
  dependen entre sí corren en paralelo. (build/building/multi-stage/, build/building/best-practices/)
- `.dockerignore` (sintaxis tipo .gitignore) mantiene chico el contexto que se envía al builder. (build/building/best-practices/,
  build/cache/optimize/)
- apt: `apt-get update && apt-get install -y --no-install-recommends ...` en el mismo RUN, `rm -rf /var/lib/apt/lists/*`.
  Un `apt-get update` en su propia capa deja una caché vieja. (build/building/best-practices/)
- Pipes: `set -o pipefail &&` para que falle el paso si falla un comando intermedio. (build/building/best-practices/)
- Usuario no root, WORKDIR absoluto, CMD/ENTRYPOINT en JSON, no instalar paquetes de más. (build/building/best-practices/)

## §4 Caché de build
- Una capa que cambia invalida todas las siguientes: lo que cambia poco va primero. Patrón: copiar los manifiestos de
  dependencias, instalarlas y después copiar el código. (build/cache/, build/cache/optimize/)
- Bind mount en vez de COPY si el código solo sirve para generar un artefacto: COPY lo mete en la caché. (build/cache/optimize/)
- Cache mounts para gestores de paquetes: npm `/root/.npm`, pip `/root/.cache/pip`, Go `/go/pkg/mod`, apt con
  `sharing=locked`. (build/cache/optimize/)
- La caché local no se comparte entre builders: en CI exportarla con `--cache-to` e importarla con `--cache-from`.
  (build/cache/optimize/, build/cache/backends/)
- Backends: `inline` (dentro de la imagen; sin `mode`), `registry` (imagen aparte), `local`, `gha` (beta), `s3` y
  `azblob` (experimentales). Con el driver `docker`, solo `inline`, `local`, `registry` y `gha`, y solo con el
  containerd image store. (build/cache/backends/)
- `mode=min` (por defecto, solo capas de la imagen final) o `mode=max` (también intermedias: más aciertos, más peso).
  Para una caché por rama, un `ref` distinto por rama. (build/cache/backends/)
- `--no-cache-filter etapa` invalida solo esas etapas. (reference/cli/docker/buildx/build/)

## §5 Secretos, multi-plataforma, attestations y Bake

### 5.1 Secretos y SSH en build
- Nunca ARG, ENV ni COPY para credenciales: persisten o se filtran. (build/building/secrets/, build/cache/backends/)
- `docker build --secret id=aws,src=$HOME/.aws/credentials .` y `RUN --mount=type=secret,id=aws ...` (archivo en
  `/run/secrets/aws`, o `env=VAR`). `--secret id=API_TOKEN` toma la variable de entorno del mismo nombre si está definida; si no, busca un archivo
  con ese nombre. Mejor explícito: `env=API_TOKEN` o `src=...`.
  (build/building/secrets/, reference/cli/docker/buildx/build/)
- SSH: `docker buildx build --ssh default .` con `RUN --mount=type=ssh ...` para repos privados. (build/building/secrets/)
- Contexto Git remoto privado: secretos `GIT_AUTH_TOKEN` o `GIT_AUTH_HEADER`. (build/building/secrets/)

### 5.2 Multi-plataforma
- `--platform linux/amd64,linux/arm64` produce un índice multi-plataforma, que necesita un image store con manifest
  lists: el containerd image store o un builder `docker-container` (`docker buildx create --driver docker-container`)
  con `--push`. El containerd image store es el de Docker Desktop y, desde Engine 29.0, el de las instalaciones nuevas;
  un daemon actualizado sigue con overlay2 hasta activar `"features": {"containerd-snapshotter": true}`.
  (build/building/multi-platform/, reference/cli/docker/buildx/build/, engine/storage/containerd/)
- Tres estrategias: QEMU (sin tocar el Dockerfile, lento), nodos nativos (`docker buildx create --append`) y
  cross-compilación. La doc prefiere las dos últimas. (build/building/multi-platform/)
- Cross-compilación: `FROM --platform=$BUILDPLATFORM golang:alpine AS build`, `ARG TARGETOS TARGETARCH`,
  `GOOS=$TARGETOS GOARCH=$TARGETARCH go build`. (build/building/multi-platform/)

### 5.3 Attestations
- SBOM (paquetes) y provenance (cómo se construyó), formato in-toto. Provenance `mode=min` se crea por defecto,
  pero solo se adjunta al subir la imagen a un registro. (build/metadata/attestations/,
  reference/cli/docker/buildx/build/)
- `--sbom=true`, `--provenance=mode=max`; apagar con `--provenance=false` o `BUILDX_NO_DEFAULT_ATTESTATIONS`.
  (build/metadata/attestations/, reference/cli/docker/buildx/build/)
- `mode=max` incluye los valores de ARG: otra razón para no poner secretos ahí. (reference/dockerfile/#arg)
- El driver `docker` necesita el containerd image store para attestations. (build/metadata/attestations/)

### 5.4 Bake
- `docker buildx bake` lee un archivo HCL o JSON (p. ej. `docker-bake.hcl`), o un compose, con `group` y `target`, y
  construye varios targets en paralelo. (build/bake/)

## §6 `docker run` y operación de contenedores

### 6.1 Puertos y red
- `-p 8080:80` publica en todas las direcciones del host (0.0.0.0 y [::]) y UFW no lo bloquea. Para local:
  `-p 127.0.0.1:8080:80`. Antes de Engine 28.0.0, otros equipos del mismo segmento L2 alcanzaban también lo
  publicado en localhost: actualizar. (reference/cli/docker/container/run/#publish, engine/network/port-publishing/,
  engine/network/packet-filtering-firewalls/)
- `-P` publica los EXPOSE en puertos aleatorios. (reference/cli/docker/container/run/#publish-all)
- La red bridge por defecto solo comunica por IP; en una red creada por el usuario los contenedores se encuentran por
  nombre (DNS). (reference/cli/docker/container/run/#network)
- `--add-host host.docker.internal=host-gateway` para llegar al host. (reference/cli/docker/container/run/#add-host)

### 6.2 Almacenamiento
- `-v /ruta:/ctr` crea el directorio del host si no existe (error silencioso con rutas mal escritas). `--mount` es
  explícito y la doc lo recomienda. (reference/cli/docker/container/run/#volume, reference/cli/docker/container/run/#mount)
- `--read-only` con `--tmpfs /tmp` para lo que deba escribirse. (reference/cli/docker/container/run/#read-only)
- `--rm` borra el contenedor y sus volúmenes anónimos; los nombrados quedan. (reference/cli/docker/container/run/#rm)
- Montar `/var/run/docker.sock` da control total del daemon. (reference/cli/docker/container/run/#volume)

### 6.3 Seguridad
- `--privileged` da todas las capabilities, desactiva seccomp y AppArmor y da acceso a todos los dispositivos: preferir
  `--cap-add` puntual. (reference/cli/docker/container/run/#privileged)
- `--security-opt no-new-privileges=true`; `seccomp=unconfined` desactiva seccomp. (reference/cli/docker/container/run/#security-opt)
- Docker quita las capabilities peligrosas por defecto; quitar además las que no se usan (`--cap-drop`).
  (engine/security/)

### 6.4 Ciclo de vida
- `--restart`: `no` por defecto, `on-failure[:n]`, `always`, `unless-stopped`. No se combina con `--rm`.
  (reference/cli/docker/container/run/#restart)
- `--init` pone un init (basado en tini) como PID 1 para reenviar señales y recoger zombis.
  (reference/cli/docker/container/run/#init)
- `docker stop`: STOPSIGNAL de la imagen o SIGTERM, y SIGKILL tras 10 s en Linux (30 s en Windows).
  (reference/cli/docker/container/stop/)
- `--pull` por defecto `missing`. (reference/cli/docker/container/run/#pull)
- `-e VAR` o `VAR` en `--env-file` sin valor toman el del entorno local. (reference/cli/docker/container/run/#env)
- `docker exec` solo funciona con PID 1 vivo y no en un contenedor pausado. (reference/cli/docker/container/exec/)

### 6.5 Imágenes
- Sin tag se usa `latest`; `@sha256:` fija la versión pero deja de recibir parches. (reference/cli/docker/image/pull/)
- Para un registro propio, el nombre lleva el host: `registro:5000/equipo/app:1.2`. (reference/cli/docker/image/tag/,
  reference/cli/docker/image/push/)
- `docker image history --no-trunc` muestra cómo se creó cada capa (y lo que se filtró en ella).
  (reference/cli/docker/image/history/)

## §7 Limpieza y disco
- `docker system df` (y `-v`) muestra cuánto ocupa cada cosa y cuánto se puede recuperar. (reference/cli/docker/system/df/)
- `docker system prune`: contenedores parados, redes sin uso, imágenes colgantes y caché de build. `-a` agrega toda
  imagen sin contenedor; `--volumes` agrega volúmenes anónimos sin uso. (reference/cli/docker/system/prune/)
- Filtros `until=24h`, `label=...`: claves distintas se combinan con AND. (reference/cli/docker/system/prune/#filter)
- `docker image prune` sin `-a` solo borra colgantes; el prompt no lista qué borrará. (reference/cli/docker/image/prune/)

## §8 Compose

### 8.1 Archivo y proyecto
- Elementos de primer nivel: `services`, `jobs`, `networks`, `volumes`, `secrets`, `configs`, `include`, `name`, `x-*`.
  La Compose Specification reemplaza los formatos 2.x y 3.x. (reference/compose-file/)
- La CLI busca `compose.yaml` o `docker-compose.yaml` en el directorio actual y sus padres. (reference/cli/docker/compose/)
- Nombre del proyecto, de mayor a menor precedencia: `-p`, `COMPOSE_PROJECT_NAME`, `name:`, carpeta que contiene el
  archivo de Compose (o el primer `-f`), carpeta actual si no hay archivo. Solo minúsculas, dígitos, `-` y `_`; debe empezar con minúscula o dígito. (reference/cli/docker/compose/)
- Compose rechaza claves desconocidas salvo las `x-*`. (reference/compose-file/extension/)

### 8.2 Servicios
- `depends_on` corto solo ordena el arranque; para esperar, forma larga con `condition: service_healthy` (y un
  `healthcheck`), `service_completed_successfully` para migraciones. `restart: true` (2.17+) y `required`.
  (reference/compose-file/workload-spec/#depends_on)
- `ports` sin IP publica en 0.0.0.0 y salta el firewall del host: `"127.0.0.1:8080:80"`, entre comillas (YAML puede
  leer base 60). `expose` no publica. (reference/compose-file/workload-spec/#ports)
- `environment` gana sobre `env_file`; en `env_file`, el último archivo gana. Booleanos YAML entre comillas.
  (reference/compose-file/container-spec/#environment, reference/compose-file/container-spec/#env_file)
- Bind corto crea el directorio del host si falta; en la forma larga `create_host_path: false` lo evita. Rutas
  relativas empiezan con `.` o `..`. (reference/compose-file/container-spec/#volumes)
- `command` en forma texto no pasa por un shell: para expandir variables, `/bin/sh -c '...'` y `$$`.
  (reference/compose-file/container-spec/#command)
- `pull_policy`: `missing` por defecto si el servicio no tiene `build`; `latest` se vuelve a bajar igual. (reference/compose-file/container-spec/#pull_policy)
- `network_mode` y `networks` son excluyentes; `ports` no va con `network_mode: host`. `container_name` impide escalar.
  (reference/compose-file/container-spec/#network_mode, reference/compose-file/workload-spec/#ports,
  reference/compose-file/services/#container_name)
- `pre_start` (contenedores de inicialización), `post_start` y `pre_stop` (hooks; `pre_stop` no corre si el contenedor
  muere solo). (reference/compose-file/services/#pre_start, reference/compose-file/services/#post_start)

### 8.3 Secretos y configs
- Declarar el secreto arriba no da acceso: el servicio debe listarlo. Se monta en `/run/secrets/<nombre>`. Origen
  `file` o `environment`. (reference/compose-file/secrets/, reference/compose-file/container-spec/#secrets)
- `configs` admite `content` inline (2.23.1+); se monta en `/<nombre>`. (reference/compose-file/configs/)

### 8.4 Redes y volúmenes
- Sin `networks`, todo va a la red `default` del proyecto. Sin `name`, el recurso se llama `<proyecto>_<nombre>`.
  (reference/compose-file/networks/, reference/compose-file/volumes/)
- `external: true`: Compose no lo crea, falla si no existe y solo admite `name` además. (reference/compose-file/networks/#external)
- `internal: true` aísla una red del exterior. (reference/compose-file/networks/)

### 8.5 Interpolación, merge y reutilización
- `${VAR:-x}` (vacía o no definida), `${VAR-x}` (solo no definida), `${VAR:?error}`, `$$` literal. Una variable sin
  valor ni default da aviso y queda vacía. Solo se interpolan valores, no claves. (reference/compose-file/interpolation/)
- Varios `-f`: el último gana; los mappings se combinan, las listas se suman; `command`, `entrypoint` y
  `healthcheck.test` se reemplazan. `!reset` vacía y `!override` reemplaza. (reference/compose-file/merge/)
- `include` trae otro proyecto con su propio directorio y `.env`; los conflictos de nombre dan aviso y no se
  fusionan. (reference/compose-file/include/)
- `extends` (servicio y archivo) no importa las dependencias. (reference/compose-file/services/#extends)
- Anchors: `x-comun: &comun` y `<<: *comun`, solo en mappings. (reference/compose-file/fragments/)

### 8.6 develop.watch, profiles y jobs
- `develop.watch` con `action: sync | rebuild | restart | sync+restart | sync+exec`; `ignore` hereda el `.dockerignore`.
  Patrones que empiezan con `*` entre comillas. `docker compose watch` o `up --watch`. (reference/compose-file/develop/,
  reference/cli/docker/compose/up/)
- `profiles`: servicios sin profile siempre corren; se activan con `--profile` o `COMPOSE_PROFILES`.
  (reference/compose-file/profiles/)
- `jobs` (experimental, requiere activar la extensión en el Engine): contenedores que terminan (migraciones,
  backups), con `triggers` `manual` o `schedule` cron de 5 campos en UTC por defecto. Un servicio no puede depender de
  un job. (reference/compose-file/jobs/)

### 8.7 CLI de Compose
- `docker compose config` muestra el modelo final tras merge e interpolación; `-q` solo valida.
  (reference/cli/docker/compose/config/)
- `up --wait` espera running o healthy; `--build`, `--remove-orphans`, `-d`. (reference/cli/docker/compose/up/)
- `down` quita contenedores y redes; `-v` también volúmenes nombrados del archivo y anónimos; nunca los externos.
  (reference/cli/docker/compose/down/)
- `compose exec` asigna TTY por defecto: `-T` en scripts. `compose run` no publica puertos salvo `-p`/`-P`.
  (reference/cli/docker/compose/exec/, reference/cli/docker/compose/run/)

## §9 Daemon (`dockerd`) y seguridad del host
- `daemon.json` en `/etc/docker/daemon.json` (Linux). Defaults: `log-driver` json-file, `data-root` /var/lib/docker,
  seccomp builtin, `iptables` true, `ip` (IP de publicación) 0.0.0.0. Almacenamiento: containerd en instalaciones nuevas desde
  29.0, overlay2 en daemons actualizados (§5.2). (reference/cli/dockerd/)
- `log-opts` van como strings: `"max-file": "3"`. (engine/logging/configure/)
- `insecure-registries` solo para pruebas. (reference/cli/dockerd/)
- Quien controla el daemon es root en el host: el grupo `docker` da privilegios de root y el acceso al socket
  puede dar root a usuarios no root; solo usuarios de confianza. (engine/install/linux-postinstall/,
  engine/security/, reference/cli/dockerd/)
- Daemon remoto: SSH (`DOCKER_HOST=ssh://usuario@host`) o TLS mutuo en 2376 (`--tlsverify`, `--tlscacert`, `--tlscert`,
  `--tlskey`; claves 0400). Nunca 2375 sin TLS (ver §13). (engine/security/protect-access/, reference/cli/dockerd/)
- **Rootless**: daemon y contenedores en un user namespace; requiere `uidmap` y 65.536 subUID/subGID;
  `dockerd-rootless-setuptool.sh install`. (engine/security/rootless/)
- **userns-remap**: el daemon sigue como root; activarlo oculta imágenes y contenedores previos (mejor en instalación
  nueva) y no va con `--pid=host`, `--network=host` ni `--privileged` sin `--userns=host`. (engine/security/userns-remap/)
- **Seccomp**: el perfil por defecto bloquea unas 44 syscalls de más de 300; la doc no recomienda cambiarlo;
  `unconfined` lo apaga. (engine/security/seccomp/)
- **AppArmor**: `docker-default` se aplica a los contenedores, no al daemon, y no en modo privilegiado.
  (engine/security/apparmor/)

## §10 Red y firewall del host
- Los puertos publicados se enrutan en la tabla `nat` antes de las reglas INPUT de ufw: el firewall del host no los
  filtra. Con firewalld, Docker crea una zona `docker` con target `ACCEPT`. (engine/network/packet-filtering-firewalls/)
- Docker activa el reenvío IP y pone FORWARD en DROP. `iptables: false` rompe la red de contenedores. No editar sus
  reglas a mano. (engine/network/packet-filtering-firewalls/)
- Defensa: publicar en `127.0.0.1` o en la IP interna. La opción `ip` de daemon.json solo vale para el bridge por
  defecto; en redes del usuario y de Compose, la opción de red `com.docker.network.bridge.host_binding_ipv4`, o
  `default-network-opts` en daemon.json para fijarla en todas las redes nuevas (no cambia las existentes).
  (reference/cli/docker/container/run/#publish, reference/cli/dockerd/, engine/network/port-publishing/)

## §11 Logs
- json-file, el driver por defecto, **no rota**: el disco se llena. La doc recomienda el driver `local` (rota y es más
  eficiente), o json-file con `max-size` y `max-file`. (engine/logging/configure/)
- Cambiar el driver en el daemon solo afecta a contenedores nuevos. (engine/logging/configure/)
- `mode: non-blocking` con `max-buffer-size` (1m por defecto) evita que un log lento frene la app, a costa de perder
  líneas. (engine/logging/configure/)
- `--log-driver none` hace que `docker logs` falle. (reference/cli/docker/container/run/#log-driver)

## §12 CLI, contextos y API
- Precedencia: flags > variables (`DOCKER_HOST`, `DOCKER_CONTEXT`...) > `config.json`. `DOCKER_CONTEXT` gana sobre
  `DOCKER_HOST` y sobre `docker context use`. (reference/cli/docker/)
- `~/.docker/config.json` puede guardar credenciales: usar `credsStore`/`credHelpers`. Las variables de proxy que la
  CLI inyecta a los contenedores quedan visibles en `docker inspect`. (reference/cli/docker/)
- API del Engine: versión 1.57 (Docker 29.10), mínima 1.40; cliente y daemon negocian la más alta común.
  `DOCKER_API_VERSION` desactiva la negociación. (reference/api/engine/)
- `sbx` (Docker Sandboxes) es otra CLI, para entornos aislados de agentes de IA. (reference/cli/sbx/)

## §13 Dudas resueltas y POR VERIFICAR

Resueltas el 2026-12-22:
- **TCP sin TLS**: deprecado desde v26.0; desde v27.0 el daemon no arranca con `--tls=false` o `--tlsverify=false` y TCP
  remoto. (engine/deprecated/)
- **`uid`, `gid` y `mode` de secretos en Compose**: solo aplican con origen `environment`; con `file` se ignoran sin
  aviso. (reference/compose-file/container-spec/)
- **`version:` en compose.yaml**: es obsoleto, solo informativo, y da aviso. (reference/compose-file/version-and-name/)
- **Interpolación en Compose**: shell > `--env-file` > `.env` del proyecto.
  (compose/how-tos/environment-variables/variable-interpolation/)
- **Cadena `DOCKER-USER`**: corre antes que las reglas de Docker; tras DNAT, el puerto original se filtra con
  `conntrack --ctorigdstport`. (engine/network/firewall-iptables/)
- **Driver `local`**: 20 MB × 5 archivos, comprimidos. (engine/logging/drivers/local/)

POR VERIFICAR:
- **`deploy.resources` fuera de Swarm**: la página de deploy no lo aclara.
- **AppArmor con `--privileged` y perfil explícito**: la doc dice que un privilegiado sin perfil explícito usa
  `unconfined`, pero en la sección de la plantilla propia (Engine 29.8+); no está claro para versiones anteriores.
- **Reglas de build checks**: descripciones tomadas del índice, no de la página de cada regla; `InvalidBaseImagePlatform`
  aparece en un ejemplo pero no en la tabla.
