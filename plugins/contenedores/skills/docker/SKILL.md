---
name: docker
description: Especialista en Docker - Dockerfile, build con BuildKit y Buildx, Compose, la CLI y el daemon. Cárgala antes de escribir o revisar un Dockerfile o un compose.yaml, aunque sea corto. Úsala para escribir y revisar Dockerfiles (multi-stage, caché, usuario no root, CMD y ENTRYPOINT), acelerar o achicar un build, pasar secretos al build sin filtrarlos, construir multi-plataforma, SBOM y provenance, operar contenedores, escribir compose.yaml, limpiar disco y endurecer el host. Se dispara con "Dockerfile", "docker build", "buildx", "BuildKit", "multi-stage", "la imagen pesa mucho", "el build no usa la caché", "--mount=type=secret", "arm64 y amd64", "docker run", "docker compose", "compose.yaml", "depends_on", "healthcheck", "docker compose watch", "el puerto queda abierto aunque tengo ufw", "daemon.json", "rootless", "docker system prune", "no space left on device", "los logs llenan el disco", "SecretsUsedInArgOrEnv". ECR y CodeBuild van en las skills `aws`; GitHub Actions en `github`.
---

# Docker

Lo esencial está aquí. Detalle y la fuente de cada dato en `references/practicas.md`; páginas leídas en
`references/fuentes.md` (2026-12-03). Las fuentes se citan con la ruta tras `https://docs.docker.com/`. Lo que la doc
no aclara o contradice está marcado **POR VERIFICAR** en practicas §13.

Cuándo leer `practicas.md`: instrucciones de Dockerfile y sus flags (§1); build checks (§2); buenas prácticas de
imagen (§3); caché y backends (§4); secretos de build, multi-plataforma, SBOM/provenance y Bake (§5); `docker run`
(§6); limpieza (§7); Compose (§8); daemon y seguridad del host (§9); firewall (§10); logs (§11); contextos y API (§12).

Skills vecinas: ECR y CodeBuild están en **`aws`** (`aws-bedrock-agentcore`, `aws-codebuild`); workflows de GitHub
Actions y Dependabot en **`github`**.

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/docker.md`, léelo antes de aplicar esta skill: ahí están cómo
lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

## Cómo trabajar un Dockerfile

1. `# syntax=docker/dockerfile:1` en la primera línea; con `# check=error=true`, fijar la versión (`:1.N`) para que
   un check nuevo no rompa el build (§1.1).
2. **Multi-stage**: una etapa compila, la final solo lleva el artefacto (§3).
3. **Orden por cambio**: manifiestos de dependencias, instalar, después el código; `.dockerignore` (§4).
4. **Usuario no root** con UID fijo, `WORKDIR` absoluto, `CMD`/`ENTRYPOINT` en forma JSON (§1.2, §1.3).
5. **Validar** con `docker build --check .` y mirar `docker image history --no-trunc` antes de publicar (§2, §6.5).

## Reglas que más fallan

1. **Ningún secreto en `ARG`, `ENV` ni `COPY`**: quedan en la imagen, en `docker history` o en la provenance `max`.
   `--secret` + `RUN --mount=type=secret`. (fuente: `build/building/secrets/`, `reference/dockerfile/#arg`)
2. **`ENTRYPOINT` en forma shell no recibe SIGTERM**: no es PID 1 y `docker stop` termina en SIGKILL. Forma exec, o
   `exec` en el script; `--init` si el proceso no maneja señales. (fuente: `reference/dockerfile/#entrypoint`,
   `reference/cli/docker/container/run/#init`)
3. **`apt-get update` en su propio RUN** deja una caché vieja: `update && install -y --no-install-recommends` y borrar
   las listas en el mismo paso. (fuente: `build/building/best-practices/`)
4. **Una capa que cambia invalida todas las siguientes**: copiar todo el código antes de instalar dependencias hace que
   cada cambio reinstale todo. (fuente: `build/cache/optimize/`)
5. **La caché local no viaja a CI**: `--cache-to`/`--cache-from` (registry o gha, `mode=max`). Los cache mounts no se
   exportan. (fuente: `build/cache/backends/`, `reference/dockerfile/#run---mounttypecache`)
6. **`-p 8080:80` publica en todas las interfaces (0.0.0.0 y [::]) y ufw no lo frena**: Docker enruta en `nat` antes
   de INPUT. Publicar en `127.0.0.1` o la IP interna; antes de Engine 28.0.0 lo publicado en localhost era alcanzable
   desde el mismo segmento L2. La opción `ip` de daemon.json solo cubre el bridge por defecto; para las redes de
   Compose, `default-network-opts` (solo redes nuevas).
   (fuente: `engine/network/port-publishing/`, `engine/network/packet-filtering-firewalls/`)
7. **`depends_on` corto no espera a que el otro esté listo**: forma larga con `condition: service_healthy` y un
   `healthcheck`. (fuente: `reference/compose-file/workload-spec/#depends_on`)
8. **json-file no rota los logs** por defecto: driver `local`, o `max-size`/`max-file` (como strings). (fuente:
   `engine/logging/configure/`)
9. **`--privileged` apaga seccomp y AppArmor** y da todos los dispositivos: `--cap-add` puntual. (fuente:
   `reference/cli/docker/container/run/#privileged`)
10. **El grupo `docker` da privilegios de root** en el host; montar `docker.sock` en un contenedor da control del
    daemon. Remoto, solo por SSH o TLS mutuo. (fuente: `engine/install/linux-postinstall/`,
    `reference/cli/docker/container/run/#volume`, `engine/security/protect-access/`)
