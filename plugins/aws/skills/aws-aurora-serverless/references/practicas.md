# Prácticas de Aurora Serverless v2 PostgreSQL, con detalle

Cada práctica: regla, porqué y fuente. Las URL son las páginas `.html`; se leyeron en su versión `.md` el 2026-11-20.

Base de las URL: `https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/` (abreviado `AUG/`).
Releídas el 2026-11-27: auto-pause, how-it-works, setting-capacity, AuroraPostgreSQL.Security, las dos páginas de
precios y el calendario de versiones (nuevo).

## 0. Versión del motor

### 0.1 Elegir una versión menor con soporte
- Regla: fija una versión menor que figure en el calendario de soporte de Aurora PostgreSQL. Prefiere la LTS del
  major (para PG 16: 16.8, soporte estándar hasta el 28 feb 2029). Revisa el calendario antes de crear un entorno.
- Porqué: una versión que ya no figura no se puede crear; una menor no LTS sale de soporte en 12-18 meses (16.9:
  31 dic 2026). El major 16 tiene soporte estándar hasta el 28 feb 2029; después cobra Extended Support.
- El 2026-12-22, la lista trae 16.8 LTS, 16.9 (hasta el 31 dic 2026), 16.10, 16.11, 16.13, 16.14 y 16.15; 16.6 y 16.12
  no están. Un emulador puede no notarlo. Todas las
  candidatas cumplen 0 ACU (≥ 16.3).
- Fuente: https://docs.aws.amazon.com/AmazonRDS/latest/AuroraPostgreSQLReleaseNotes/aurorapostgresql-release-calendar.html

### 0.2 Cambios que trae subir de major
- Regla: al pasar a PG 17, `rds.force_ssl` cambia su defecto de 0 a 1; los clientes sin TLS dejan de conectar.
- Fuente: AUG/AuroraPostgreSQL.Security.html

## 1. Capacidad (ACU)

### 1.1 Entender qué es un ACU y qué se escala
- Regla: piensa la capacidad en ACU de ≈ 2 GiB de RAM con su CPU y red. Se escala solo cómputo; el almacenamiento va
  aparte (seis copias en tres AZ).
- Porqué: el costo y `max_connections` dependen del ACU, no del tamaño de los datos.
- Fuente: AUG/aurora-serverless-v2.how-it-works.html

### 1.2 Rango según versión y plataforma
- Regla: el rango permitido lo fija el menor entre versión de motor y versión de plataforma. 0-256 ACU desde PG 16.3;
  0-384 desde PG 16.14 y plataforma 4.
- Porqué: un `min_capacity = 0` con un motor viejo no es válido.
- Fuente: AUG/aurora-serverless-v2.how-it-works.html

### 1.3 Escalado granular y sin eventos
- Regla: el escalado va en pasos desde 0.5 ACU, sin cortar transacciones y sin eventos en consola. Se observa con
  `ServerlessDatabaseCapacity` y `ACUUtilization`.
- Porqué: no hay "evento de escalado" que alarmar; hay que alarmar sobre métricas.
- Fuente: AUG/aurora-serverless-v2.how-it-works.html

### 1.4 Elegir el mínimo
- Regla: un mínimo bajo ahorra, pero vacía el buffer cache; para cargas que dependen de caché, sube el mínimo.
  Con Performance Insights se recomienda mínimo 2 ACU.
- Porqué: tras bajar, los datos vuelven a leerse de almacenamiento (más I/O y latencia).
- Con poco tráfico, 0 es razonable en dev. En prod, medir.
- Fuente: AUG/aurora-serverless-v2.setting-capacity.html

### 1.5 Elegir el máximo
- Regla: el máximo debe ser ≥ 1 ACU, cubrir picos y caber en el presupuesto: el techo es n instancias × máx. ACU.
  Considera la memoria extra de PI e IAM auth.
- Porqué: si la instancia llega seguido al máximo, queda en `incompatible-parameters` y reinicia por presión de
  memoria o CPU. Un máximo de 2 ACU es bajo si se activan PI o IAM auth.
- Fuente: AUG/aurora-serverless-v2.setting-capacity.html

