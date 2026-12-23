---
name: azure-synapse-spark
description: Especialista a fondo en Apache Spark de Azure Synapse Analytics. Úsala al escribir, revisar o depurar notebooks y Spark job definitions de Synapse (magics, %%configure, %run, parámetros, mssparkutils), al gestionar librerías del pool, tablas Delta y lake databases, rendimiento, credenciales (linked services, Key Vault, managed identity, DEP), lectura de S3, logs y límites de Spark, o al migrar notebooks a Fabric. Complementa azure-synapse (pools, precios, red). Se dispara con frases como "notebook de Synapse", "el notebook falla en el pipeline", "%%configure", "%run", "mssparkutils", "Spark job definition", "requirements.txt del pool", "workspace package", "%pip en pipeline", "OPTIMIZE", "Z-order", "VACUUM", "lake database", "versión de Delta", "MAXIMUM_WORKSPACE_CAPACITY_EXCEEDED", "cuota de vCores", "dynamic allocation", "leer S3 desde Spark", "S3A", "getSecret", "Log Analytics de Spark", "mssparkutils a notebookutils".
---

# Apache Spark en Azure Synapse (a fondo)

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/azure-synapse-spark.md`, léelo antes de aplicar esta skill: ahí están
cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo genérico.

Complementa la skill `azure-synapse`, que ya cubre tamaños de nodo, runtime 3.5 y cómo subir de versión,
precios, CMK, managed VNet y la decisión Synapse vs Fabric. Del lado Fabric (V-Order, mantenimiento del lakehouse,
environments, shortcut a S3 con rol IAM) manda la skill `msft-fabric`. Aquí no se repite: se enlaza.

| Abre | Cuando |
|---|---|
| `references/notebooks-librerias.md` | Escribes un notebook o SJD, falla en pipeline, o instalas librerías (pool, sesión, workspace packages, CI/CD) |
| `references/delta-metastore.md` | Versión de Delta/Python/Java, OPTIMIZE, Z-order, VACUUM, optimize write, lake database y su vista en serverless |
| `references/rendimiento.md` | Jobs lentos u OOM: executors, joins, caché, Intelligent Cache, autoscale, dynamic allocation, AQE |
| `references/seguridad-datos-externos.md` | Credenciales, identidades, Key Vault, DEP, **Amazon S3**, conector al dedicated pool |
| `references/monitoreo-limites.md` | Spark UI, Log Analytics, emitters, límites, cuotas, tiempos y **migración a Fabric** |
| `references/practicas.md` | Resumen P1-P27 (regla + porqué + fuente) |
| `references/fuentes.md` | Páginas leídas y lo que sigue sin página oficial |

## Casos típicos (datos en AWS)

Para lo nuevo Microsoft recomienda evaluar Fabric (ver `azure-synapse`). Usos candidatos al llevar datos de S3,
Aurora PostgreSQL o DynamoDB:

| Caso típico | Cómo encajaría Spark de Synapse | Alternativa | Lo que pesa |
|---|---|---|---|
| Aplanar eventos exportados (p. ej. un export de DynamoDB) | S3 → ADLS Gen2 (pipeline o AzCopy); notebook PySpark convierte JSON a Delta particionado por fecha | Glue/Athena en AWS; notebook de Fabric | Spark cobra por vCore-hora con mínimo 3 nodos; para poco volumen sobra |
| Indicadores agregados por cliente o grupo | Job definition programada que escribe tablas Delta de una lake database; serverless SQL o Power BI las leen | Fabric lakehouse + Direct Lake | Las tablas Delta en serverless están en vista previa |
| Preparar datos para análisis o evaluación de modelos | Notebook con datos seudonimizados | Notebook local con datos sintéticos | Datos personales: seudonimizar antes de salir de AWS |

## Buenas prácticas (resumen; cada una con su URL en `references/practicas.md`)

1. **Runtime 3.5: Spark 3.5.5, Python 3.11 y Delta Lake 3.2.1.** La meta-descripción de Learn dice Python 3.10
   (heredada del 3.4); manda la tabla. **Java en conflicto:** Learn dice 17; las release notes oficiales dicen
   11.0.33. Compilar jars con target Java 11 hasta aclararlo. (P1, P1b; detalle en delta-metastore A)
2. **Librerías de producción en el pool, no en la sesión.** `%pip`/`%conda` están deshabilitados en pipelines. Pool:
   `requirements.txt` con versión exacta o `environment.yml`; tope de instalación 50 min. Privados: workspace
   packages (`.whl`, `.jar`, `.tar.gz` de R). (P2)
3. **Workspace packages o ruta de ADLS, nunca ambos en el mismo pool**: si hay los dos, solo se instalan los del
   workspace. No dos paquetes con el mismo nombre: borrar y subir la versión nueva. (P3)
4. **Automatizar paquetes**: `New-AzSynapseWorkspacePackage` + `Update-AzSynapseSparkPool -PackageAction Add|Remove`;
   REST `big-data-pools/create-or-update` con `customLibraries` o `libraryRequirements`. (P4)
5. **Con DEP no se instala de PyPI ni Conda**: todo como workspace package. (P5)
6. **`%%configure` en la primera celda** si el notebook va a pipeline; `mssparkutils.notebook.run` lo ignora y `%run`
   lo ejecuta. (P6)
7. **`%run`**: ruta absoluta o nombre, sin recursión, profundidad 5, parámetros solo int/float/bool/string, notebook
   publicado. (P7)
8. **Parámetros**: celda marcada como parameter cell; nombres con letra ASCII o `_` y solo letras, dígitos y `_`.
9. **Spark job definition = JSON compatible con Livy**: `targetBigDataPool`, `requiredSparkVersion` (`"3.5"`),
   `language`, `jobProperties` (`file`, `className`, `args`, `jars`, `pyFiles`, `conf`, memoria, cores,
   `numExecutors`). Archivo principal en ADLS. Versionar sin secretos. (P9)
10. **Delta**: optimize write apagado por defecto; `OPTIMIZE` y `OPTIMIZE ... ZORDER BY` los recomienda el Spark
    Advisor; Synapse no tiene V-Order. La retención por defecto de `VACUUM` no está documentada en Synapse (**POR
    VERIFICAR**): fijar `RETAIN <n> HOURS` en cada llamada y probar antes con `DRY RUN`. (P10-P12)
11. **Lake database se crea desde Spark** (`CREATE DATABASE`) o con el database designer, nunca desde serverless.
    Tablas Parquet, CSV y Delta se sincronizan a serverless con retraso, en minúsculas; Delta en serverless es vista
    previa. (P13, P14)
12. **Credenciales por linked service y Key Vault**, nunca en el notebook. `mssparkutils.credentials.getSecret`.
    Desde el código Spark solo la identidad system-assigned; la UAMI sirve para ejecutar actividades de notebook o SJD
    de un pipeline, vía credential. (P18, P19)
13. **Dynamic allocation reserva `maxExecutors`** aunque no los use; se cobra lo usado, pero la reserva puede encolar
    jobs o dar `workspace capacity exceeded`. (P17)
14. **Cuota de vCores por workspace** repartida entre usuario y data flows; el valor depende de la suscripción y se
    sube con solicitud de cuota "Apache Spark (vCore) per workspace". (P24)
15. **S3: no hay página oficial para leerlo desde Spark.** Lo documentado es copiar S3 → ADLS (pipeline con el
    conector Amazon S3, o AzCopy servidor a servidor); los dos usan access key, sin rol IAM ni OIDC. **Con DEP, Spark
    no llega a S3**: los managed private endpoints solo apuntan a servicios de Azure. El runtime trae `hadoop-aws`
    3.3.4, pero la configuración S3A sigue **POR VERIFICAR**. Si el rol IAM por OIDC es requisito, Fabric sí lo admite
    (ver `msft-fabric`). (P20, P26; detalle en seguridad-datos-externos S6)
16. **Logs a Log Analytics por Log Ingestion API solo con certificado** del service principal en Key Vault, leído
    por linked service (Opción 3). El secreto desde Key Vault no está soportado; nunca `secret` en texto plano. (P22)
17. **Migrar a Fabric = reescribir, no copiar**: `mssparkutils` → `notebookutils`, linked services → Connections o
    librerías, workspace packages → environments. El destino es Fabric Runtime 2.0, GA y default (Spark 4.1, Delta 4.2,
    Scala 2.13): recompilar los jars y probar la lectura de las tablas. (P25, P27)

## Cuotas, límites y costos que importan aquí

Precio por vCore-hora, tamaños de nodo y versiones: ver `azure-synapse` (no se repiten).

| Dato | Valor | Fuente |
|---|---|---|
| Jobs simultáneos / en cola por pool | 50 / 200; activos 250 por pool y 1 000 por workspace | concurrency-limits-spark-pools |
| Throttling API | crear sesión 2/s y batch 2/s por workspace; lecturas 200/s; 429 → respetar `Retry-After` | concurrency-limits-spark-pools |
| Payload de Livy | 100 kB por solicitud | concurrency-limits-spark-pools |
| Cuota de vCores del workspace | Por defecto, distinta según tipo de suscripción; mitad usuario, mitad data flows. Cifra **POR VERIFICAR** | apache-spark-concepts |
| Instalación de librerías en pool | máx. 50 min | apache-spark-azure-portal-add-libraries |
| Vida de un job batch o streaming | 7 días | apache-spark-overview |
| Arranque de instancia | ~2 min (< 60 nodos), ~5 min (> 60); concepts dice ~3 min para 20 Medium | overview / concepts |
| Auto-pause | 5 min tras el último job por defecto; configurable, mínimo 5 min | apache-spark-overview · comparison-between-fabric-and-azure-synapse-spark |
| Timeout de sesión de notebook | Se ajusta en Configure session; default **POR VERIFICAR** (sin página oficial) | apache-spark-development-using-notebooks |
| Autoscale | 3 a 200 nodos; sube tras 1 min de presión, baja tras 2 min; cambio en 1-5 min; sin cargo extra | apache-spark-autoscale |
| Intelligent Cache | Apagada por defecto; 20 % del disco reservado a shuffle | apache-spark-intelligent-cache-concept |
| Grafo del history server | < 500 etapas por defecto | apache-spark-history-server |
| Transferencia S3 → Azure | Entrada a Azure gratis; salida de `us-east-1`: 100 GB/mes gratis, luego 0,09 USD/GB hasta 10 TB (ver `msft-fabric` 10c) | azure bandwidth pricing · AWS Price List API |

## Antipatrones y errores frecuentes

- Pegar `client_secret`, claves de S3, la clave de Log Analytics o SAS en una celda o en `spark.conf` literal. En su
  lugar: `getSecret` en ejecución, sin imprimir el valor. El notebook de exportación de SJD de
  `microsoft/fabric-migration` lo hace mal: no copiarlo.
- Copiar los 5 ejemplos oficiales con secretos en `spark.conf` o en la Spark configuration (`ClientCredsTokenProvider`,
  `ConfBasedSASProvider`, Opción 1 de Log Analytics legacy, Opción 1 de Log Ingestion, emitter a Storage
  con `.secret`). En su lugar: las alternativas de seguridad-datos-externos S3b.
- `%pip install` en un notebook de pipeline (falla) o `%%sh pip install` (no equivale). En su lugar: librería en el
  pool.
- `%%configure` fuera de la primera celda en pipeline, o esperar que `notebook.run` lo respete. En su lugar: primera
  celda, y `%run` si el hijo necesita su propia configuración.
- `sys.exit()` para terminar: deja la sesión viva. En su lugar: `mssparkutils.session.stop()` o `notebook.exit()`.
- Borrar un notebook creyendo que cancela sus jobs. En su lugar: cancelarlos en Monitor.
- Mezclar workspace packages y la carpeta `libraries/python/` de ADLS en el mismo pool. En su lugar: elegir uno.
- `maxExecutors` alto "por si acaso": reserva capacidad y bloquea a otros. En su lugar: acotarlo por job.
- Crear objetos SQL en `dbo` de una lake database (reservado) o esperar ver al instante una tabla recién creada. En su
  lugar: esquema propio y esperar la sincronización.
- `VACUUM` con retención corta sin revisar time travel ni lectores concurrentes. En su lugar: retención explícita por
  tabla y `DRY RUN` antes.
- Consultar tablas externas de Spark desde dedicated SQL pool (no están ahí). En su lugar: serverless o `synapsesql`.
- Proponer lectura directa de S3 en un workspace con DEP. En su lugar: ingesta S3 → ADLS fuera del workspace.
- Recomendar conectores de terceros no documentados al dedicated pool. En su lugar: el conector oficial (S7).

## Checklist de revisión

- [ ] Pool en runtime 3.5 (ver `azure-synapse`); código probado con Python 3.11 y Delta 3.2.1.
- [ ] Jars de Scala/Java compilados con target Java 11 (conflicto 17 vs 11.0.33 sin resolver).
- [ ] Librerías de producción en el pool con versión exacta; nada de `%pip` en notebooks de pipeline.
- [ ] `grep` sin aciertos de secretos literales en notebooks, SJD, `conf` y Apache Spark configurations; todo vía
      linked service a Key Vault.
- [ ] La identidad del workspace (o la del pipeline) tiene Storage Blob Data Contributor solo donde hace falta, Get de
      secretos y, si hay Log Ingestion, lectura de certificados en Key Vault.
- [ ] `%%configure` en la primera celda; parámetros con nombres válidos; `%run` con rutas absolutas.
- [ ] Cada tabla Delta con plan de mantenimiento: optimize write u OPTIMIZE programado, y retención de VACUUM escrita.
- [ ] Lake database creada desde Spark; objetos SQL propios en un esquema que no sea `dbo`.
- [ ] Dynamic allocation con `maxExecutors` acotado; cuota de vCores del workspace conocida.
- [ ] Logs por Log Ingestion API con certificado (Opción 3); emitter a Storage con secreto en Key Vault; con DEP,
      managed private endpoint a AMPLS o Storage.
- [ ] Ruta S3 → ADLS decidida y compatible con DEP; credenciales de S3 en Key Vault con rotación definida.
- [ ] Datos personales seudonimizados antes de salir de AWS; datos sintéticos en desarrollo.
- [ ] Si se migra a Fabric: inventario de `mssparkutils`, `getSecretWithLS`, `TokenLibrary`, `synapsesql`, linked
      services, workspace packages y código .NET (monitoreo-limites M8).

## Probar sin cuenta de Azure

- Escribir PySpark contra Spark local con Delta (misma API) y datos sintéticos (nunca datos reales); validar
  `requirements.txt` con versiones exactas; validar JSON de SJD contra el esquema REST; usar `dummy-notebookutils` de
  PyPI (solo para el IDE, no ejecuta) o mocks de mssparkutils en pruebas.
