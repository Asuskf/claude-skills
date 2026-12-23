# Prácticas de GameLift Servers: detalle

`DG/` = `https://docs.aws.amazon.com/gameliftservers/latest/developerguide/`.
`LENS/` = `https://docs.aws.amazon.com/wellarchitected/latest/games-industry-lens/`.

## 1. Fleet EC2 gestionada

- **Qué no cambia tras crearla**: tipo de cómputo, build, rol de instancia, certificado TLS, Spot/On-Demand y tipo
  de instancia. Cambiar cualquiera obliga a una fleet nueva. En Terraform, eso es reemplazo: usar
  `create_before_destroy` y que la cola/alias apunte a la nueva antes de borrar la vieja. Los nombres de fleet no
  tienen que ser únicos. (fuente: DG/fleets-creating.html)
- **Ciclo**: la fleet pasa por `NEW` hasta `ACTIVE`; arranca con una instancia por ubicación. (fuente: DG/fleets-creating.html)
- **Rutas**: en Linux el build se instala en `/local/game`. (fuente: DG/fleets-creating.html)
- **Puertos**: cada permiso es protocolo + rango + CIDR. Sin ellos los jugadores no conectan. (fuente: DG/fleets-creating.html)
- **Protección**: con protección, el scale-down no termina instancias con sesiones activas. (fuente: DG/fleets-creating.html)
- **Límite por creador**: limita sesiones nuevas por jugador en un periodo; máximo 10 sesiones y 60 min
  (cuotas). Aplica cuando se pasa el ID del creador; `StartGameSessionPlacement` no tiene ese parámetro. (fuente:
  DG/fleets-creating.html, general/latest/gr/gamelift.html, apireference/API_StartGameSessionPlacement.html)
- **Defectos en Terraform** (proveedor 6.73.0 del lock; releído en 6.74.0, 2026-11-27): `fleet_type = ON_DEMAND`,
  `new_game_session_protection_policy = NoProtection`, `certificate_type = DISABLED`, `metric_groups =
  ["default"]`, timeout de creación 70 min. No hay argumentos de capacidad, escalado, ubicaciones,
  `compute_type` ni `instance_role_credentials_provider`, y `aws_gamelift_build` no tiene `server_sdk_version`.
  (fuente: registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/gamelift_fleet, .../gamelift_build;
  website/docs de terraform-provider-aws v6.74.0)
- **Qué reemplaza la fleet** (CloudFormation lo marca "Replacement"): `BuildId`, `CertificateConfiguration`,
  `ComputeType`, `EC2InstanceType`, `FleetType`, `InstanceRoleARN`, `InstanceRoleCredentialsProvider`. Sin
  interrupción: `EC2InboundPermissions`, `Locations`, `NewGameSessionProtectionPolicy`, `RuntimeConfiguration`,
  `ScalingPolicies`, `MetricGroups`. (fuente: AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-fleet.html)
- **Metric group**: agrupa métricas de varias fleets en CloudWatch. (fuente: DG/fleets-creating.html)
- **Graviton**: Linux y SDK C# ≥ 5.1.1; sin Mono de serie en AL2023. Más barato por rendimiento. (fuente: DG/gamelift-compute.html, DG/gamelift-pricing-cost-optimization.html)

## 2. Runtime configuration

- Cada configuración: ruta, parámetros y procesos concurrentes. La suma no puede pasar de la cuota (50). (fuente: DG/fleets-multiprocess.html)
- GameLift escalona el arranque y reemplaza procesos al terminar. Los cambios se aplican de forma gradual; los
  procesos sobrantes siguen hasta que terminan. (fuente: DG/fleets-multiprocess.html)
- `MaxConcurrentGameSessionActivations` evita que varias activaciones a la vez afecten a las partidas en curso;
  `GameSessionActivationTimeoutSeconds` termina la activación que tarda más (defecto 300 s). (fuente: DG/fleets-creating.html)
- El número de procesos por instancia se decide con pruebas de carga. (fuente: DG/fleets-multiprocess.html, LENS/gameperf03-bp02.html)

## 3. Build

- S3 con zip; rol con `s3:GetObject` y `s3:GetObjectVersion` sobre el objeto; quien crea el build necesita
  `iam:PassRole`. Crear el build en la región de las fleets. (fuente: DG/gamelift-build-cli-uploading-create-build.html, DG/security_iam_id-based-policy-examples.html)
- `server-sdk-version` por defecto `4.0.2`. Debe coincidir con las librerías del build: con una versión equivocada,
  "any fleets you create with that build will fail". Aplica a fleets EC2 y Anywhere. (fuente:
  DG/reference-serversdk5-migration.html, apireference/API_CreateBuild.html)
