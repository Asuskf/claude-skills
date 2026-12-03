<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-aurora-serverless`

**Aurora Serverless v2 (PostgreSQL)**

Revisar, cambiar o depurar una base Aurora Serverless v2 PostgreSQL en Terraform y su cliente desde Lambda (p. ej. Node con pg.Pool). Cubre versión del motor y fin de soporte, ACU y rango de capacidad, mínimo 0 con pausa y reanudación, qué impide la pausa, secreto gestionado por RDS y su rotación, TLS y rds.force_ssl, IAM auth, RDS Proxy y Data API, backups, deletion protection, Multi-AZ, monitoreo y costos. Úsala cuando digan "toca Aurora", "la base no se pausa", "la primera consulta tarda", "timeout al conectar a Postgres", "la app falla tras la pausa", "rotó la contraseña y falla el login", "28P01", "¿ponemos RDS Proxy?", "¿Data API?", "max_connections", "rds.force_ssl", "qué versión de Aurora PostgreSQL", "esta versión menor ya no existe", "cuánto cuesta Aurora", "seconds_until_auto_pause", "serverlessv2_scaling_configuration", o al revisar un diff de un aws_rds_cluster.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 25 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- (ver la `description` en `SKILL.md`)

Para forzarla:

```text
/aws:aws-aurora-serverless <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Qué no se prueba en un emulador |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de Aurora Serverless v2 PostgreSQL, con detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-aurora-serverless.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