### 1.6 `max_connections` lo fija el máximo de ACU
- Regla: `max_connections` se calcula con la memoria del **máximo**, es estático y requiere reboot tras cambiar el
  máximo (no hace falta si se fija a mano en un parameter group propio, pero ver 1.7). Con mínimo 0 o 0.5 en PG, el tope es 2 000. Valores por defecto: 1 ACU → 189/193/194; 4 ACU → 823/840/844
  (plataformas 1-2/3/4); tope 5 000 desde 32 ACU.
- Porqué: muchas Lambdas concurrentes abren una conexión cada una; se puede agotar el límite.
- Con 2 ACU el valor exacto no está en la tabla (releída el 2026-11-27; **POR VERIFICAR** con `show max_connections`).
  Conviene limitar la concurrencia reservada de la Lambda que conecta (ver `aws-lambda`).
- Fuente: AUG/aurora-serverless-v2.setting-capacity.html

### 1.7 No inflar parámetros de memoria
- Regla: deja `max_connections`, `max_locks_per_transaction`, `track_activity_query_size`, etc. en su valor por
  defecto o usa fórmulas.
- Porqué: valores altos fijan memoria compartida e impiden bajar de capacidad; un cambio de máximo puede revertirse.
- Fuente: AUG/aurora-serverless-v2.setting-capacity.html · AUG/aurora-serverless-v2.requirements.html

### 1.8 Cambios de rango son inmediatos
- Regla: modificar el rango aplica al momento, aunque no pidas `apply_immediately`. Si se baja el máximo por debajo de
  lo que la carga necesita, Aurora revierte y emite un evento.
- Fuente: AUG/aurora-serverless-v2-administration.html · AUG/aurora-serverless-v2.requirements.html

### 1.9 Funciones no soportadas
- Regla: en Serverless v2 no hay Database Activity Streams ni cluster cache management; tampoco Aurora Auto Scaling de
  lectoras.
- Fuente: AUG/aurora-serverless-v2.requirements.html

## 2. Pausa automática (mínimo 0)

### 2.1 Cuándo usarla
- Regla: para dev/test o apps internas que toleran unos segundos de espera al conectar, con uso por sesiones y no 24/7.
- Porqué: en pausa el cargo de instancia es 0 (`ServerlessV2Usage` = 0); se sigue pagando almacenamiento.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html

### 2.2 Intervalo
- Regla: `SecondsUntilAutoPause` entre 300 (mínimo y defecto) y 86 400. Si el mínimo deja de ser 0, el atributo
  desaparece.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html

### 2.3 Qué la despierta
- Regla: cualquier intento de conexión (incluso con credenciales malas), Data API, cambios en parameter groups,
  cambios de rango, upgrades, clonar, describir o descargar logs, mantenimiento. Snapshots no la despiertan.
- Porqué: un health check o un script que intenta conectar cada pocos minutos anula el ahorro.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html

### 2.4 Qué la impide (sin error)
- Regla: mínimo > 0; conexiones de usuario abiertas; RDS Proxy asociado; réplica lógica (PG); primaria o secundaria
  de global database; zero-ETL; Babelfish con conexiones; instancias provisionadas en el cluster; mantenimiento en
  curso; "continuous backup lag".
- Porqué: Aurora acepta la configuración pero no pausa; solo lo dice `instance.log`. Las conexiones de health check
  que usa Aurora no cuentan como actividad.
- En Lambda, `idleTimeoutMillis` de `pg.Pool` no basta: tras la invocación el entorno se congela y el temporizador no
  corre, así que la conexión puede seguir abierta e impedir la pausa hasta que Lambda retire el entorno (deducción de la
  guía de Lambda). Con mínimo 0, cierra la conexión al terminar cada invocación y compruébalo en `DatabaseConnections`.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html (2026-12-22) · AUG/aurora-serverless-v2-auto-pause.html · AUG/aurora-serverless-v2-administration.html

### 2.5 Tiempo de reanudación y diseño del cliente
- Regla: reanudar tarda ≈ 15 s; tras > 24 h de pausa puede tardar ≥ 30 s. Timeout de conexión mayor que eso y
  reintentos (p. ej. 3) en errores transitorios. Tras reanudar empieza con poca capacidad.
