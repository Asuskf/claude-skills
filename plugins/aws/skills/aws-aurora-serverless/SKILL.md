---
name: aws-aurora-serverless
description: Revisar, cambiar o depurar una base Aurora Serverless v2 PostgreSQL en Terraform y su cliente desde Lambda (p. ej. Node con pg.Pool). Cubre versión del motor y fin de soporte, ACU y rango de capacidad, mínimo 0 con pausa y reanudación, qué impide la pausa, secreto gestionado por RDS y su rotación, TLS y rds.force_ssl, IAM auth, RDS Proxy y Data API, backups, deletion protection, Multi-AZ, monitoreo y costos. Úsala cuando digan "toca Aurora", "la base no se pausa", "la primera consulta tarda", "timeout al conectar a Postgres", "la app falla tras la pausa", "rotó la contraseña y falla el login", "28P01", "¿ponemos RDS Proxy?", "¿Data API?", "max_connections", "rds.force_ssl", "qué versión de Aurora PostgreSQL", "esta versión menor ya no existe", "cuánto cuesta Aurora", "seconds_until_auto_pause", "serverlessv2_scaling_configuration", o al revisar un diff de un aws_rds_cluster.
---

# Aurora Serverless v2 (PostgreSQL)

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/aws-aurora-serverless.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Detalle, porqués y fuentes: `references/practicas.md` (por número de sección). Páginas leídas: `references/fuentes.md`.
Vecinas: secreto `rds!` y su lectura en `aws-secrets-manager`; IAM y CMK en `aws-iam-kms-secrets`; Init, timeout y
concurrencia de la Lambda en `aws-lambda`; SG y endpoint de Secrets Manager en `aws-vpc`; alarmas y AWS Backup en
`aws-observabilidad-costos`.

## Buenas prácticas

Versión y capacidad (practicas §0-1)
- Usa una versión menor que esté en el calendario de soporte de Aurora PostgreSQL; las menores viejas desaparecen
  (16.6 ya no figura). Para PG 16, 16.8 es LTS con soporte estándar hasta el 28 feb 2029 (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraPostgreSQLReleaseNotes/aurorapostgresql-release-calendar.html).
- 0 ACU exige Aurora PG ≥ 16.3; 0-384 ACU, ≥ 16.14 y plataforma 4 (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.how-it-works.html).
- El máximo de ACU fija `max_connections`; con mínimo 0 o 0.5 queda topado en 2 000. Cambiar el máximo exige
  reiniciar para recalcularlo (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.setting-capacity.html).
- PI e IAM auth suman memoria: con máximos bajos llevan a `incompatible-parameters`. Apágalos si no se usan; con PI,
  mínimo recomendado 2 ACU (fuente: setting-capacity).

Pausa automática (practicas §2)
- Mínimo 0 ACU solo si el cliente tolera ~15 s al conectar tras la pausa; es para cargas sin SLO estricto (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-auto-pause.html).
- Timeout de conexión > 15 s, y ≥ 30 s si la base puede pasar > 24 h pausada (fuente: auto-pause, "resume").
- Reintenta la conexión ante errores transitorios (p. ej. 3 veces); ante un fallo de credenciales, corrígelas antes
  de reintentar (fuente: auto-pause, "Application design").
- Cualquier conexión de usuario abierta impide la pausa: un pool de Lambda caliente o un `psql` olvidado la mantienen
  despierta. Los health checks internos de Aurora no cuentan (fuente: auto-pause).
- RDS Proxy, réplica lógica, global database o zero-ETL impiden la pausa **sin dar error** (fuente: auto-pause,
  "Situations where Aurora serverless doesn't auto-pause").
- Tras mantenimiento o upgrade, Aurora espera ≥ 20 min antes de volver a pausar (fuente: auto-pause).
- `pg_cron` y autovacuum no despiertan la instancia; lo programado durante la pausa se salta (fuente: auto-pause).

Credenciales y acceso (practicas §3)
- Deja que RDS gestione la contraseña maestra (rota cada 7 días). La app relee el secreto al fallar la autenticación,
  no solo al arrancar (fuente: https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html).
  Cómo leerlo y el TTL de la extensión: `aws-secrets-manager`.
- La clave KMS del secreto no se cambia después; el secreto se borra con el cluster (fuente: rds-secrets-manager).
- IAM auth: token de 15 min, 300-1000 MiB extra de memoria, no queda en CloudTrail. Actívala solo si se usa (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.IAMDBAuth.html).
- Usuario de aplicación con mínimo privilegio, no el maestro (`rds_superuser`); SCRAM en vez de MD5 (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.Security.html).

