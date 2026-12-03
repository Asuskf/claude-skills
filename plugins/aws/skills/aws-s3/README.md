<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-s3`

**aws-s3: buckets de Amazon S3**

Especialista en Amazon S3. Úsala al revisar, crear o cambiar buckets (web servido por CloudFront, informes con datos personales, base de conocimiento, builds, artefactos de CI, el bucket del trail); al decidir cifrado SSE-KMS o SSE-S3, Bucket Keys, Block Public Access, Object Ownership, políticas de bucket (TLS, OAC, CloudTrail), versionado, lifecycle, Object Lock, URLs prefirmadas y logs; y al estimar el costo de S3 o del egreso a internet. Frases que la disparan "revisa los buckets", "agrega un bucket", "el PDF del informe no descarga", "AccessDenied en S3", "cifrado del bucket", "política de bucket", "exigir HTTPS en S3", "lifecycle de versiones", "el bucket de artefactos crece", "latest.zip", "Object Lock del trail", "URL prefirmada", "server access logs", "costo de S3", "egreso de S3", "data transfer out", "S3.5 de Security Hub".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 27 | 2026-11-28 |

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
/aws:aws-s3 <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de S3 en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-s3.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