11. **`-v /ruta:/ctr` crea la ruta del host si no existe**: un typo monta un directorio vacío. Revisar la ruta;
    en Compose, `create_host_path: false` lo evita. (fuente: `reference/cli/docker/container/run/#volume`,
    `reference/compose-file/container-spec/#volumes`)
12. **`docker build --no-cache` no trae una base nueva**: eso es `--pull`. (fuente: `build/building/best-practices/`)

## Elegir la herramienta

| Necesitas | Usa | Ojo |
|---|---|---|
| Credencial en el build | `--secret id=x,src=...` + `RUN --mount=type=secret,id=x` | `env=VAR` desde Dockerfile 1.10 |
| Repo privado por SSH | `--ssh default` + `RUN --mount=type=ssh` | |
| Caché de npm, pip, Go, apt | `RUN --mount=type=cache,target=...` | No se exporta; el build no debe depender de ella |
| Código solo para compilar | `RUN --mount=type=bind` | COPY lo mete en la caché y en la capa |
| Caché compartida en CI | `--cache-from` y `--cache-to type=registry,ref=...,mode=max` | Caché por rama: un `ref` por rama |
| Imagen para amd64 y arm64 | `--platform linux/amd64,linux/arm64` | containerd image store (por defecto desde Engine 29.0 solo en instalaciones nuevas) o builder `docker-container` con `--push`; cross-compilar antes que QEMU |
| SBOM y provenance | `--sbom=true --provenance=mode=max` | `max` expone los ARG |
| Varios targets a la vez | `docker buildx bake` | HCL, JSON o un compose |
| Ver el compose final | `docker compose config` | `-q` solo valida |
| Recarga en desarrollo | `develop.watch` + `docker compose watch` | `sync`, `rebuild`, `sync+restart` |
| Tareas que terminan (migración, backup) | `jobs` en Compose | Experimental; activar la extensión |
| Daemon sin root | Rootless | `uidmap` y 65.536 subUID/subGID |

## Valores por defecto que importan

| Qué | Valor | Fuente |
|---|---|---|
| Tag sin especificar | `latest` | `reference/dockerfile/#from` |
| Política de reinicio | `no` | `reference/cli/docker/container/run/#restart` |
| Señal y espera de `docker stop` | STOPSIGNAL o SIGTERM; SIGKILL a los 10 s (30 s en Windows) | `reference/cli/docker/container/stop/` |
| HEALTHCHECK | 30 s intervalo, 30 s timeout, 3 reintentos | `reference/dockerfile/#healthcheck` |
| Driver de logs | json-file, sin rotación | `engine/logging/configure/` |
| IP de publicación | 0.0.0.0 y [::] | `engine/network/port-publishing/` |
| Modo de caché exportada | `min` | `build/cache/backends/` |
| Provenance | `mode=min`, adjunta al hacer push | `reference/cli/docker/buildx/build/` |
| `pull_policy` en Compose | `missing` si el servicio no tiene `build` | `reference/compose-file/container-spec/#pull_policy` |
| Seccomp | Perfil por defecto, ~44 syscalls bloqueadas | `engine/security/seccomp/` |
| API del Engine | 1.57 actual, 1.40 mínima | `reference/api/engine/` |

## Antipatrones

| No hagas | Haz en su lugar |
|---|---|
| `ARG TOKEN` o `ENV PASSWORD=...` | `--secret` y `RUN --mount=type=secret` |
| `COPY . .` antes de instalar dependencias | Copiar manifiestos, instalar, luego el código |
| `FROM imagen` sin tag ni digest | Tag fijo y, si debe ser reproducible, `@sha256:` con Dependabot |
| `CMD npm start` en forma shell | `CMD ["npm", "start"]`; además `--init` si el proceso no maneja señales |
| `ADD https://...` sin checksum | `ADD --checksum=sha256:...` o RUN con curl y verificación |
| Contenedor como root | `USER` con UID fijo; `--read-only` con `--tmpfs` |
| `-p 5432:5432` en un servidor | `-p 127.0.0.1:5432:5432` o red interna |
| `--privileged` para "que funcione" | La capability o el dispositivo concreto |
| `sleep 10` esperando a la base | `depends_on` con `service_healthy` |
| Secretos en `environment` del compose | `secrets:` montados en `/run/secrets/` |
| `docker system prune -a --volumes` sin mirar | `docker system df -v` primero; filtros `until`/`label` |
| Exponer el daemon en 2375 | SSH o TLS mutuo en 2376 |
| Desactivar seccomp o editar las reglas iptables de Docker | Mantener el perfil por defecto; publicar en la IP correcta |

## Checklist de revisión

- [ ] `# syntax` fijada; `docker build --check` sin avisos (o saltados con motivo).
- [ ] Multi-stage; la imagen final sin compiladores ni código fuente; `.dockerignore` presente.
- [ ] Base con tag fijo (y digest si debe ser reproducible) y un proceso que la actualice.
- [ ] Sin secretos en ARG, ENV, COPY ni capas: revisado con `docker image history --no-trunc`.
- [ ] `apt-get update` e `install` en el mismo RUN, con limpieza; dependencias antes que el código.
- [ ] `USER` no root con UID fijo; `WORKDIR` absoluto; `CMD`/`ENTRYPOINT` en JSON; señales probadas con `docker stop`.
- [ ] `HEALTHCHECK` o `healthcheck` donde otro servicio depende de este.
- [ ] Puertos publicados solo en la interfaz necesaria; sin `--privileged` ni `docker.sock` montado sin motivo.
- [ ] Compose: `depends_on` con condition, secretos en `secrets:`, `docker compose config` revisado.
- [ ] Host: logs con rotación, daemon sin TCP abierto, grupo `docker` solo con personas de confianza.
- [ ] CI: caché exportada, multi-plataforma si hace falta, SBOM/provenance según la política del equipo.
