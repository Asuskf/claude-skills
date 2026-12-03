# Notebooks, Spark job definitions y librerías

Leído el 2026-11-26. Formato: regla, porqué, fuente.

## A. Notebooks

### A1. Lenguajes y magics
- Lenguajes: PySpark, Spark (Scala), Spark SQL, .NET Spark (C#) y SparkR. Magics de celda de lenguaje: `%%pyspark`,
  `%%spark`, `%%sql`, `%%csharp`, `%%sparkr`.
- Las variables no cruzan lenguajes: pasar datos con `createOrReplaceTempView` y leer con `spark.sql` en la otra celda.
- `spark` y `sc` se crean solos; no reasignarlos.
- Otros magics: `%lsmagic`, `%time`, `%timeit`, `%history`, `%run`, `%load`; de celda `%%time`, `%%timeit`,
  `%%capture`, `%%writefile`, `%%html`, `%%configure`.
- En pipelines solo valen `%%pyspark`, `%%spark`, `%%csharp` y `%%sql`, más la excepción de `%%configure` si va en
  la primera celda (ver A2).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-development-using-notebooks

### A2. `%%configure`
- Regla: ponerlo en la **primera celda** si el notebook corre en pipeline; si no, el run falla.
- Cuerpo JSON estilo Livy: `driverMemory`, `driverCores`, `executorMemory`, `executorCores`, `jars`, `conf`. La
  página recomienda igualar driver y executor. Memorias sugeridas 28g, 56g, 112g, 224g, 400g, 472g; cores 4, 8, 16,
  32, 64, 80.
- En `conf` no funcionan `spark.driver.cores`, `spark.executor.cores`, `spark.driver.memory`,
  `spark.executor.memory` ni `spark.executor.instances`: van en los campos propios.
- Parametrizable desde pipeline con `{"activityParameterName": ..., "defaultValue": ...}`.
- `mssparkutils.notebook.run` **ignora** `%%configure`; `%run` sí lo ejecuta.
- Si falla en pipeline, reproducir la celda en modo interactivo para ver el error.
- Fuente: misma.

### A3. `%run`
- Comparte variables con el llamador. Ruta absoluta o nombre (no relativa). Anidamiento sí, recursión no;
  profundidad máxima 5. Parámetros solo int, float, bool y string, sin sustitución de variables. El notebook
  referenciado debe estar publicado, salvo que se active la referencia a no publicados.
- Fuente: misma.

### A4. Parámetros
- Regla: marcar la celda con "Toggle parameter cell"; la actividad de notebook del pipeline la sobreescribe con
  "Base parameters".
- Nombres: empiezan por letra ASCII o `_`; luego letras, dígitos o `_` (nada de guiones, espacios ni puntos). Igual
  en `run`/`runMultiple`.
- Fuente: misma y https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/microsoft-spark-utilities

### A5. mssparkutils (`from notebookutils import mssparkutils`)
- `fs`: `cp`, `mv`, `ls`, `mkdirs`, `put`, `head`, `append`, `rm` (recurse False por defecto). `fastcp` figura solo
  para 3.3 y 3.4: en 3.5 **POR VERIFICAR**.
- `notebook.run(ruta, timeoutSeconds, params)` devuelve el valor de `exit` y enlaza un snapshot.
- `notebook.runMultiple`: DAG en JSON con `name`, `path`, `timeoutPerCellInSeconds` (defecto 90), `retry`,
  `retryIntervalInSeconds`, `dependencies`. Comparte la sesión y su cómputo. La página lo da para 3.3 y 3.4; en 3.5
  **POR VERIFICAR**.
- `notebook.exit(valor)`: en interactivo lanza excepción y deja la sesión viva; en pipeline devuelve el valor y
  detiene la sesión.
- `session.stop()` libera recursos; no usar `sys.exit`.
- `env`: `getUserName`, `getJobId`, `getWorkspaceName`, `getPoolName`, etc. Runtime context: `notebookname`,
  `pipelinejobid`, `activityrunid` (vacíos en interactivo). Úsalos como identificador de correlación en los logs.
- Las utilidades de notebook no aplican a Spark job definitions; C# no soportado.
- No soportado: usar MSSparkUtils desde varios procesos Python en el mismo driver (incluye `pytest-xdist`).
- Desarrollo local: `dummy-notebookutils` (PyPI), solo para el IDE.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/microsoft-spark-utilities

### A6. Sesiones
- Configure session: timeout, número y tamaño de executors; reiniciar la sesión para aplicar (se pierden variables).
  Valor por defecto del timeout: **POR VERIFICAR** (no hay página oficial; solo blogs y foros con cifras distintas).
- Borrar un notebook no cancela sus jobs: cancelarlos en Monitor.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-development-using-notebooks

## B. Spark job definitions (SJD)

### B1. Campos
- Studio: nombre, archivo principal (PySpark `.py`; Scala/Java `.jar` + clase principal; .NET `.zip` + ejecutable
  principal), argumentos separados por espacio, archivos de referencia, pool, versión de Spark, executors, tamaño de
  executor y driver, configuración de Spark. Se publica para guardar.
- Requisito: Storage Blob Data Contributor en el sistema de archivos ADLS Gen2 usado.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-job-definitions

### B2. Formato JSON (REST y import/export)
- `PUT {endpoint}/sparkJobDefinitions/{nombre}?api-version=2020-12-01`, endpoint
  `https://<workspace>.dev.azuresynapse.net`. Cabecera `If-Match` con ETag para actualizar.
- `properties`: `description`, `folder.name`, `targetBigDataPool {referenceName, type: BigDataPoolReference}`,
  `requiredSparkVersion`, `language`, `targetSparkConfiguration`, `jobProperties`.
- `jobProperties`: `name`, `file`, `className`, `args[]`, `jars[]`, `pyFiles[]`, `files[]`, `archives[]`, `conf{}`,
  `driverMemory`, `driverCores`, `executorMemory`, `executorCores`, `numExecutors`.
- Es compatible con Livy: se pueden añadir otras propiedades de Livy al JSON e importarlo desde Studio.
- Solo `properties` es obligatorio; `language` es string sin valores enumerados en el esquema. El ejemplo oficial usa
  `"requiredSparkVersion": "3.3"` (deprecado): usar `"3.5"`.
- Regla: versionar el JSON sin secretos; `conf` nunca lleva credenciales.
- Fuente: https://learn.microsoft.com/en-us/rest/api/synapse/data-plane/spark-job-definition/create-or-update-spark-job-definition
  y la página B1.

### B3. SJD en pipelines
- La actividad Spark job definition ejecuta una SJD existente; los campos que se llenen (archivo, argumentos,
  executors) sobreescriben los de la SJD. Dato tomado de un resultado de búsqueda, página no leída completa:
  **POR VERIFICAR**.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/quickstart-transform-data-using-spark-job-definition

## C. Librerías

### C1. Tres niveles
- Default del runtime (Anaconda + librerías comunes; lista en las release notes de GitHub de
  `microsoft/synapse-spark-runtime`), pool (todos los notebooks y jobs del pool) y sesión (solo ese notebook).
- No se puede cambiar la versión de Spark, Python, Scala/Java, .NET ni R.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-azure-portal-add-libraries

### C2. Pool
- Regla: producción y pipelines en el pool. `requirements.txt` estilo `pip freeze` con versión exacta, o
  `environment.yml` (canales defaults y conda-forge, sección pip).
- Un job de sistema instala y cachea; si falla, vuelve al estado previo. Logs en Monitor:
  `SystemReservedJob-LibraryManagement`. Tope de 50 min por actualización (fuente:
  https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-azure-portal-add-libraries).
- "Force new settings" termina todas las sesiones activas del pool.
- Paquetes grandes alargan el arranque.
- Con DEP no se instala desde PyPI ni Conda: subir dependencias como workspace packages.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-pool-packages

### C3. Workspace packages (privados)
- `.whl` (Python), `.jar` (Scala/Java), `.tar.gz` (R). Manage > Workspace packages, subir y asignar al pool.
- Alternativa: carpeta del almacenamiento primario
  `abfss://<fs>@<cuenta>.dfs.core.windows.net/synapse/workspaces/<ws>/sparkpools/<pool>/libraries/python/`
  (requiere Storage Blob Data Contributor u Owner).
- **No combinar** ambos en un pool: solo se instalan los workspace packages, y tras usarlos ya no se puede usar la
  ruta de storage en ese pool.
- No tener dos paquetes con el mismo nombre: borrar y subir la versión nueva.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-workspace-packages

### C4. PowerShell y REST (CI/CD)
- Subir: `New-AzSynapseWorkspacePackage -WorkspaceName <ws> -Package .\pkg.whl`.
- Asignar: `Update-AzSynapseSparkPool -WorkspaceName <ws> -Name <pool> -PackageAction Add -Package $package`.
- Quitar: `-PackageAction Remove`; quitar todos: `Get-AzSynapseSparkPool ... | Update-AzSynapseSparkPool
  -PackageAction Remove -Package $pool.WorkspacePackages`.
- REST de librerías del workspace: data-plane `library`. Pool: `big-data-pools/create-or-update` con
  `customLibraries` (name, path, containerName, uploadedTimestamp, type) o `libraryRequirements` (content, filename).
- Ojo: actualizar con el cmdlet un pool con librerías propias al cambiar de runtime no está soportado (ver
  `azure-synapse`, practicas.md E1b).
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-packages-outside-ui

### C5. Sesión
- Para iterar. `%pip`/`%conda` en la primera celda (el intérprete se reinicia); requiere habilitar session packages
  en el pool. Se instalan en driver y workers, con precedencia sobre el pool; no persisten.
- Deshabilitados en pipeline. No usar `%%sh pip install`.
- `%conda` no soporta create, clean, compare, activate, deactivate, run, package.
- Wheel privado en sesión: `mssparkutils.fs.mount(abfss, punto, {"linkedService": ...})` y `%pip install` de la ruta.
- Java/Scala de sesión: `%%configure -f` con `spark.jars` en `abfss://`.
- La página advierte que la estabilidad de librerías de sesión no está garantizada.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-manage-session-packages

### C6. Log4j
- Los runtimes quitaron clases peligrosas de Log4j 1.2.17 (JMSAppender, SocketServer, etc.). Si una app las usa,
  instalar un Log4j seguro por gestión de librerías; no reintroducir 1.2.17.
- Fuente: https://learn.microsoft.com/en-us/azure/synapse-analytics/spark/apache-spark-version-support
