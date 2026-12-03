<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-deteccion`

**aws-deteccion: CloudTrail, GuardDuty y Security Hub CSPM**

Revisar, cambiar o auditar la detección de una cuenta AWS en Terraform - CloudTrail multirregión y su bucket, GuardDuty con sus planes (S3, RDS, Lambda) y Security Hub CSPM con FSBP, que necesita AWS Config. Úsala al tocar el trail, su bucket o su CMK, al declarar planes de GuardDuty por entorno, al llevar hallazgos a EventBridge y SNS, al encender Security Hub o Config, al decidir qué controles FSBP se aceptan o se desactivan, o al estimar el costo de detección. Frases que la disparan - "endurecer la detección", "cifra el trail con KMS", "activa RDS Protection", "apaga GuardDuty en dev", "manda los hallazgos de GuardDuty por correo", "no llegan las alertas de GuardDuty", "por qué Security Hub no da hallazgos", "Config.1 en FAILED", "CloudTrail.5", "falla CloudTrail.2", "data events de S3", "cuánto cuesta GuardDuty", "cuánto cuesta Security Hub", "FSBP".

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 35 | 2026-11-28 |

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
/aws:aws-deteccion <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Probar sin AWS |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de detección en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-deteccion.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
