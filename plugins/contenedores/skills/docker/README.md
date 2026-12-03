<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `contenedores:docker`

**Docker**

Especialista en Docker - Dockerfile, build con BuildKit y Buildx, Compose, la CLI y el daemon. Cárgala antes de escribir o revisar un Dockerfile o un compose.yaml, aunque sea corto. Úsala para escribir y revisar Dockerfiles (multi-stage, caché, usuario no root, CMD y ENTRYPOINT), acelerar o achicar un build, pasar secretos al build sin filtrarlos, construir multi-plataforma, SBOM y provenance, operar contenedores, escribir compose.yaml, limpiar disco y endurecer el host.

ECR y CodeBuild van en las skills `aws`; GitHub Actions en `github`.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`contenedores`](../../README.md) | 69 | 2026-12-03 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install contenedores@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "Dockerfile"
- "docker build"
- "buildx"
- "BuildKit"
- "multi-stage"
- "la imagen pesa mucho"
- "el build no usa la caché"
- "--mount=type=secret"
- "arm64 y amd64"
- "docker run"
- "docker compose"
- "compose.yaml"
- "depends_on"
- "healthcheck"
- "docker compose watch"
- "el puerto queda abierto aunque tengo ufw"
- "daemon.json"
- "rootless"
- "docker system prune"
- "no space left on device"
- "los logs llenan el disco"
- "SecretsUsedInArgOrEnv"

Para forzarla:

```text
/contenedores:docker Dockerfile
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Cómo trabajar un Dockerfile, Reglas que más fallan, Elegir la herramienta, Valores por defecto que importan, Antipatrones, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Docker: prácticas con fuente |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/docker.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
