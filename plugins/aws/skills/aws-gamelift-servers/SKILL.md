---
name: aws-gamelift-servers
description: Especialista en Amazon GameLift Servers. Úsala al revisar, cambiar o depurar GameLift en Terraform (build, fleet EC2 gestionada, certificado GENERATED, alias, cola de colocación, SNS de eventos, roles), el backend que coloca partidas y crea player sessions, las alarmas de la fleet o el contrato de un servidor Unity con el Server SDK 5.x. Se dispara con frases como "revisa GameLift", "la partida no se coloca", "PlacementTimedOut", "se queda en 202", "el WSS no conecta", "certificado de la fleet", "GetComputeCertificate", "player session expiró", "la fleet falla al activar", "server SDK version del build", "subí otro zip y no cambió", "pasar a Spot", "escalado por PercentAvailableGameSessions", "capacidad mínima y máxima", "awscc para el escalado", "procesos por instancia", "reemplazar la fleet", "probar con Anywhere", "eventos de colocación por SNS o EventBridge", "DDoS en GameLift", "cuotas de GameLift", "cuánto cuesta la fleet".
---

# GameLift Servers

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-gamelift-servers.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Base de las URLs: `https://docs.aws.amazon.com/gameliftservers/latest/developerguide/` (abreviada `DG/`).

| Lee | Cuándo |
|---|---|
| `references/practicas.md` | Antes de cambiar la fleet, el build, la cola, el escalado o el SDK: detalle y porqué de cada práctica, por área (§1 fleet … §14 DDoS) |
| `references/fuentes.md` | Para citar o releer una página; trae fecha de lectura |
| Este archivo, "Contrato del Server SDK" | Al hablar con quien escribe el servidor de juego |

Skills vecinas: IAM y KMS de los roles y del SNS en `aws-iam-kms-secrets`; la alarma y el SNS de alertas en
`aws-observabilidad-costos`; la base de la app y el orden escritura/colocación en `aws-dynamodb`; el empaquetado de
la Lambda en `aws-lambda`; quién sube el zip del servidor en `aws-codebuild`; el proveedor y `awscc` en `terraform-aws`.

## Buenas prácticas

1. Integra el Server SDK 5.x completo: `InitSDK` → `ProcessReady` una sola vez → `ActivateGameSession` → `AcceptPlayerSession` / `RemovePlayerSession` → `ProcessEnding` + `Destroy`. Sin `ProcessEnding` la terminación cuenta como anormal. (fuente: DG/gamelift-sdk-server-api.html)
2. Declara en el build el `ServerSdkVersion` real (5.x). Si no coincide con las librerías, toda fleet creada con ese build falla; el valor por defecto es 4.0.2. (fuente: DG/reference-serversdk5-migration.html)
3. Cada versión del servidor es un build nuevo. Con un zip en S3, fija `object_version`; si no, subir otro zip a la misma clave no cambia nada. (fuente: DG/gamelift-build-cli-uploading-create-build.html)
4. Implementa `onHealthCheck` y responde en menos de 60 s; tras tres fallos o silencios seguidos GameLift puede cerrar el proceso y lanzar otro. (fuente: DG/gamelift-sdk-server-api.html)
5. Con certificado `GENERATED`, el cliente se conecta por **DNS**, nunca por IP; el servidor lee los `.pem` en la ruta de `GetComputeCertificate`. (fuente: DG/integration-server-sdk5-csharp-actions.html, DG/queue-events.html)
6. Build, certificado, rol de instancia, tipo de instancia y Spot/On-Demand no cambian en una fleet creada: hay que crear otra. (fuente: DG/fleets-creating.html)
7. Reemplaza las fleets cada 30 días (AMI al día); expiran al año y no vuelven a escalar. Migra con alias o cola, sin cortar partidas. (fuente: DG/security-best-practices.html)
8. Spot exige cola, varias fleets con tipos de instancia distintos y al menos una fleet On-Demand de respaldo. (fuente: DG/spot-tasks.html, DG/fleets-spot.html)
9. Maneja `onProcessTerminate` y `GetTerminationTime`: Spot avisa con dos minutos y puede no avisar. (fuente: DG/fleets-spot.html)
10. Protección `FullProtection` en fleets vivas; máximo de capacidad al menos el doble del pico previsto. (fuente: DG/gamelift_quickstart_customservers_checklist.html)
11. Sube los límites antes de escalar: por defecto mínimo 0 y máximo 1 instancia por ubicación. Escala por objetivo sobre `PercentAvailableGameSessions`; al inicio, unos 20 % libres. (fuente: DG/fleets-capacity-limits.html, DG/fleets-autoscaling-target.html)
12. Para alto volumen, eventos (SNS estándar o EventBridge) en vez de sondear; sondear `DescribeGameSessionPlacement` vale para bajo volumen. (fuente: DG/queues-creating.html, DG/queue-notification.html)
13. El tema SNS necesita política que deje publicar a `gamelift.amazonaws.com` con `aws:SourceArn` de la cola; si va cifrado, una CMK cuya política permita a GameLift `kms:GenerateDataKey` y `kms:Decrypt`. (fuente: DG/queue-notification.html)
14. Abre solo los puertos que usan los procesos; nunca 22 ni 3389. (fuente: DG/security-best-practices.html)
15. Rol de instancia con permisos mínimos; en SDK 5.x el servidor pide credenciales con `GetFleetRoleCredentials` y las renueva al expirar. (fuente: DG/gamelift-sdk-server-resources.html)
16. El ID de jugador debe ser único y no personal (UUID; el `sub` de Cognito sirve). (fuente: DG/player-sessions-player-identifiers.html)
17. Prueba la integración con una fleet Anywhere antes de subir builds a una fleet gestionada. (fuente: DG/integration-testing.html; Games Lens GAMEPERF03-BP01)
18. Logs del servidor centralizados (CloudWatch); trata la instancia como efímera. (fuente: Games Lens GAMEPERF06-BP01)