- Vías en IaC: `AWS::GameLift::Build` y `awscc_gamelift_build` sí tienen `ServerSdkVersion` / `server_sdk_version`
  (cambiarlo reemplaza el build); `aws_gamelift_build` no. La otra vía es `aws gamelift upload-build
  --server-sdk-version` en CI y pasar el `build_id` a Terraform. (fuente:
  AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-build.html; docs de terraform-provider-awscc)
- Cada versión nueva del servidor necesita un build nuevo. En Terraform, un zip nuevo en la misma clave sin
  `object_version` no produce diff: fija `storage_location.object_version` o usa clave versionada. (fuente:
  DG/gamelift-build-cli-uploading-create-build.html)
- El sistema operativo no se cambia después. AL2 llegó a fin de soporte el 30/6/2026: builds nuevos en AL2023; con SDK 4 hay que migrar a
  SDK 5 y AL2023. (fuente: DG/gamelift-build-cli-uploading-create-build.html, apireference/API_CreateBuild.html)
- Incluir dependencias; `install.sh` en la raíz si hace falta; probar en una instalación limpia del SO. (fuente: DG/gamelift-build-packaging.html)
- Unity 6.3+ requiere glibc 2.35; AL2023 trae 2.34; el plugin da un `install.sh`. (fuente: DG/unity-plug-in-ec2.html)

## 4. Server SDK 5.x (C#, plugin de Unity)

- El plugin de Unity incluye el SDK C# 5.x, el cliente de la API y plantillas CloudFormation. (fuente: DG/unity-plug-in.html)
- `InitSDK()` sin parámetros en fleet gestionada; reintentable (token de idempotencia). En Anywhere: URL WebSocket,
  processId, hostId, fleetId y authToken. (fuente: DG/integration-server-sdk5-csharp-actions.html)
- `ProcessReady` una vez por proceso, con puerto, rutas de logs y callbacks. (fuente: DG/gamelift-sdk-server-api.html)
- `onStartGameSession` recibe el `GameSession` (con `GameProperties`); al terminar la preparación,
  `ActivateGameSession()`. (fuente: DG/gamelift-sdk-server-api.html)
- `AcceptPlayerSession` pasa el cupo de RESERVED a ACTIVE; `RemovePlayerSession` lo libera. (fuente: DG/integration-server-sdk5-csharp-actions.html)
- `ProcessEnding` y luego `Destroy`; salir con 0 o -1. Error genera `SERVER_PROCESS_TERMINATED_UNHEALTHY`. (fuente: DG/integration-server-sdk5-csharp-actions.html)
- `onHealthCheck`: responder en 60 s (si no, cuenta como no sano); tres fallos o silencios seguidos y el proceso
  puede cerrarse. Sin callback, el proceso se da por sano mientras responda. (fuente: DG/gamelift-sdk-server-api.html)
- `GetTerminationTime` devuelve la hora estimada tras `onProcessTerminate` (salud, scale-down o Spot). (fuente: DG/integration-server-sdk5-csharp-actions.html)
- `GetComputeCertificate` devuelve la ruta con `certificate.pem`, `certificateChain.pem`, `rootCertificate.pem` y
  `privateKey.pem`; la cadena completa es el certificado más la cadena. (fuente: DG/integration-server-sdk5-csharp-actions.html)
- `GetFleetRoleCredentials` da credenciales temporales del rol; se vuelve a llamar al expirar. Otras apps de la
  instancia usan el archivo compartido si la fleet se creó con `SHARED_CREDENTIAL_FILE`. (fuente: DG/gamelift-sdk-server-resources.html)
- Variables `GAMELIFT_REGION` y `GAMELIFT_LOCATION` en cada cómputo. (fuente: DG/gamelift-sdk-server-resources.html)

## 5. TLS y conexión del cliente

- "Generate a TLS certificate" crea un DNS por instancia; no se cambia después. (fuente: DG/fleets-creating.html)
- Con TLS, el DNS tiene la forma `<id>.<región>.amazongamelift.com` y el cliente debe usarlo en vez de la IP. (fuente: DG/queue-events.html, DG/gamelift-sdk-client-api.html)
- Todas las fleets de una cola deben tener la misma configuración de certificado. (fuente: DG/queues-creating.html)
- Los certificados ACM generados vencen a los 13 meses y la fleet puede fallar: reemplazarla antes, con alias.
  (fuente: AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-fleet.html)

## 6. Colas, colocación y player sessions

- Timeout por defecto 600 s; se puede cambiar. (fuente: DG/queues-creating.html)
- Orden por defecto: latencia, costo, destino, ubicación. Sin datos de latencia, manda el costo. (fuente: DG/queues-design-priority.html)
- Las políticas de latencia solo actúan si la solicitud trae latencias por jugador (medir con UDP ping beacons). (fuente: DG/queues-design-latency.html, DG/queues-design-priority.html)
- La colocación es asíncrona; se consulta con `DescribeGameSessionPlacement` o se cancela con `StopGameSessionPlacement`. (fuente: DG/gamelift-sdk-client-api.html)
- `StartGameSessionPlacement` puede crear player sessions de los jugadores listados; o se añaden luego con
  `CreatePlayerSession(s)`. (fuente: DG/gamelift-sdk-client-api.html)
