<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `terraform:terraform-core`

**Terraform 1.17 (lenguaje y CLI)**

Especialista en el lenguaje y la CLI de Terraform 1.17 (docs de HashiCorp). Úsala al escribir o revisar HCL (variables, outputs, count/for_each, lifecycle, depends_on, dynamic, funciones), al diseñar módulos y pasarles proveedores, al renombrar sin recrear (moved, removed, import), al decidir qué queda en el estado (sensitive, ephemeral, write-only), al agregar validation, precondition, check o terraform test con mock_provider, y al tocar el wrapper o el CI que corre Terraform (init, lock file, plan -out, -detailed-exitcode, -input=false, TF_*). Frases "agrega una validación", "si enable_x exige otra variable", "precondición", "check block", "test de Terraform", "tftest", "mock_provider", "count o for_each", "renombrar sin recrear", "soltar un recurso del estado", "el secreto queda en el estado", "nullable", "prevent_destroy", "configuration_aliases", "const = true", "plan guardado", "-target", "se colgó el plan", "sube Terraform". El proveedor AWS va en terraform-aws.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`terraform`](../../README.md) | 97 | 2026-11-21 |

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
/terraform:terraform-core <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas (las que más pesan), Antipatrones y errores frecuentes, Checklist de revisión, Contra un emulador local |
| [`references/cli.md`](references/cli.md) | CLI y automatización (Terraform 1.17) |
| [`references/estado.md`](references/estado.md) | Estado y refactor (Terraform 1.17) |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes de terraform-core |
| [`references/lenguaje.md`](references/lenguaje.md) | Lenguaje de Terraform (v1.17) |
| [`references/modulos-proveedores.md`](references/modulos-proveedores.md) | Módulos y proveedores (Terraform 1.17) |
| [`references/validacion-tests.md`](references/validacion-tests.md) | Validación y tests en Terraform (v1.17) |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/terraform-core.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