## Cuotas, límites y costos

| Qué | Valor | Fuente |
|---|---|---|
| Player session reservada sin conectar | 60 s (ajustable) | general/latest/gr/gamelift.html |
| Player sessions por game session | 200, no ajustable | ídem |
| Procesos por instancia (SDK ≥ 3) | 50, no ajustable | ídem |
| Fleets EC2 gestionadas por región | 20 (ajustable) | ídem |
| Destinos por cola / colas por región | 10 / 100 (ajustables) | ídem |
| `NewGameSessionsPerCreator` / `PolicyPeriodInMinutes` máx. | 10 / 60 | ídem |
| Capacidad total de builds / builds por región | 100 GB, no ajustable / 1 000 | ídem |
| Disco EBS por instancia de fleet EC2 | 50 GB (ajustable) | ídem |
| `StartGameSessionPlacement` / `DescribeGameSessionPlacement` | 75 TPS por cuenta (la segunda con throttling por recurso) | DG/api-limits-common.html |
| `CreatePlayerSession` | 200 TPS por cuenta | ídem |
| Timeout de cola por defecto | 600 s | DG/queues-creating.html |
| Activación de sesión por defecto | 300 s | DG/fleets-creating.html |
| `c6i.large` Linux On-Demand, us-east-1 | 0,109 USD/h (Price List API, publicación 2026-11-10) | pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonGameLift/current/us-east-1/index.json |
| `c7g.large` (Graviton) Linux On-Demand, us-east-1 | 0,094 USD/h (misma fuente) | ídem |
| `c6i.large` Spot | variable, no publicado como cifra fija: **POR VERIFICAR** en la consola | DG/fleets-spot.html |
| Spot | ahorro "hasta 70-90 %"; aviso de 2 min; mezcla recomendada 50-85 % Spot | DG/fleets-spot.html, DG/gamelift-pricing-cost-optimization.html |
| Red | gratis en instancias de generación 6 en adelante | DG/gamelift-intro-pricing.html |

## Antipatrones y errores frecuentes