- Porqué: con muchas conexiones simultáneas al despertar, algunas fallan la primera vez.
- Detrás de API Gateway HTTP (corta a ~30 s), un cold start de Lambda + reanudación de > 24 h puede no caber. Mostrar
  al usuario un "reintenta" o precalentar antes de una sesión programada.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html

### 2.5b Reanudación y fase Init de Lambda
- Regla: no hagas depender el Init de la Lambda de una conexión a una base que puede estar pausada.
- Porqué: Init está limitado a 10 s en funciones bajo demanda; si se pasa, Lambda lo repite dentro de la invocación,
  con el timeout de la función (detalle en `aws-lambda`). La reanudación tarda ≈ 15 s.
- Si la app migra el esquema en el arranque (conecta y migra antes de escuchar), tras una pausa el primer arranque
  pasa los 10 s y el reintento come parte del timeout. Opciones: migrar desde un paso aparte del despliegue, o
  aceptar el primer error y reintentar desde el cliente.
- Fuentes: AUG/aurora-serverless-v2-auto-pause.html · skill `aws-lambda` (cuota de Init)

### 2.6 Trabajos programados y mantenimiento interno
- Regla: `pg_cron` y autovacuum no despiertan la instancia; si están corriendo al pausar, se cancelan. Despierta la
  base antes con una conexión (p. ej. Lambda programada) o alarga el intervalo.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html

### 2.7 Topologías
- Regla: writer y lectoras de tier 0-1 pausan y reanudan juntas; lectoras tier 2-15 pausan por su cuenta. Cualquier
  instancia provisionada impide que el writer serverless pause.
- Si se añade una lectora para HA en prod, ponerla en tier 0 o 1 para que pause con el writer.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html · AUG/aurora-serverless-v2-administration.html

### 2.8 Monitorear la pausa
- Regla: `ServerlessDatabaseCapacity` y `ACUUtilization` valen 0 en pausa; el estado sigue "available". Eventos
  `RDS-EVENT-0370` a `RDS-EVENT-0374`. `instance.log` (7 archivos, rotación diaria, no exportable a CloudWatch) dice
  por qué no pausó. PI y Enhanced Monitoring no recogen datos en pausa.
- Porqué: una alarma de "capacidad = 0" o de "sin datos" daría falsos positivos; usar `treat_missing_data` adecuado.
- Fuente: AUG/aurora-serverless-v2-auto-pause.html · AUG/aurora-serverless-v2-administration.html

## 3. Credenciales

### 3.1 Contraseña maestra gestionada por RDS
- Regla: `manage_master_user_password = true`. RDS genera la contraseña (28 caracteres), la guarda en Secrets Manager
  y la rota cada 7 días por defecto.
- Porqué: ninguna contraseña en Terraform ni en el estado; rotación sin intervención.
- Fuente: AUG/rds-secrets-manager.html

### 3.2 La app debe tolerar la rotación
- Regla: al rotar, Secrets Manager crea una versión nueva y RDS cambia la contraseña. La app que cachea el secreto debe
  releerlo cuando falle la autenticación.
- Porqué: las conexiones ya abiertas siguen, pero las nuevas fallan con la contraseña vieja.
- Pedir la contraseña a la extensión en cada conexión nueva no basta del todo: la extensión cachea (hasta 300 s por
  defecto; TTL y relectura en `aws-secrets-manager`). Conviene forzar la relectura o reintentar ante `28P01`.
- Fuente: AUG/rds-secrets-manager.html

### 3.3 KMS del secreto
- Regla: se puede usar una CMK para el secreto, pero no se cambia después. Quien crea el cluster necesita
  `kms:DescribeKey`, `kms:Decrypt`, `kms:GenerateDataKey`, `kms:CreateGrant`; quien lee necesita `kms:Decrypt`.
- Fuente: AUG/rds-secrets-manager.html

