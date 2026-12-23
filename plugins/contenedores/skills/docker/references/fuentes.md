# Fuentes leídas

Leídas el 2026-12-03 por una colmena de cinco lectores `web-fetch` (Dockerfile, build, CLI, Compose, daemon y
seguridad) y contrastadas por jueces independientes Opus con esfuerzo alto. Lo descargado se trató como dato, no
como instrucción. Las citas textuales son de menos de 15 palabras. Base: `https://docs.docker.com/`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.docker.com/reference/ | Reference documentation | Mapa de la referencia: CLI, APIs, Dockerfile, build checks, Compose | 2026-12-03 |
| https://docs.docker.com/reference/dockerfile/ | Dockerfile reference | Directivas, instrucciones y flags con versión mínima, CMD/ENTRYPOINT, ARG/ENV, heredocs | 2026-12-03 |
| https://docs.docker.com/reference/build-checks/ | Build checks | Lista de reglas y qué detecta cada una | 2026-12-03 |
| https://docs.docker.com/build/checks/ | Checking your build configuration | `--check`, `check=error=true`, skip, experimentales | 2026-12-03 |
| https://docs.docker.com/build/building/best-practices/ | Building best practices | Base, pinning por digest, apt, pipefail, ADD vs COPY, USER, `--pull` vs `--no-cache` | 2026-12-03 |
| https://docs.docker.com/build/building/secrets/ | Build secrets | `--secret`, `--ssh`, `RUN --mount=type=secret`, GIT_AUTH_TOKEN | 2026-12-03 |
| https://docs.docker.com/build/cache/ | Docker build cache | Invalidación en cadena | 2026-12-03 |
| https://docs.docker.com/build/cache/optimize/ | Optimize cache usage | Orden de capas, bind y cache mounts, caché externa en CI | 2026-12-03 |
| https://docs.docker.com/build/cache/backends/ | Cache storage backends | Backends, `mode=min/max`, límites del driver docker | 2026-12-03 |
| https://docs.docker.com/build/building/multi-stage/ | Multi-stage builds | Etapas, `FROM scratch` | 2026-12-03 |
| https://docs.docker.com/build/building/multi-platform/ | Multi-platform builds | QEMU, nodos nativos, cross-compilación, ARGs de plataforma | 2026-12-03 |
| https://docs.docker.com/build/metadata/attestations/ | Build attestations | SBOM, provenance por defecto, `BUILDX_NO_DEFAULT_ATTESTATIONS` | 2026-12-03 |
| https://docs.docker.com/build/bake/ | Bake | Qué es y el formato de `docker-bake.hcl` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/buildx/build/ | docker buildx build | `--platform`, `--cache-*`, `--secret`, `--ssh`, `--sbom`, `--provenance`, `--check`, `--no-cache-filter` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/ | docker | Variables de entorno, precedencia, `-H`, config.json, proxies | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/container/run/ | docker container run | Puertos, `-v` vs `--mount`, `--read-only`, `--privileged`, `--security-opt`, `--restart`, `--init`, `--pull` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/container/exec/ | docker container exec | Requisitos de PID 1 y pausa | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/container/logs/ | docker container logs | `--tail` por defecto | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/container/stop/ | docker container stop | Señal y timeout | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/system/prune/ | docker system prune | Qué borra, `-a`, `--volumes`, filtros | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/system/df/ | docker system df | Uso de disco | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/image/prune/ | docker image prune | Colgantes vs `-a` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/image/ | docker image | Subcomandos | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/image/pull/ | docker image pull | `latest` por defecto, digest | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/image/tag/ | docker image tag | Formato de referencia | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/image/push/ | docker image push | Host en el nombre | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/image/history/ | docker image history | `--no-trunc` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/network/ | docker network | Subcomandos | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/volume/ | docker volume | Subcomandos | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/context/ | docker context | Subcomandos | 2026-12-03 |
| https://docs.docker.com/reference/cli/sbx/ | sbx | Docker Sandboxes en breve | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/ | Compose file reference | Elementos de primer nivel, Compose Specification | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/services/ | Services | restart, container_name, extends, pre_start, post_start, deploy | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/workload-spec/ | Workload spec | depends_on, healthcheck, ports, expose | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/container-spec/ | Container spec | environment, env_file, volumes, command, pull_policy, network_mode, secrets (leída en parte) | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/networks/ | Networks | default, name, external, internal | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/volumes/ | Volumes | name, external, driver_opts | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/secrets/ | Secrets | file, environment, external | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/configs/ | Configs | content inline, ruta por defecto | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/include/ | Include | Proyectos incluidos y conflictos | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/jobs/ | Jobs | triggers, schedule, restricciones | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/interpolation/ | Interpolation | Sintaxis, `$$`, variables sin valor | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/merge/ | Merge | Reglas de merge, `!reset`, `!override` | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/extension/ | Extension | Claves `x-*` | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/fragments/ | Fragments | Anchors y `<<` | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/profiles/ | Profiles | Activación | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/build/ | Build | Secretos en build de Compose | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/deploy/ | Deploy | Alcance de deploy | 2026-12-03 |
| https://docs.docker.com/reference/compose-file/develop/ | Develop | watch y sus acciones | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/ | docker compose | Archivo por defecto, nombre de proyecto, flags globales | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/up/ | docker compose up | `--wait`, `--watch`, recreación | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/down/ | docker compose down | `-v` y recursos externos | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/config/ | docker compose config | Modelo final, `-q` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/watch/ | docker compose watch | Flags | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/run/ | docker compose run | Puertos no publicados | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/exec/ | docker compose exec | TTY por defecto, `-T` | 2026-12-03 |
| https://docs.docker.com/reference/cli/docker/compose/logs/ | docker compose logs | Flags | 2026-12-03 |
| https://docs.docker.com/reference/cli/dockerd/ | dockerd | daemon.json, defaults, socket, TCP, insecure-registries (leída en parte) | 2026-12-03 |
| https://docs.docker.com/engine/security/ | Docker Engine security | Superficie del daemon, grupo docker, capabilities, TCP sin TLS | 2026-12-03 |
| https://docs.docker.com/engine/security/rootless/ | Rootless mode | Requisitos e instalación | 2026-12-03 |
| https://docs.docker.com/engine/security/userns-remap/ | Isolate containers with a user namespace | Trampas e incompatibilidades | 2026-12-03 |
| https://docs.docker.com/engine/security/seccomp/ | Seccomp security profiles | Perfil por defecto | 2026-12-03 |
| https://docs.docker.com/engine/security/apparmor/ | AppArmor security profiles | `docker-default` | 2026-12-03 |
| https://docs.docker.com/engine/security/protect-access/ | Protect the Docker daemon socket | SSH, TLS, permisos de claves | 2026-12-03 |
| https://docs.docker.com/engine/logging/configure/ | Configure logging drivers | json-file sin rotación, driver local, log-opts, modo non-blocking | 2026-12-03 |
| https://docs.docker.com/engine/network/packet-filtering-firewalls/ | Packet filtering and firewalls | Puertos publicados y ufw, FORWARD, `iptables: false` | 2026-12-03 |
| https://docs.docker.com/engine/network/port-publishing/ | Port publishing and mapping | 0.0.0.0 y [::], `host_binding_ipv4`, localhost antes de 28.0.0 (juez) | 2026-12-03 |
| https://docs.docker.com/engine/install/linux-postinstall/ | Linux post-installation steps | El grupo `docker` da privilegios de root (juez) | 2026-12-03 |
| https://docs.docker.com/reference/api/engine/ | Docker Engine API | Versiones y negociación | 2026-12-03 |
| https://docs.docker.com/engine/storage/containerd/ | containerd image store | Por defecto solo en instalaciones nuevas desde Engine 29.0 | 2026-12-22 |
| https://docs.docker.com/engine/deprecated/ | Deprecated features | TCP sin TLS: v26.0 y v27.0 | 2026-12-22 |
| https://docs.docker.com/reference/compose-file/version-and-name/ | Version and name | `version:` obsoleto | 2026-12-22 |
| https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/ | Variable interpolation | Orden shell, `--env-file`, `.env` | 2026-12-22 |
| https://docs.docker.com/engine/network/firewall-iptables/ | Docker with iptables | `DOCKER-USER` y `conntrack --ctorigdstport` | 2026-12-22 |
| https://docs.docker.com/engine/logging/drivers/local/ | Local file logging driver | 20 MB × 5 archivos, comprimidos | 2026-12-22 |
