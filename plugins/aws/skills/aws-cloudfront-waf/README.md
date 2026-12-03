<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-cloudfront-waf`

**CloudFront + WAF**

Revisa, diseña o cambia el borde de una app en AWS con Terraform - CloudFront con OAC hacia un bucket web (SPA y, si hay, un WebGL como Unity en una subruta), /api/* hacia una HTTP API con una cabecera secreta de origen, response headers policies (CSP, HSTS), WAFv2 con reglas gestionadas y límites por IP, ACM en us-east-1 y Route 53. Úsala para "revisa CloudFront", "el WAF bloquea", "403 del WAF", "rate limit", "límite de login por IP", "403 al recargar una ruta de la SPA", "comprimir el WebGL", "Content-Encoding br", "CSP de la SPA", "wasm-unsafe-eval", "HSTS en la API", "cabeceras de seguridad", "response headers policy", "logs del WAF", "logs de CloudFront", "modo Count", "falsos positivos", "cuerpo de más de 8 KB", "WCU", "proteger el origen de la API", "cabecera secreta de origen", "certificado del dominio", "TLSv1.2_2021", "price class", "Sudamérica", "plan de tarifa plana", "Bot Control", "cuánto cuesta el WAF" o antes de tocar el módulo del borde.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 44 | 2027-02-01 |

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
/aws:aws-cloudfront-waf <tu pedido>
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Arquitectura de referencia, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Qué no se prueba en un emulador |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de CloudFront + WAF, en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-cloudfront-waf.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