### 3.4 Estado `impaired`
- Regla: si RDS pierde acceso al secreto o a la clave, el secreto queda `impaired` (se usa pero no rota) hasta la
  próxima rotación. Cuidado al endurecer la política de la CMK.
- Fuente: AUG/rds-secrets-manager.html

### 3.5 Forzar la gestión por RDS
- Regla: una política con `rds:ManageMasterUserPassword = false` en Deny impide crear clusters con contraseña manual.
  Candidato para una SCP o política de los operadores (lo trata `aws-iam-kms-secrets`).
- Fuente: AUG/rds-secrets-manager.html

### 3.6 IAM database authentication
- Regla: token SigV4 de 15 min; requiere TLS; 300-1000 MiB de memoria extra; no queda en CloudTrail/CloudWatch; si a
  un usuario PG se le da `rds_iam`, ya no puede entrar con contraseña. Usa el endpoint del cluster, no un CNAME.
- Porqué: en instancias chicas la memoria extra pesa.
- Activada sin uso → apagarla o usarla de verdad (usuario de app con `rds_iam` + `rds-db:connect`), lo que además
  quita el problema de rotación.
- Fuente: AUG/UsingWithRDS.IAMDBAuth.html

### 3.7 Mínimo privilegio en la base
- Regla: el maestro tiene `rds_superuser`. Crea un rol de aplicación con solo los permisos que necesita. Usa SCRAM.
- Fuente: AUG/AuroraPostgreSQL.Security.html

## 4. TLS

### 4.1 Forzar TLS en el servidor
- Regla: `rds.force_ssl = 1` en un DB cluster parameter group propio. En PG 16 el defecto es 0; en PG 17+ es 1. Un
  cluster con el grupo por defecto en PG 16 acepta conexiones sin TLS. Releído el 2026-11-27: sin cambios.
- Fuente: AUG/AuroraPostgreSQL.Security.html

### 4.2 Verificar el servidor
- Regla: `sslmode=verify-full` con el bundle de RDS (global o regional, `truststore.pki.rds.amazonaws.com`). CA por
  defecto `rds-ca-rsa2048-g1`, con rotación automática del certificado del servidor. Registra solo la CA raíz.
- Porqué: `require` cifra pero no protege de suplantación.
- Fuente: AUG/UsingWithRDS.SSL.html · AUG/aurora-serverless-v2-administration.html

### 4.3 Lambda Node 20+
- Regla: en zip con Node ≥ 20, Lambda no carga CA extra; define `NODE_EXTRA_CA_CERTS=/var/runtime/ca-cert.pem`.
- Con `node-postgres`, `ssl: true` verifica certificado y nombre; comprueba en tu versión de `pg` cómo trata
  `sslmode=require` antes de depender de ello.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html

### 4.4 Versiones de TLS
- Regla: preferir TLS 1.2 o 1.3 (PG 15.3+ admite 1.3). Se pueden restringir cifrados con `ssl_ciphers` (en PG 18.3+
  los de TLS 1.3 van aparte, en `ssl_tls13_ciphers`).
- Fuente: AUG/AuroraPostgreSQL.Security.html

## 5. Conexión desde Lambda: directo, RDS Proxy o Data API

### 5.1 Conexión directa
- Regla: la Lambda debe estar en la misma VPC. Con mínimo > 0, inicializa la conexión fuera del handler y reutilízala
  (un pool que vive entre invocaciones). Con mínimo 0, ábrela y ciérrala en cada invocación, o la base no pausa (2.4).
  Ojo con 1.6 y 2.5b.
- Fuente: https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html

### 5.2 RDS Proxy
- Regla: AWS lo recomienda para producción con muchas conexiones cortas; agrupa conexiones, acelera failover (hasta
  66 % menos) y puede exigir IAM a los clientes. Límites: 20 proxies por cuenta, 200 secretos por proxy, puerto 5432,
  misma VPC, no soporta `CancelRequest` en PG, sentencias > 16 KB fijan la sesión. Precio para Serverless: por ACU-hora
  consumida, con 10 min mínimos tras crear, arrancar o modificar. Cifra **POR VERIFICAR**: la página releída el
  2026-11-27 sigue sin mostrarla; sacarla de la Price List API o de la calculadora.
