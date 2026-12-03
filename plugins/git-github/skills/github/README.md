<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `git-github:github`

**GitHub**

Especialista en GitHub para repos de infraestructura y sus repos vecinos. Úsala antes del primer push y al configurar o revisar el repo en GitHub - rama por defecto, squash, rulesets, checks obligatorios, CODEOWNERS, firma de commits, plantilla de PR, entornos con revisores, seguridad de GitHub Actions (permissions, acciones por SHA, pull_request_target), OIDC hacia AWS (trust policy, sub inmutable), Dependabot, dependency review, secret scanning, push protection, CodeQL o SARIF, SECURITY.md y plan de GitHub. Frases - "sube el repo a GitHub", "master o main", "protege main", "crea el ruleset", "exige el check de CodeBuild", "quién puede empujar al repo", "CODEOWNERS", "firma los commits", "workflow de Actions", "OIDC con AWS", "Not authorized to perform sts:AssumeRoleWithWebIdentity", "aprobación para prod en repo privado", "dependabot.yml", "push protection", "CodeQL", "SARIF de trivy", "SECURITY.md", "qué plan de GitHub". CodeBuild va en aws-codebuild.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`git-github`](../../README.md) | 79 | 2026-11-21 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install git-github@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- (ver la `description` en `SKILL.md`)

Para forzarla:

```text
/git-github:github <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Antes de decidir, Buenas prácticas (resumen; detalle y fuente en references/), Cuotas, límites y costos que importan aquí, Antipatrones, Checklist de revisión, Pruebas sin publicar |
| [`references/actions.md`](references/actions.md) | Área B: seguridad de GitHub Actions y OIDC hacia AWS |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes de la skill github |
| [`references/practicas.md`](references/practicas.md) | Prácticas de GitHub: índice |
| [`references/repos-pr.md`](references/repos-pr.md) | GitHub: repos, PR y reglas (área A) |
| [`references/seguridad-codigo.md`](references/seguridad-codigo.md) | GitHub: seguridad del código (área C) |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/github.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
