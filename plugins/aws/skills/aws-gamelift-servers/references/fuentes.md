# Fuentes leídas

`DG/` = `https://docs.aws.amazon.com/gameliftservers/latest/developerguide/`. Versión `.md` cuando existía.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| DG/toc-contents.json | Tabla de contenidos | Mapa de páginas | 2026-11-20 |
| DG/fleets-creating.md | Create a managed EC2 fleet | Ajustes inmutables, puertos, runtime, protección, límite por creador, TLS, metric group, defecto de activación 300 s | 2026-11-20 |
| DG/fleets-multiprocess.md | Optimize runtime configuration | Varios procesos, cambios graduales, salud, elegir número de procesos | 2026-11-20 |
| DG/gamelift-sdk-server-api.md | Add GameLift to your game server | Flujo del SDK, health check 60 s, TLS, terminación, Spot 2 min | 2026-11-20 |
| DG/integration-server-sdk5-csharp-actions.md | C# server SDK 5.x Actions | Firmas, GetComputeCertificate (archivos .pem), GetFleetRoleCredentials, ProcessEnding/Destroy, ServerSdkVersion en Anywhere | 2026-11-20 |
| DG/fleets-spot.md | Reduce costs with Spot fleets | Viabilidad, 70-90 %, diseño, interrupciones, métricas | 2026-11-20 |
| DG/spot-tasks.md | Build a queue for Spot | Diversidad de fleets, On-Demand de respaldo, aliases, prioridad por costo | 2026-11-20 |
| DG/fleets-autoscaling-target.md | Target-based auto scaling | PercentAvailableGameSessions, put-scaling-policy | 2026-11-20 |
| DG/aliases-intro.md | Abstract a fleet with an alias | SIMPLE vs TERMINAL, alias con colas | 2026-11-20 |
| DG/queue-notification.md | Event notification for placement | SNS estándar, política del tema, clave KMS, EventBridge | 2026-11-20 |
| DG/queue-events.md | Game session placement events | Tipos y campos; formato del DNS con TLS | 2026-11-20 |
| DG/queues-creating.md | Create a game session queue | Timeout 600 s, certificado igual en destinos, sondeo vs eventos | 2026-11-20 |
| DG/gamelift-sdk-server-resources.md | Connect game server to AWS resources | Rol de instancia, credenciales SDK 5, archivo compartido, GAMELIFT_REGION | 2026-11-20 |
| DG/setting-up-role.md | Set up an IAM service role | Trust policy de GameLift | 2026-11-20 |
| DG/security-best-practices.md | Security best practices | Reemplazo cada 30 días, expiración al año, puertos | 2026-11-20 |
| DG/monitoring-cloudwatch.md | Monitor with CloudWatch | Métricas, dimensiones, estadísticas | 2026-11-20 |
| https://docs.aws.amazon.com/general/latest/gr/gamelift.html | Endpoints and quotas | Cuotas (60 s, 200, 50, 20, 10, 100 GB...) | 2026-11-20 |
| DG/gamelift-sdk-client-api.md | Integrate game client functionality | Colocación asíncrona, player sessions, conexión por DNS con TLS | 2026-11-20 |
| DG/gamelift-compute.md | Choose compute resources | Instancias, Graviton, AMI, Spot vs On-Demand | 2026-11-20 |
| DG/unity-plug-in.md | Plugin for Unity (SDK 5.x) | Contenido del plugin | 2026-11-20 |
| DG/unity-plug-in-ec2.md | Plugin for Unity: managed EC2 | Código de servidor de ejemplo, glibc 2.35 / install.sh, escenarios | 2026-11-20 |
| DG/fleets-intro-anywhere.md | Anywhere fleets | Qué es, registro, tokens | 2026-11-20 |
| DG/integration-testing.md | Local testing with Anywhere | Pasos, token corto, paso a fleet gestionada | 2026-11-20 |
| DG/gamelift-build-cli-uploading-create-build.md | Create a build with files in S3 | Rol S3, PassRole, server-sdk-version 4.0.2 por defecto | 2026-11-20 |
| DG/gamelift-build-packaging.md | Package your game build files | Dependencias, install script | 2026-11-20 |
| DG/gamelift-intro-pricing.md | Pricing and cost planning | Dimensiones de costo, red gratis en gen 6+ | 2026-11-20 |
| DG/gamelift-pricing-cost-optimization.md | Cost optimization strategies | 50-85 % Spot, Linux, Graviton, buffer | 2026-11-20 |
| DG/fleets_scale-to-from-zero.md | Scale to/from zero | Configuración y efectos | 2026-11-20 |
| DG/fleets-capacity-limits.md | Set capacity limits | Mín. 0 / máx. 1 por defecto | 2026-11-20 |
| DG/api-limits-common.md | API limits reference | TPS de colocación y player sessions | 2026-11-20 |
| DG/player-sessions-player-identifiers.md | Generate player IDs | IDs únicos | 2026-11-20 |
| DG/queues-design-latency.md | Player latency policy | Solo con datos de latencia | 2026-11-20 |
| DG/queues-design-priority.md | Prioritize placement | Orden por defecto, filtros | 2026-11-20 |
| DG/security_iam_id-based-policy-examples.md | Identity-based policy examples | Política de build en S3, mínimo privilegio | 2026-11-20 |
| DG/gamelift_quickstart_customservers_checklist.md | Prepare for launch | Checklist: protección, máximo x2, 20 % libre, puertos 22/3389 | 2026-11-20 |
| https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazongameliftservers.html | Actions, resources, condition keys | StartGameSessionPlacement exige gameSessionQueue | 2026-11-20 |
| https://docs.aws.amazon.com/wellarchitected/latest/games-industry-lens/games-industry-lens.html | Games Industry Lens | Alcance de la lente | 2026-11-20 |
| https://docs.aws.amazon.com/wellarchitected/latest/games-industry-lens/gameperf03-bp01.html | GAMEPERF03-BP01 | Anywhere + Testing Toolkit | 2026-11-20 |
| https://docs.aws.amazon.com/wellarchitected/latest/games-industry-lens/gameperf03-bp02.html | GAMEPERF03-BP02 | Pruebas de escala | 2026-11-20 |
| https://docs.aws.amazon.com/wellarchitected/latest/games-industry-lens/gameperf06-bp01.html | GAMEPERF06-BP01 | Logs centralizados | 2026-11-20 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/gamelift_fleet | aws_gamelift_fleet | Argumentos y defectos; sin capacidad ni escalado (leído por la API v2 de provider-docs) | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/gamelift_build | aws_gamelift_build | Sin `server_sdk_version` | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/6.73.0/docs/resources/gamelift_game_session_queue | aws_gamelift_game_session_queue | Argumentos de la cola | 2026-11-21 |
| https://docs.aws.amazon.com/gameliftservers/latest/apireference/API_StartGameSessionPlacement.md | StartGameSessionPlacement | Sin `CreatorId`; `PlayerLatencies`; `DesiredPlayerSessions` | 2026-11-21 |