- Porqué no con mínimo 0: mantiene una conexión abierta a cada instancia → **la base nunca pausa**.
- Fuente: AUG/rds-proxy.html · AUG/Concepts.AuroraHighAvailability.html · AUG/aurora-serverless-v2-auto-pause.html ·
  https://aws.amazon.com/rds/proxy/pricing/

### 5.3 Data API
- Regla: HTTP firmado, sin conexión persistente ni VPC; credenciales desde Secrets Manager; despierta al writer si está
  pausado. Solo contra el writer; no en clases T; PG ≥ 14 solo `scram-sha-256`; respuesta máx. 1 MiB.
  Precio en la página: 0.35 USD por millón de peticiones (medidas en bloques de 32 KB). Un ejemplo de la página
  aplica 0.20 USD/millón a otro tramo de volumen: tramos exactos **POR VERIFICAR** (releída el 2026-11-27: la página
  no los explica). Capa gratuita: 1 millón de peticiones al mes el primer año.
- Porqué: elimina el problema de pool y de pausa, pero obliga a reescribir el adaptador de base de datos de la app.
- Fuente: AUG/data-api.html · AUG/data-api.limitations.html · https://aws.amazon.com/rds/aurora/pricing/

## 6. Backups y borrado

### 6.1 Retención
- Regla: 1-35 días; continuos e incrementales; sin impacto en rendimiento; no se desactivan. Por CLI/API el defecto es
  1 día. PITR hasta ≈ 5 min antes del presente.
- Fuente: AUG/Aurora.Managing.Backups.html

### 6.2 Ventana de backup
- Regla: si no se indica, Aurora asigna 30 min al azar dentro de un bloque regional (us-east-1: 03:00-11:00 UTC); no
  puede solaparse con la de mantenimiento. Fijarla si se quiere prever el despertar por mantenimiento.
- Fuente: AUG/Aurora.Managing.Backups.html

### 6.3 Costo de backups
- Regla: gratis hasta el 100 % del almacenamiento del cluster; los backups retenidos tras borrar el cluster son gratis
  1 día y luego se cobran. Snapshots de AWS Backup cuentan como manuales, fuera de la cuota.
- Fuente: AUG/Aurora.Managing.Backups.Retaining.html · AUG/Aurora.Managing.Backups.html

### 6.4 Snapshot final y backups retenidos
- Regla: toma snapshot final aunque retengas backups automáticos (estos caducan). Máximo 40 backups retenidos por
  región.
- Un `final_snapshot_identifier` fijo hace fallar el siguiente borrado si ya existe un snapshot con ese nombre: usa
  un sufijo único.
- Fuente: AUG/Aurora.Managing.Backups.Retaining.html · AUG/USER_DeleteCluster.html

### 6.5 Deletion protection
- Regla: impide borrar el cluster (no las instancias). Por consola viene activa en producción; por CLI/API, apagada.
  Activarla o desactivarla no causa corte. Patrón: variable con `true` por defecto y `false` solo en entornos
  desechables.
- Fuente: AUG/USER_DeleteCluster.html

## 7. Alta disponibilidad

### 7.1 Una instancia vs Multi-AZ
- Regla: los datos ya están en 3 AZ. Con una sola instancia, si falla se recrea en la misma AZ (típicamente < 10 min);
  si cae la AZ, hay que crear la instancia a mano en otra. Con lectora en otra AZ, failover típico < 60 s (a menudo
  < 30 s).
- Para prod, una lectora tier 0-1 en la otra AZ dobla el costo cuando está activa pero pausa con el writer.
- Fuente: AUG/Concepts.AuroraHighAvailability.html · AUG/aurora-serverless-v2.how-it-works.html

### 7.2 Endpoint del cluster
- Regla: conecta al endpoint del cluster (siempre apunta al writer). En un cluster de una instancia, el endpoint de
  lectura también va al writer.
- Fuente: AUG/Concepts.AuroraHighAvailability.html · AUG/aurora-serverless-v2-auto-pause.html

## 8. Monitoreo