TLS (practicas §4)
- En Aurora PG ≤ 16 `rds.force_ssl` vale 0; en ≥ 17 vale 1. Fuerza TLS con un parameter group de cluster propio
  (fuente: AuroraPostgreSQL.Security).
- Verifica el servidor (`verify-full`) con el bundle de RDS; registra solo la CA raíz (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/UsingWithRDS.SSL.html).
- En Lambda Node ≥ 20 pon `NODE_EXTRA_CA_CERTS=/var/runtime/ca-cert.pem` para tener las CA de RDS (fuente:
  https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html).

Conexión desde Lambda (practicas §5)
- AWS recomienda RDS Proxy para muchas conexiones cortas, pero el proxy **impide la pausa** y se cobra por ACU-hora.
  Con mínimo 0, conexión directa, cerrada al terminar cada invocación, y reintentos (§2.4; fuentes: services-rds · auto-pause).
- Data API: HTTP sin VPC ni pool, despierta al writer, respuesta máx. 1 MiB, solo `scram-sha-256` en PG ≥ 14. Exige
  reescribir el adaptador de base de datos de la app (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/data-api.limitations.html).

Datos y disponibilidad (practicas §6-7)
- Retención de backups 1-35 días con PITR; no se desactivan (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Managing.Backups.html).
- Deletion protection activa en entornos con datos; por CLI/API viene apagada (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/USER_DeleteCluster.html).
- Toma snapshot final aunque retengas backups automáticos: estos caducan (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Managing.Backups.Retaining.html).
- Una instancia: si falla, se recupera en la misma AZ en < 10 min típicos; con lectora en otra AZ, failover < 60 s.
  Una lectora tier 0-1 pausa junto con el writer (fuentes:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Concepts.AuroraHighAvailability.html · auto-pause).

Monitoreo (practicas §8)
- Vigila `ServerlessDatabaseCapacity` (0 = pausada), `ACUUtilization` (~100 = subir máximo), `DatabaseConnections`,
  `FreeableMemory`, `CPUUtilization` (fuente: setting-capacity).
- Eventos `RDS-EVENT-0370` a `0374` para pausa y reanudación; `instance.log` dice por qué no pausó y no va a
  CloudWatch (fuentes: auto-pause ·
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2-administration.html).
- Exporta el log `postgresql` a CloudWatch con retención fija (fuente:
  https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.CloudWatch.html).

## Cuotas, límites y costos

| Dato | Valor | Fuente |
|---|---|---|
| Versiones PG 16 con soporte (2026-12-22) | 16.8 LTS (hasta 28 feb 2029), 16.10, 16.11, 16.13-16.15; 16.9 solo hasta 31 dic 2026; **16.6 y 16.12 no figuran** | release-calendar |
| Rango ACU | 0-256 desde PG 16.3; 0-384 desde 16.14 y plataforma 4 | how-it-works |
| 1 ACU | ≈ 2 GiB RAM + CPU y red | how-it-works |
| `seconds_until_auto_pause` | 300 (mín. y defecto) a 86 400 | auto-pause |
| Reanudación | ≈ 15 s; ≥ 30 s tras > 24 h pausada | auto-pause |
| `max_connections` (máx. ACU 1 / 4) | 189-194 / 823-844 según plataforma; tope 2 000 con mín. 0 | setting-capacity |
| `max_connections` con máx. 2 ACU | **POR VERIFICAR** (la tabla no lista 2; releída 2026-11-27): `show max_connections` | — |
| Rotación del secreto | cada 7 días por defecto; contraseña de 28 caracteres | rds-secrets-manager |
| Token IAM | 15 min; +300-1000 MiB de memoria | IAMDBAuth |
| Data API respuesta | 1 MiB | data-api.limitations |
| RDS Proxy | 20 por cuenta; puerto 5432; impide la pausa | rds-proxy |
| RDS Proxy precio | por ACU-h consumida, mínimo 10 min tras cada cambio de estado; cifra **POR VERIFICAR** (la página no la muestra) | https://aws.amazon.com/rds/proxy/pricing/ |
| Backups | 1-35 días; gratis hasta 100 % del tamaño del cluster | Backups · Retaining |
| Cómputo (us-east-1) | 0.12 USD/ACU-h Standard; 0.156 I/O-Optimized (de los ejemplos) | https://aws.amazon.com/rds/aurora/pricing/ |
| Almacenamiento / I/O (us-east-1, Standard) | 0.10 USD/GB-mes; 0.20 USD por millón de I/O | pricing |
| Pausada | 0 USD de cómputo; se paga almacenamiento | auto-pause |
| Techo con máx. 2 ACU, 1 instancia | 2 × 0.12 × 730 ≈ 175 USD/mes si nunca pausa (cálculo propio) | pricing |

