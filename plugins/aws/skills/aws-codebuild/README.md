<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-codebuild`

**AWS CodeBuild**

Especialista en AWS CodeBuild. Úsala al crear o revisar un aws_codebuild_project, aws_codebuild_webhook, aws_codebuild_source_credential o aws_codebuild_fleet, un buildspec, el rol de un proyecto o la conexión CodeConnections; al sumar plan de Terraform por PR con rol por cuenta o apply con aprobación, un zip para Lambda armado en Linux, una imagen arm64 con push a ECR o un build pesado (p. ej. un servidor de juego).

OIDC y Actions van en la skill github.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 44 | 2026-12-22 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "el proyecto de PR falla"
- "el PR no muestra el check"
- "buildspec"
- "webhook de PR"
- "PR desde un fork"
- "/codebuild_run"
- "ACTOR_ACCOUNT_ID"
- "pull_request_build_policy"
- "la conexión quedó PENDING"
- "CodeBuild o GitHub Actions"
- "runner de GitHub Actions en CodeBuild"
- "modo privilegiado"
- "docker build arm64"
- "push a ECR desde CI"
- "caché de CodeBuild"
- "Lambda compute"
- "flota reservada"
- "secretos en el buildspec"
- "plan guardado en CI"
- "cuánto cuesta CodeBuild"

Para forzarla:

```text
/aws:aws-codebuild el proyecto de PR falla
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Casos de uso típicos, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Probar sin AWS |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: AWS CodeBuild |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-codebuild.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
