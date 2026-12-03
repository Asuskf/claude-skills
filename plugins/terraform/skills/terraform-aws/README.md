<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `terraform:terraform-aws`

**Proveedor AWS 6.x de Terraform**

Especialista en el proveedor AWS 6.x de Terraform (y en cuándo sumar awscc). Úsala al crear un entorno real con su backend S3 (use_lockfile, KMS), al tocar los bloques provider del root (un proveedor por componente con default_tags, alias us-east-1 de WAF y ACM, allowed_account_ids, assume_role, endpoint de un emulador local), al subir la versión del proveedor o atender un aviso de deprecación, al usar region por recurso, al pasar secretos de AWS sin estado (ephemeral, *_wo), al decidir awscc o CLI para lo que aws no expone y al sumar tflint-ruleset-aws o un escáner al CI. Frases "crea el entorno dev", "configura el backend", "bloqueo del estado", "sube el proveedor", "aviso de deprecación", "allowed_account_ids", "assume_role", "default_tags", "etiqueta Componente", "region en el recurso", "quitar el alias us_east_1", "awscc", "tflint-ruleset-aws", "drift". El lenguaje y la CLI van en terraform-core.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`terraform`](../../README.md) | 22 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install terraform@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- (ver la `description` en `SKILL.md`)

Para forzarla:

```text
/terraform:terraform-aws <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas, Cuotas, límites y costos que importan aquí, Antipatrones y errores frecuentes, Checklist de revisión, Contra un emulador local |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: Terraform + proveedor AWS 6.x |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/terraform-aws.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
