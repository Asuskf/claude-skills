<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-cognito`

**Amazon Cognito (user pools)**

Especialista en Amazon Cognito user pools. Úsala al revisar, cambiar o depurar un user pool en Terraform (atributo propio de tenant, grupos como roles, cliente web con PKCE, dominio), un autorizador JWT de API Gateway o los claims que lee un backend, y al planear la migración de un login propio a Cognito.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 7 | 2026-11-28 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa Cognito"
- "el usuario puede cambiar su tenant"
- "el atributo custom no llega en el token"
- "ID token o access token"
- "agrega un claim al access token"
- "pre token generation"
- "managed login"
- "Hosted UI"
- "PKCE"
- "refresh token"
- "MFA obligatorio"
- "MFA por correo"
- "passkeys"
- "threat protection"
- "plan Lite/Essentials/Plus"
- "no llegan los correos de Cognito"
- "migrar usuarios a Cognito"
- "user migration trigger"
- "multi-tenant"
- "cuotas de Cognito"
- "cuánto cuesta Cognito"

Para forzarla:

```text
/aws:aws-cognito revisa Cognito
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de Amazon Cognito (user pools), en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-cognito.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