## Antipatrones y errores frecuentes

- Fijar una versión menor sin mirar el calendario: el `create` en AWS falla o queda fuera de soporte. En su lugar,
  elige una LTS o una menor vigente y revísala antes de cada entorno nuevo.
- Leer el secreto solo al arrancar: tras la rotación fallan las conexiones nuevas. En su lugar, pide la contraseña en
  cada conexión nueva y fuerza la relectura ante `28P01`.
- `sslmode=require` sin la CA de RDS: o no verifica o falla. En su lugar, `verify-full` con `NODE_EXTRA_CA_CERTS`.
- Timeout de conexión corto (5-10 s) o conectar en Init: el primer usuario tras la pausa recibe error. En su lugar,
  timeout ≥ 30 s y reintentos, y la migración fuera del camino crítico o tolerante a la espera.
- Dejar un `psql` o un IDE conectado: la base nunca pausa. En su lugar, cierra la sesión y mira
  `ServerlessDatabaseCapacity`.
- Añadir RDS Proxy "por buenas prácticas" con mínimo 0: anula la pausa. En su lugar, conexión directa
  cerrada en cada invocación y concurrencia reservada en la Lambda.
- Subir `max_connections` u otros parámetros de memoria a mano: la instancia no baja de capacidad. En su lugar, sube
  el máximo de ACU.
- Bajar `max_capacity` sin revisar la carga: Aurora revierte el cambio. En su lugar, mira `ACUUtilization` antes.
- Confiar en `pg_cron` con pausa: los trabajos se saltan. En su lugar, una Lambda programada que conecte antes.
- Alarmar "capacidad = 0" o "sin datos" con pausa: falsos positivos. En su lugar, alarma sobre `ACUUtilization`
  alto y define `treat_missing_data`.

## Checklist de revisión

- [ ] La versión del motor figura en el calendario de soporte de Aurora PG en la fecha del cambio (LTS preferida).
- [ ] `min_capacity = 0` solo si el cliente tiene timeout de conexión ≥ 30 s y reintentos.
- [ ] `seconds_until_auto_pause` entre 300 y 86 400.
- [ ] `manage_master_user_password = true`; no hay `master_password` en `.tf` ni `.tfvars`.
- [ ] El cliente pide la contraseña en cada conexión nueva y relee ante `28P01`.
- [ ] Parameter group de cluster propio con `rds.force_ssl = 1`.
- [ ] Cliente con verificación del servidor y `NODE_EXTRA_CA_CERTS` en la Lambda (Node ≥ 20).
- [ ] `iam_database_authentication_enabled = true` solo si hay usuario `rds_iam` y política `rds-db:connect`.
- [ ] La app usa un usuario propio, no el maestro.
- [ ] Nada que impida la pausa: sin RDS Proxy, sin réplica lógica, sin conexiones fijas.
- [ ] Fuera de entornos desechables: `deletion_protection = true` y snapshot final con nombre que no choque.
- [ ] `backup_retention_period` ≥ 7 explícito (el defecto del proveedor es 1) y la etiqueta que use el plan de AWS Backup.
- [ ] Datos semilla con cuentas demo y contraseñas conocidas solo en entornos desechables.
- [ ] `enabled_cloudwatch_logs_exports = ["postgresql"]` con retención definida.
- [ ] Alarmas de `ACUUtilization`, `DatabaseConnections` y `FreeableMemory` hacia SNS.
- [ ] Decisión escrita sobre Multi-AZ (lectora tier 0-1) para prod.
- [ ] SG de la BD solo desde el SG de la Lambda.

## Qué no se prueba en un emulador

Pausa y reanudación reales, latencia del primer request, rotación del secreto, `rds.force_ssl`, TLS con la CA de RDS,
IAM auth, Data API ni métricas: van contra AWS. Un emulador puede aceptar versiones que AWS ya no ofrece.
