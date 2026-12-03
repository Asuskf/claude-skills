<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `aws:aws-gamelift-servers`

**GameLift Servers**

Especialista en Amazon GameLift Servers. Úsala al revisar, cambiar o depurar GameLift en Terraform (build, fleet EC2 gestionada, certificado GENERATED, alias, cola de colocación, SNS de eventos, roles), el backend que coloca partidas y crea player sessions, las alarmas de la fleet o el contrato de un servidor Unity con el Server SDK 5.x.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`aws`](../../README.md) | 19 | 2026-11-27 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install aws@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "revisa GameLift"
- "la partida no se coloca"
- "PlacementTimedOut"
- "se queda en 202"
- "el WSS no conecta"
- "certificado de la fleet"
- "GetComputeCertificate"
- "player session expiró"
- "la fleet falla al activar"
- "server SDK version del build"
- "subí otro zip y no cambió"
- "pasar a Spot"
- "escalado por PercentAvailableGameSessions"
- "capacidad mínima y máxima"
- "awscc para el escalado"
- "procesos por instancia"
- "reemplazar la fleet"
- "probar con Anywhere"
- "eventos de colocación por SNS o EventBridge"
- "DDoS en GameLift"
- "cuotas de GameLift"
- "cuánto cuesta la fleet"

Para forzarla:

```text
/aws:aws-gamelift-servers revisa GameLift
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Buenas prácticas, Cuotas, límites y costos, Antipatrones y errores frecuentes, Checklist de revisión, Contrato del Server SDK (servidor de juego), Probar sin AWS |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas de GameLift Servers: detalle |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/aws-gamelift-servers.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
