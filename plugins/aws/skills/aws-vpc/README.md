<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-vpc`

**Amazon VPC**

Especialista en redes de AWS (Amazon VPC y PrivateLink) para cargas serverless. Úsala al revisar o cambiar un módulo de red (VPC de 2 AZ, subredes, rutas, internet gateway, NAT opcional, endpoints gateway de S3 y DynamoDB, endpoints de interfaz como Secrets Manager, security groups de Lambda, base de datos y endpoints), el vpc_config de una Lambda o el subnet group de Aurora, y al decidir si una salida nueva (Cognito con dominio, embed token de Power BI, gateway hacia Aurora) pide NAT o endpoint.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 41 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa la red"
- "la Lambda da timeout en la VPC"
- "hace falta NAT"
- "cuánto cuesta la NAT"
- "NAT regional"
- "agrega un endpoint"
- "endpoint de interfaz o gateway"
- "política del endpoint"
- "la Lambda no llega a Secrets Manager"
- "Cognito desde la VPC"
- "salida a internet de la Lambda"
- "security group de Aurora"
- "cierra el egreso"
- "abre el puerto"
- "Flow Logs"
- "Block Public Access de VPC"
- "EC2.2"
- "EC2.6"
- "NACL"
- "la Lambda quedó Inactive"
- "ENI de Lambda"

Para forzarla:

```text
/aws:aws-vpc revisa la red
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón recomendado, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de VPC en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-vpc.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
