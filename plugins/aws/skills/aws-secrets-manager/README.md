<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-secrets-manager`

**Secrets Manager**

Especialista en AWS Secrets Manager y en Parameter Store para valores no secretos. Úsala al crear, nombrar, etiquetar, rotar, leer o borrar un secreto (aws_secretsmanager_*, claves de API compartidas entre servicios, el rds! de Aurora o RDS), al decidir si un valor va en Secrets Manager o en Parameter Store, al diseñar una jerarquía de nombres por entorno y componente (interno / público) o al revisar quién lee qué secreto.

Roles, políticas y CMK van en aws-iam-kms-secrets.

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

- "agrega un secreto"
- "dónde guardo esta clave"
- "esto es público o secreto"
- "Parameter Store o Secrets Manager"
- "nombre del secreto"
- "etiquetas obligatorias del secreto"
- "config.json del frontend"
- "rota la clave de API"
- "AWSPREVIOUS"
- "rds!cluster"
- "la extensión de secretos devuelve 400"
- "SECRETS_MANAGER_TTL"
- "secret_string_wo"
- "secreto pendiente de borrado"
- "SecretsManager.1"
- "cuánto cuesta un secreto"

Para forzarla:

```text
/aws:aws-secrets-manager agrega un secreto
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado: público / interno por componente, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Secrets Manager: detalle de cada práctica |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-secrets-manager.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