### 8.1 Métricas clave
- `ServerlessDatabaseCapacity` (ACU actuales; 0 = pausa), `ACUUtilization` (% del máximo; ~100 → subir máximo),
  `CPUUtilization` (sobre la CPU del máximo), `FreeableMemory` (sobre la memoria del máximo; ~0 → subir máximo),
  `DatabaseConnections`, `TempStorageIOPS/Throughput`. Se calculan cada segundo.
- El cobro sale de `ServerlessDatabaseCapacity`; puede diferir algo del promedio que calcules.
- Fuente: AUG/aurora-serverless-v2.setting-capacity.html

### 8.2 Logs
- Regla: el log de errores va a CloudWatch por defecto; exporta `postgresql` con `enabled_cloudwatch_logs_exports` y
  fija retención (cuesta). Parámetros útiles: `log_min_duration_statement`, `log_lock_waits`, `log_connections`.
- Fuente: AUG/AuroraPostgreSQL.CloudWatch.html · AUG/aurora-serverless-v2-administration.html

### 8.3 Database Insights
- Regla: el modo Standard viene activo por defecto; Advanced se activa por cluster y se cobra según CloudWatch.
- Fuente: AUG/USER_DatabaseInsights.html

## 9. Costos (us-east-1, página de precios leída 2026-11-20, releída 2026-11-27 sin cambios)

- Cómputo: 0.12 USD/ACU-hora (Standard), 0.156 (I/O-Optimized). La cifra sale de los ejemplos de serverless; la
  página no la rotula como "v2" y la tabla principal no se ve. Contrastar con la Price List API.
- Backup por encima de lo gratis: la página no muestra la tarifa (**POR VERIFICAR**).
- Almacenamiento: 0.10 USD/GB-mes (Standard), 0.225 (I/O-Optimized). I/O: 0.20 USD por millón (Standard), 0 en
  I/O-Optimized.
- En pausa: 0 de cómputo.
- Cálculo propio: máx. 2 ACU sin pausar nunca ≈ 175 USD/mes; con pausa real el costo cae a proporción de horas activas.
  Comparar con el presupuesto de la cuenta.
- Fuente: https://aws.amazon.com/rds/aurora/pricing/ · AUG/aurora-serverless-v2-auto-pause.html

## 10. Terraform

- Verificado el 2026-11-21 en el registro (proveedor 6.73.0, vía API `registry.terraform.io/v2/provider-docs`):
  - `aws_rds_cluster`: `db_cluster_parameter_group_name`, `enabled_cloudwatch_logs_exports` (admite `postgresql`;
    si se omite no se exporta nada), `copy_tags_to_snapshot` (defecto `false`), `ca_certificate_identifier`,
    `preferred_backup_window`, `preferred_maintenance_window`, `database_insights_mode` (`standard`/`advanced`).
  - `aws_rds_cluster_instance`: `promotion_tier` (defecto 0) y `ca_cert_identifier`. Ojo: en el cluster el nombre
    es `ca_certificate_identifier`, en la instancia `ca_cert_identifier`.
  - Defectos del proveedor que difieren de la consola: `backup_retention_period` = 1 y `deletion_protection` =
    `false`. Por eso conviene fijarlos explícitos en el módulo.
  - `serverlessv2_scaling_configuration`: el proveedor documenta rango 0-256 y `seconds_until_auto_pause` 300-86 400.
    AWS ya ofrece 0-384 (PG 16.14+, plataforma 4; confirmado el 2026-11-27). Si se quiere pasar de 256, comprobar
    antes que el proveedor lo acepte (**POR VERIFICAR**).
  - El proveedor lista un tipo de log `instance`; AWS dice que `instance.log` de la pausa no se puede subir a
    CloudWatch. Qué exporta ese tipo en PG: **POR VERIFICAR**.
- Equivalencias API ↔ Terraform: `ServerlessV2ScalingConfiguration` →
  `serverlessv2_scaling_configuration { min_capacity, max_capacity, seconds_until_auto_pause }`,
  `ManageMasterUserPassword` → `manage_master_user_password`, `MasterUserSecretKmsKeyId` →
  `master_user_secret_kms_key_id`.
