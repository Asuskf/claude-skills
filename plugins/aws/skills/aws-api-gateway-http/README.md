<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-api-gateway-http`

**API Gateway HTTP API**

Especialista en Amazon API Gateway HTTP API (apigatewayv2). Úsala al revisar, cambiar o depurar una HTTP API en Terraform (API, rutas, autorizador JWT de Cognito u otro OIDC, autorizador Lambda REQUEST que prueba el origen con una cabecera secreta, stage $default, throttling, logs de acceso, permisos de Lambda) o el origen /api/* de CloudFront delante de ella.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 30 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa la API"
- "agrega una ruta"
- "el JWT da 401"
- "401 sin invocar la Lambda"
- "403 en una ruta protegida"
- "Internal Server Error en la API"
- "el autorizador no se ejecuta"
- "isAuthorized"
- "caché del autorizador"
- "throttling de API Gateway"
- "429 Too Many Requests"
- "logs de acceso"
- "CORS"
- "deshabilitar el endpoint execute-api"
- "dominio propio para la API"
- "HTTP API o REST API"
- "cuotas de API Gateway"
- "timeout de 30 s"
- "payload 2.0"
- "claims en requestContext"
- "ID token o access token"
- "authorization_scopes"
- "APIGateway.8"

Para forzarla:

```text
/aws:aws-api-gateway-http revisa la API
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Patrón típico detrás de CloudFront, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Probar en AWS |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de API Gateway HTTP API, en detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-api-gateway-http.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