- El cupo reservado expira a los 60 s sin conexión válida (cuota ajustable). (fuente: general/latest/gr/gamelift.html)
- Reintento idempotente de "unirse": `DescribePlayerSessions` acepta un solo criterio (`PlayerSessionId`,
  `GameSessionId` o `PlayerId`); el filtro de estado solo actúa con `GameSessionId`. Con pocas plazas por sesión,
  listar por `GameSessionId` y buscar el `PlayerId` alcanza; el rol del backend necesita
  `gamelift:DescribePlayerSessions`. Límite: 200 TPS, con throttling por recurso. (fuente:
  apireference/API_DescribePlayerSessions.html, DG/api-limits-common.html)
- IAM: `StartGameSessionPlacement` exige el recurso `gameSessionQueue`; `DescribeGameSessionPlacement` y
  `CreatePlayerSession` no definen recurso. (fuente: service-authorization/latest/reference/list_amazongameliftservers.html)

## 7. Eventos de colocación

- SNS (destino de la cola) o EventBridge (automático, `source = aws.gamelift`,
  `detail-type = GameLift Queue Placement Event`). Recomendado para alto volumen. (fuente: DG/queue-notification.html)
- SNS estándar, no FIFO, para evitar throttling y pérdida. (fuente: DG/queue-notification.html)
- Política del tema: `sns:Publish` a `gamelift.amazonaws.com` con `aws:SourceArn` de la cola. Con SSE: clave KMS
  con `kms:Decrypt` y `kms:GenerateDataKey` para GameLift, condicionada a la cola y al tema. (fuente: DG/queue-notification.html)
- Tipos: `PlacementFulfilled` (trae `dnsName`, `port`, `placedPlayerSessions`), `PlacementCancelled`,
  `PlacementTimedOut`, `PlacementFailed` (estos dos se pueden reenviar). Entrega "best-effort". (fuente: DG/queue-events.html)

## 8. Spot

- Ahorro hasta 70-90 %; aviso de 2 minutos; GameLift evita y drena ubicaciones no viables. (fuente: DG/fleets-spot.html)
- Sesiones cortas encajan mejor con Spot. (fuente: DG/fleets-spot.html)
- Cola con al menos dos fleets Spot de tipos distintos por ubicación y una On-Demand de respaldo con autoescalado;
  aliases en todos los destinos; priorizar por costo. (fuente: DG/spot-tasks.html)
- Métricas: `InstanceSpotInterruptions` y `GameSessionInterruptions` (fleet), `FirstChoiceNotViable` y
  `FirstChoiceOutOfCapacity` (cola). `InstanceInterruptions` es de FleetIQ, no de fleets gestionadas. (fuente:
  DG/monitoring-cloudwatch.html, DG/fleets-spot.html)
- Recomendado 50-85 % de uso Spot. (fuente: DG/gamelift-pricing-cost-optimization.html)

## 9. Escalado

- Mínimo 0 y máximo 1 instancia por ubicación por defecto: hay que subirlos antes de escalar. Alarma cerca del
  máximo; el máximo protege del gasto desbocado (p. ej. DDoS). (fuente: DG/fleets-capacity-limits.html)
- Política por objetivo sobre `PercentAvailableGameSessions` (`put-scaling-policy`, `TargetBased`). (fuente: DG/fleets-autoscaling-target.html)
- Al lanzar, empezar conservador (~20 % libre) y doblar el máximo del pico previsto. (fuente: DG/gamelift_quickstart_customservers_checklist.html)
- Escalar a/desde cero (`ScaleInAfterInactivityMinutes`, `SCALE_TO_AND_FROM_ZERO`): útil en dev; la primera sesión
  tarda más. (fuente: DG/fleets_scale-to-from-zero.html)
- CLI: `update-fleet-capacity --fleet-id --location --min-size --max-size --desired-instances`; falla si el nuevo
  mín./máx. choca con `desired`. (fuente: DG/fleets-capacity-limits.html)