| No hagas | Haz en su lugar |
|---|---|
| Abrir el WSS contra `IpAddress` en una fleet con TLS | Usar `DnsName` de la player session; el certificado es del DNS |
| Crear una player session en cada reintento de "unirse" | Listar con `DescribePlayerSessions` por `GameSessionId` y reutilizar la `RESERVED` del jugador; o pedirlas en la colocación (`DesiredPlayerSessions`) |
| Tratar `TIMED_OUT`, `FAILED` o `CANCELLED` como "pendiente" | Devolver error definitivo y marcar la partida; solo `PENDING` se reintenta |
| Poner una fleet Spot sola en la cola | Sumar una fleet On-Demand de respaldo y otra Spot de otro tipo |
| Cifrar el tema SNS con `alias/aws/sns` | CMK propia con política para GameLift, o EventBridge sin SNS |
| Dejar que `apply` destruya la fleet antes de crear la nueva | `create_before_destroy` y mover el alias cuando la nueva esté `ACTIVE` |
| Configurar latencia en la cola sin enviar `PlayerLatencies` | Medir con los UDP ping beacons y enviarlas, o quitar la política |
| Crear el build sin `ServerSdkVersion` con un servidor SDK 5 | Declarar la versión 5.x exacta del plugin (si el proveedor `aws` no la expone: `awscc` o CLI, ver `practicas.md` §3) |
| Subir Unity 6.3+ a AL2023 sin `install.sh` | Incluir el `install.sh` del plugin (glibc 2.35; AL2023 trae 2.34). (fuente: DG/unity-plug-in-ec2.html) |

## Checklist de revisión

- [ ] El servidor llama `ProcessReady` con el puerto recibido en `-port` y rutas de log.
- [ ] El build declara `ServerSdkVersion` igual a la versión del SDK empaquetado.
- [ ] Un build nuevo por versión: `object_version` o clave versionada, no `latest.zip` a secas.
- [ ] `ec2_inbound_permission` cubre `port_from .. port_from + processes_per_instance - 1` y nada más.
- [ ] Cambio de build, rol, certificado o instancia → fleet nueva con `create_before_destroy` y alias/cola.
- [ ] Fleets de una misma cola con igual `certificate_configuration`.
- [ ] Spot solo con una fleet On-Demand de respaldo en la cola.
- [ ] Mín./máx. por ubicación y política por objetivo definidos; máx. ≥ 2 × pico.
- [ ] Tema SNS con política para GameLift y CMK propia, o regla de EventBridge con destino real.
- [ ] Backend que coloca partidas: estados terminales manejados, player session idempotente, IAM acotado a la cola.
- [ ] Alarmas con estadística válida (`Average` para `PercentAvailableGameSessions`): sesiones libres, `PlacementsTimedOut`, `PlacementsFailed`, `ServerProcessAbnormalTerminations`.
- [ ] Fleet con menos de 30 días o plan de reemplazo.

## Contrato del Server SDK (servidor de juego)

1. Build Linux x86_64 (Dedicated Server) instalado en `/local/game`; con Unity 6.3+ incluir `install.sh` del plugin (glibc 2.35). El build se registra con `ServerSdkVersion` = versión 5.x del plugin.
2. Al arrancar: `InitSDK()` sin parámetros en fleet gestionada; con parámetros en Anywhere. Leer `-port <n>` de la línea de comandos.
3. `ProcessReady(onStartGameSession, onProcessTerminate, onHealthCheck, onUpdateGameSession, port, logPaths)` una vez.
4. `onStartGameSession(gs)`: leer `GameProperties` (p. ej. el id de la partida en la base de la app), preparar la partida, `ActivateGameSession()` antes del timeout de activación de la fleet.
5. TLS: `GetComputeCertificate()` → abrir WSS en `port` con `certificate.pem` + `certificateChain.pem` y `privateKey.pem`.
6. Cada conexión envía `player_session_id`; `AcceptPlayerSession(id)` o rechazar. Al cortar, `RemovePlayerSession(id)`.
7. AWS: `GetFleetRoleCredentials()` para escribir en la base de la app; renovar al expirar. Región: `GAMELIFT_REGION`.
8. Fin: guardar el resultado → `ProcessEnding()` → `Destroy()` → salir con 0.
9. `onProcessTerminate`: guardar estado, `GetTerminationTime()`, cerrar jugadores, `ProcessEnding()`.
10. `onHealthCheck`: devolver `true/false` en < 60 s.

## Probar sin AWS

- Un emulador puede crear build, alias, cola, roles y SNS, pero quizá no la fleet; no prueba colocación real,
  certificado, WSS, SDK, `ServerSdkVersion` ni escalado. Para eso, una fleet Anywhere (práctica 17) o una fleet en
  una cuenta de desarrollo.