| https://docs.aws.amazon.com/gameliftservers/latest/apireference/API_CreateBuild.html | CreateBuild | `ServerSdkVersion` por defecto 4.0.2; AL2 fin de soporte 30/6/2026 | 2026-11-27 |
| DG/reference-serversdk5-migration.html | Migrate to server SDK 5.x | Versión equivocada en el build = las fleets fallan | 2026-11-27 |
| https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-fleet.html | AWS::GameLift::Fleet | Qué reemplaza la fleet; `Locations`, `ScalingPolicies`, `ApplyCapacity`; ACM 13 meses; `PlayerGatewayMode` | 2026-11-27 |
| https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-gamelift-build.html | AWS::GameLift::Build | Sí tiene `ServerSdkVersion` (reemplazo) | 2026-11-27 |
| DG/ddos-protection-intro.html | DDoS protection | Tres niveles; Enhanced con SDK 5; player gateway opt-in | 2026-11-27 |
| https://docs.aws.amazon.com/gameliftservers/latest/apireference/API_DescribePlayerSessions.html | DescribePlayerSessions | Un solo criterio por llamada; filtro de estado | 2026-11-27 |
| https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonGameLift/current/us-east-1/index.json | Price List API, AmazonGameLift us-east-1 | c6i.large Linux OD 0,109 USD/h; c7g.large 0,094; publicación 2026-11-10 | 2026-11-27 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.74.0/website/docs/r/gamelift_fleet.html.markdown | aws_gamelift_fleet 6.74.0 | Sigue sin capacidad, escalado ni ubicaciones | 2026-11-27 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v6.74.0/website/docs/r/gamelift_build.html.markdown | aws_gamelift_build 6.74.0 | Sigue sin `server_sdk_version` | 2026-11-27 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-awscc/main/docs/resources/gamelift_fleet.md | awscc_gamelift_fleet | `locations[].location_capacity`, `scaling_policies`, `apply_capacity`; primer nivel deprecado | 2026-11-27 |
| https://raw.githubusercontent.com/hashicorp/terraform-provider-awscc/main/docs/resources/gamelift_build.md | awscc_gamelift_build | `server_sdk_version` opcional | 2026-11-27 |
| https://docs.aws.amazon.com/gameliftservers/latest/developerguide/ddos-protection-player-gateway.html | DDoS protection with player gateway | Solo para tráfico UDP | 2026-12-22 |

Revisión 2026-11-27 (refinamiento): se releyeron cuotas (sin cambios; se suman EBS 50 GB y 1 000 builds),
api-limits-common, fleets-capacity-limits y monitoring-cloudwatch (`PercentAvailableGameSessions` solo `Average`).
Último proveedor aws publicado: 6.74.0 (2026-11-23); el lock sigue en 6.73.0. Las páginas del proveedor salen del
repositorio de HashiCorp (mismo texto que el registro); las del proveedor `awscc`, de su rama `main`.

Revisión 2026-11-21: se releyeron cuotas, api-limits-common, fleets-capacity-limits, queues-creating,
fleets-creating, security-best-practices, monitoring-cloudwatch, queue-notification, gamelift-sdk-server-api,
fleets-spot y la referencia de autorización. Proveedor 6.73.0 (versión con la que se verificó).
Las páginas del registro se leyeron con `registry.terraform.io/v2/provider-docs` (la web necesita JavaScript).
El proveedor no tiene recursos de capacidad ni de escalado para GameLift.

Contenido sospechoso: ninguna página traía instrucciones dirigidas a un agente.