- **En IaC**: `aws_gamelift_fleet` no lo expone. CloudFormation sí: `Locations[].LocationCapacity`,
  `ScalingPolicies` y `ApplyCapacity` (`ON_UPDATE`, `ON_CREATE_AND_UPDATE`,
  `ON_CREATE_AND_UPDATE_WITH_AUTOSCALING`), todos sin interrupción. `awscc_gamelift_fleet` los trae como
  `locations[].location_capacity` (con `managed_capacity_configuration`), `scaling_policies` y `apply_capacity`;
  sus `min_size`/`max_size`/`desired_ec2_instances` de primer nivel están deprecados. Con autoescalado usar
  `ON_CREATE_AND_UPDATE_WITH_AUTOSCALING`: `desired` solo se aplica al crear. Elegir `awscc` o CLI es una decisión
  de cada proyecto. (fuente:
  AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-fleet.html; docs de terraform-provider-awscc)

## 10. Alias

- `SIMPLE` apunta a una fleet; `TERMINAL` devuelve un mensaje. Con cola, el alias no es imprescindible, pero se
  recomienda en todos los destinos. (fuente: DG/aliases-intro.html, DG/spot-tasks.html)

## 11. Seguridad

- Reemplazar fleets de más de 30 días; expiran al año; aviso por correo 6 meses antes. (fuente: DG/security-best-practices.html)
- No abrir puertos a internet salvo los del juego; cerrar 22 y 3389. (fuente: DG/security-best-practices.html, DG/gamelift_quickstart_customservers_checklist.html)
- Trust policy del rol: `gamelift.amazonaws.com` (la guía no añade condiciones; `aws:SourceAccount` sería
  endurecimiento general de IAM). (fuente: DG/setting-up-role.html)
- Mínimo privilegio, Access Analyzer. (fuente: DG/security_iam_id-based-policy-examples.html)

## 12. Monitoreo

- Namespace `AWS/GameLift`, datos cada minuto, 15 meses. (fuente: DG/monitoring-cloudwatch.html)
- Fleet: `PercentAvailableGameSessions` (la única estadística listada es Average; releído 2026-11-27), `AvailableGameSessions`,
  `ConcurrentActivatableGameSessions`, `ActivatingGameSessions`, `PercentHealthyServerProcesses`,
  `ServerProcessAbnormalTerminations`, `CurrentPlayerSessions`, `GameSessionInterruptions`. (fuente: DG/monitoring-cloudwatch.html)
- Cola: `PlacementsStarted`, `PlacementsSucceeded`, `PlacementsTimedOut`, `PlacementsFailed`, `PlacementsCanceled`,
  `QueueDepth`, `AverageWaitTime`. (fuente: DG/monitoring-cloudwatch.html)
- Logs centralizados en CloudWatch Logs. (fuente: LENS/gameperf06-bp01.html)

## 13. Anywhere y pruebas

- Ubicación `custom-...`, fleet Anywhere, `RegisterCompute`, token corto con `get-compute-auth-token` renovado
  por script. Al pasar a gestionada: quitar parámetros de `InitSDK`. (fuente: DG/integration-testing.html)
- Cuotas: 30 fleets Anywhere y 100 cómputos por fleet. Costo por sesiones y minutos de conexión. (fuente: general/latest/gr/gamelift.html, DG/gamelift-intro-pricing.html)
- Probar con Anywhere y el Testing Toolkit (jugadores virtuales). (fuente: LENS/gameperf03-bp01.html, LENS/gameperf03-bp02.html)

## 14. DDoS

- Tres niveles sin costo extra: Shield Standard, Enhanced DDoS Protection y player gateway. (fuente: DG/ddos-protection-intro.html)
- Enhanced DDoS Protection se activa sola en fleets con Server SDK 5, sin configuración. Otra razón para declarar
  bien `ServerSdkVersion`. (fuente: DG/ddos-protection-intro.html)
- Player gateway: opt-in al crear la fleet (`PlayerGatewayMode`, reemplaza la fleet), SDK 5, cambios en cliente y
  backend (`GetPlayerConnectionDetails`). Oculta la IP del servidor y limita tráfico por jugador. Solo
  enruta UDP y exige fleets Linux: no sirve para WSS sobre TCP.
  (fuente: DG/ddos-protection-player-gateway.html (2026-12-22), DG/ddos-protection-intro.html, DG/monitoring-cloudwatch.html,
  AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-fleet.html)

## 15. Precios

- `c6i.large` Linux On-Demand en us-east-1: 0,109 USD/h; Windows: 0,219 USD/h; `c7g.large` Linux: 0,094 USD/h.
  Incluye red gratis. La descripción de la fila Linux dice "Windows" en la propia lista; vale el atributo
  `operatingSystem = Linux`. (fuente: Price List API `AmazonGameLift`, us-east-1, publicación 2026-11-10)
- Spot no tiene precio fijo publicado: **POR VERIFICAR** en la consola.
- Graviton (`c7g`) es más barato pero exige SDK C# ≥ 5.1.1 y build arm64; si Unity da ese build de servidor está
  fuera de la doc de AWS: **POR VERIFICAR**. (fuente: DG/gamelift-compute.html)
