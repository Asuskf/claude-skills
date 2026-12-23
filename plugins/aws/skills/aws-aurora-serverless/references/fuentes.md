# Fuentes leídas

Todas leídas completas el 2026-11-20 (versión `.md` en docs.aws.amazon.com). Base:
`https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/`.

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html | Using Aurora serverless | Casos de uso, ventajas, pasos de 0.5 ACU, compatibilidad con IAM auth, PI, RDS Proxy | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.how-it-works.html | How Aurora serverless works | ACU ≈ 2 GiB, rangos por versión (0 ACU desde PG 16.3), plataformas, tiers 0-1 vs 2-15, HA, parámetros | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html | Scaling to Zero ACUs with automatic pause and resume | Intervalo 300-86 400 s, ~15 s / ≥30 s, qué despierta, qué impide la pausa, eventos 0370-0374, diseño del cliente, pg_cron | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.setting-capacity.html | Performance and scaling for Aurora serverless | Mínimo/máximo, PI 2 ACU, tabla de max_connections PG, tope 2 000, métricas clave, incompatible-parameters | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.requirements.html | Requirements and limitations for Aurora serverless | db.serverless, rango obligatorio, rollback de máximo, funciones no soportadas | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-administration.html | Managing Aurora serverless DB clusters | Cambio de rango inmediato, tiers, TLS y sslmode, logs PG, instance.log y motivos de no pausa | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html | Password management with Amazon Aurora and AWS Secrets Manager | Rotación cada 7 días, 28 caracteres, KMS inmutable, permisos, estado impaired, política de Deny | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.IAMDBAuth.html | IAM database authentication | Token 15 min, 300-1000 MiB extra, sin CloudTrail, rds_iam desplaza la contraseña | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-proxy.html | Amazon RDS Proxy for Aurora | Cuotas (20 proxies, 200 secretos), puerto 5432, limitaciones PG, pinning > 16 KB | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/data-api.html | Using the Amazon RDS Data API | Qué es, uso desde Lambda sin VPC, Secrets Manager (página índice) | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/data-api.limitations.html | Limitations for the Amazon RDS Data API | Solo writer, no clases T, scram-sha-256, 1 MiB | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.Security.html | Security with Amazon Aurora PostgreSQL | rds.force_ssl (0 en ≤16, 1 en ≥17), verify-full, TLS 1.3, SCRAM, rds_superuser | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.SSL.html | Using SSL/TLS to encrypt a connection to a DB cluster | CAs, defecto rds-ca-rsa2048-g1, rotación automática, bundles, solo CA raíz | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Managing.Backups.html | Overview of backing up and restoring an Aurora DB cluster | Retención 1-35 días, defecto CLI 1 día, ventana 30 min, bloque us-east-1, AWS Backup | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Managing.Backups.Retaining.html | Retaining automated backups | Snapshot final recomendado, costo (100 % gratis, 1 día), 40 por región | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/USER_DeleteCluster.html | Deleting Aurora DB clusters and DB instances | Deletion protection (defecto CLI apagada), snapshot final, orden de borrado | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html | High availability for Amazon Aurora | 6 copias en 3 AZ, failover < 60 s, recuperación < 10 min sin réplicas, RDS Proxy 66 % | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.CloudWatch.html | Publishing Aurora PostgreSQL logs to Amazon CloudWatch Logs | Versiones soportadas, costo de almacenamiento de logs | 2026-11-20 |
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/USER_DatabaseInsights.html | Monitoring Amazon Aurora databases with CloudWatch Database Insights | Standard por defecto, Advanced por cluster (página índice) | 2026-11-20 |
| https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html | Using AWS Lambda with Amazon RDS | Misma VPC, RDS Proxy recomendado, NODE_EXTRA_CA_CERTS en Node ≥ 20 | 2026-11-20 |
| https://aws.amazon.com/rds/aurora/pricing/ | Amazon Aurora Pricing | Precios us-east-1 de ACU-h, almacenamiento, I/O, Data API; backups gratis al 100 % | 2026-11-20 |
| https://aws.amazon.com/rds/proxy/pricing/ | Amazon RDS Proxy Pricing | Para Serverless se cobra por ACU-h consumida; sin cifra visible | 2026-11-20 |

Revisión de contenido, 2026-11-21: se releyeron auto-pause, how-it-works, setting-capacity, administration,
AuroraPostgreSQL.Security, rds-secrets-manager, IAMDBAuth, data-api.limitations, rds-proxy, Aurora.Managing.Backups,
services-rds (Lambda) y las dos páginas de precios. Sin cambios de fondo; nuevas fuentes:

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/rds_cluster | aws_rds_cluster (proveedor 6.73.0, leído por la API `registry.terraform.io/v2/provider-docs/<id>`) | Nombres y defectos: `db_cluster_parameter_group_name`, `enabled_cloudwatch_logs_exports`, `copy_tags_to_snapshot`, `ca_certificate_identifier`, `backup_retention_period` = 1, `deletion_protection` = false, rango 0-256 | 2026-11-21 |
| https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/rds_cluster_instance | aws_rds_cluster_instance (6.73.0, misma API) | `promotion_tier` (defecto 0), `ca_cert_identifier` | 2026-11-21 |

La página HTML del registro se renderiza con JavaScript; la API v2 sí devuelve el markdown.

Refinamiento, 2026-11-27: se releyeron auto-pause (sin cambios; suma que los health checks internos no impiden la
pausa), how-it-works (rango 0-384 desde PG 16.14 confirmado), setting-capacity (la tabla de `max_connections` sigue
sin fila para 2 ACU; IAM auth y PI confirmados como fuente de memoria extra), AuroraPostgreSQL.Security
(`rds.force_ssl` 0 en ≤ 16 y 1 en ≥ 17; `ssl_tls13_ciphers` desde 18.3) y las dos páginas de precios (sin cambios;
RDS Proxy sigue sin cifra, con mínimo de 10 min). Fuente nueva:

| URL | Título | Qué se tomó | Fecha |
|---|---|---|---|
| https://docs.aws.amazon.com/AmazonRDS/latest/AuroraPostgreSQLReleaseNotes/aurorapostgresql-release-calendar.html | Release calendars for Aurora PostgreSQL | 16.6 ya no figura entre las menores con soporte; 16.8 LTS hasta 28 feb 2029; 16.9 hasta 31 dic 2026; major 16 con soporte estándar hasta 28 feb 2029 | 2026-11-27 |
| misma | Release calendars for Aurora PostgreSQL | Releída: 16.8 LTS, 16.9 hasta 31 dic 2026, 16.10, 16.11, 16.13, 16.14 y 16.15; 16.6 y 16.12 no figuran | 2026-12-22 |
| https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html | Lambda execution environment lifecycle | El entorno se congela entre invocaciones: qué pasa con `pg.Pool` | 2026-12-22 |

Contenido sospechoso: ninguna página pidió acciones ni contenía instrucciones dirigidas al agente.
