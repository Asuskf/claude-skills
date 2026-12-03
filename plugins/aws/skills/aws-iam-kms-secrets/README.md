<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-iam-kms-secrets`

**IAM y KMS**

Especialista en IAM y AWS KMS - roles de servicio, trust policies, mínimo privilegio, Access Analyzer, CMK separadas por dominio (datos y secretos), políticas de clave, kms:ViaService y encryption context, rotación, borrado y costo de KMS. Úsala al revisar o cambiar cualquier aws_iam_role, aws_iam_policy_document, aws_kms_key, el ARN de clave que recibe un módulo de Terraform o los permisos con que un rol lee un secreto.

Nombrar, rotar o leer un secreto va en aws-secrets-manager.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 33 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa los permisos"
- "AccessDenied"
- "KMSAccessDeniedException"
- "mínimo privilegio"
- "trust policy"
- "confused deputy"
- "aws:SourceArn"
- "PassRole"
- "kms:ViaService"
- "EncryptionContext:SecretARN"
- "política de clave"
- "la CMK no tiene política"
- "una clave o varias"
- "CMK de datos o de secretos"
- "rotación de la clave"
- "programar el borrado de la clave"
- "cuánto cuesta KMS"
- "Access Analyzer"
- "validate-policy"
- "la alarma no llega al SNS cifrado"
- "alias/aws/sns"

Para forzarla:

```text
/aws:aws-iam-kms-secrets revisa los permisos
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas en detalle: IAM, KMS y Secrets Manager |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-iam-kms-secrets.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
