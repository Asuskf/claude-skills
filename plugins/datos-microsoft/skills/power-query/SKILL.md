---
name: power-query
description: Especialista en Power Query y M en Excel, Power BI, dataflows, Fabric y Power Platform. Úsala para conectar a orígenes, transformar y combinar datos, escribir o revisar M, conseguir y comprobar el plegado de consultas, acelerar consultas lentas, diagnosticar errores de tipos, de privacidad y del firewall, y diseñar dataflows (staging, refresco incremental, gateway, licencias). Se dispara con "Power Query", "lenguaje M", "editor avanzado", "query folding", "no pliega", "View Native Query", "Value.NativeQuery", "Formula.Firewall", "niveles de privacidad", "combinar archivos", "merge o append", "fuzzy merge", "unpivot", "try otherwise", "parámetros de Power Query", "Table.Buffer", "mi consulta se ejecuta varias veces", "Query Diagnostics", "dataflow", "refresco incremental del dataflow", "ODBC a ADBC", "conector personalizado", "The key didn't match any rows". El modelo y los modos de Power BI están en `power-bi`; DAX en `dax`; costos de Dataflow Gen2 en `msft-fabric`.
---

# Power Query

Lo esencial está aquí. Detalle, ejemplos y la fuente de cada dato en `references/practicas.md`; páginas leídas en
`references/fuentes.md` (2026-12-02). Las fuentes se citan con la ruta tras `https://learn.microsoft.com/en-us/power-query/`.
Lo que la doc no dice o contradice está marcado **POR VERIFICAR** en practicas §12.

Cuándo leer `practicas.md`: dónde corre y qué es solo Online (§1); buenas prácticas oficiales (§2); conectar,
ADBC y conectores propios (§3); plegado y cómo comprobarlo, consultas nativas (§4); rendimiento y Query Diagnostics
(§5); tipos, errores, funciones y parámetros (§6); combinar y transformar (§7); privacidad, firewall y seguridad
(§8); dataflows (§9); límites de Online (§10); problemas comunes (§11).

Skills vecinas: **`power-bi`** cubre el modelo, los modos (Import, DirectQuery), el gateway hacia AWS y su propio
`references/power-query.md` con casos de Power BI; **`dax`**, el lenguaje DAX; **`msft-fabric`**, Dataflow Gen2
(costos en CU), OneLake y capacidad.

## Contexto del proyecto

Si el repositorio en el que trabajas tiene `docs/skills/power-query.md`, léelo antes de aplicar esta skill: ahí
están cómo lo usa ese proyecto, sus reglas, su checklist propio y sus brechas. Lo del proyecto manda sobre lo
genérico.

## Cómo trabajar una consulta

1. **Saber dónde corre** (Desktop u Online, qué producto): conectores, autenticación y herramientas cambian (§1).
2. **Conectar con el conector específico**; credenciales y nivel de privacidad desde el principio (§3, §8).
3. **Filtrar y quitar columnas primero**, con pasos que plieguen; lo que no pliega (p. ej. *Capitalize Each Word*)
   al final. En orígenes SQL ordenar sí pliega, y va antes de *Keep top rows* (§2, §4).
4. **Comprobar el plegado** en cada paso: indicadores o query plan en Online, *View Native Query* en Desktop (§4.1).
5. **Fijar tipos** a mano y revisar errores con el perfilado sobre todo el conjunto (§6, §7).
6. **Probar el refresco completo**, no solo la vista previa: la vista previa usa pocas filas y caché.

## Reglas que más fallan

1. **Un paso que no pliega corta el plegado de los pasos que dependen de él.** Poner primero lo que pliega. Hay
   excepciones poco comunes (quitar la columna afectada lo recupera) y el motor puede reordenar pasos. (fuente:
   `step-folding-indicators`, `query-plan`, `query-folding-examples`)
2. **Keep bottom rows no pliega en SQL Server**; invertir el orden y usar *Keep top rows*. (fuente:
   `query-folding-examples`)
3. **CSV y Excel nunca pliegan**: filtrar pronto igual reduce el trabajo local. (fuente: `query-folding-basics`)
4. **Tipos detectados con 200 filas**: fijarlos a mano y convertir fechas *Using locale*. (fuente: `data-types`,
   `common-issues`)
5. **`Formula.Firewall`**: una partición no puede acceder a un origen y referenciar otra consulta o paso a la vez
   (algunos productos relajan esta regla); el otro error es mezclar en una partición niveles de privacidad
   incompatibles. Juntar esos pasos; no apagar los niveles de privacidad. (fuente:
   `data-privacy-firewall`, `privacy-levels`)
6. **Una consulta referenciada se vuelve a evaluar** por cada consulta que la usa (en la nube, sin caché
   compartida). (fuente: `multiple-queries`)
7. **Expandir una columna relacionada** que llega como registro (el caso de la doc: listas de SharePoint) llama al
   origen una vez por fila: cargar la tabla aparte y hacer *Merge*. (fuente: `optimize-expanding-table-columns`)
8. **Append alinea por nombre de columna**, no por posición. (fuente: `append-queries`)
9. **Quitar duplicados distingue mayúsculas** y no asegura la primera fila; tras agrupar o unir el orden no se
   garantiza. (fuente: `working-with-duplicates`, `common-issues`)
10. **Unpivot columns** y **Unpivot other columns** incluyen las columnas nuevas al refrescar; **Unpivot only
    selected columns** no: usarlo solo si deben quedar fuera. (fuente: `unpivot-column`, `best-practices`)
11. **Consultas nativas con aprobación activa** y sin concatenar texto de parámetros. (fuente:
    `security-best-practices-power-query`)
12. **Las credenciales no viajan** al copiar una consulta ni en una plantilla `.pqt`. (fuente: `share-query`,
    `power-query-template`)

## Elegir la herramienta

| Necesitas | Usa | Ojo |
|---|---|---|
| Saber si un paso pliega | Indicadores o query plan (Online); *View Native Query* (Desktop) | *Might fold* se decide al ejecutar |
| SQL propio que siga plegando | `Value.NativeQuery(..., null, [EnableFolding = true])` | Solo algunos conectores (Redshift, BigQuery, PostgreSQL, Snowflake, SQL Server...) |
| Valor alternativo ante error | `try ... otherwise` o `try ... catch` | `try` devuelve `HasError`, `Value`, `Error` |
| Reutilizar una transformación | Función personalizada | En *Combine files*, editar la consulta de ejemplo |
| Valores que cambian por entorno | Parámetro con tipo | Los de lista solo en Online |
| Cruzar textos parecidos | Fuzzy merge (umbral 0,80) | Solo texto; tabla de transformación `From`/`To` |
| Encontrar el paso lento | Query Diagnostics, *Exclusive duration* | Apagarlo después: guarda rutas y parámetros |
| Evitar lecturas repetidas | `Table.Buffer` | Fuerza leer todos los datos en memoria: riesgo de quedarse sin memoria; no contar con plegado después |
| Capas en dataflows | Staging + transformación (computed tables) | En Power BI, computed y linked tables solo en Premium; en Power Apps, computed con analíticos y las linked referenciadas ya retiradas |
| Cargar solo lo nuevo | Refresco incremental | Columna DateTime inmutable; Premium en Power BI; en Power Apps depende del plan y del tipo (practicas §9.2) |

## Límites que importan

| Qué | Valor | Fuente |
|---|---|---|
| Inferencia de tipos | 200 primeras filas | `data-types` |
| Perfilado | 1.000 filas salvo "entire data set" | `data-profiling-tools` |
| Columna desde ejemplos | 100 primeras filas | `column-from-example` |
| Navigator en Desktop | 10.000 objetos | `get-data-experience` |
| Edición en Online | 1.000 evaluaciones/hora; 10 min por consulta | `power-query-online-limits` |
| Dataflow | 50 tablas; script mashup de 512 KB; contenedor de 1 GB / 6 GB | `power-query-online-limits` |
| Refresco incremental | 50 particiones por consulta, 150 por dataflow | `dataflows/create-use` |
| Dataflows en Power Apps | 48 refrescos por día; 24 h por refresco; 4 h por consulta | `dataflows/what-licenses-do-you-need-in-order-to-use-dataflows` |
| Gateway para dataflows | Empresarial; últimas 6 versiones | `dataflows/using-dataflows-with-on-premises-data` |

## Antipatrones

| No hagas | Haz en su lugar |
|---|---|
| ODBC genérico existiendo conector propio del origen | El conector específico |
| `Text.Proper` u otro paso que no pliega antes de filtrar | Filtrar y quitar columnas primero |
| Ordenar y luego *Keep bottom rows* | Invertir el orden y *Keep top rows* |
| Dejar el tipo que detectó solo | Fijarlo a mano, con locale si son fechas |
| *Ignore privacy levels* para callar `Formula.Firewall` | Reestructurar las consultas |
| Expandir una columna relacionada de navegación | Cargar la tabla aparte y *Merge* |
| Armar SQL concatenando parámetros | Pasos que plieguen o `Value.NativeQuery` con texto fijo |
| *Unpivot only selected columns* cuando deben entrar columnas nuevas | *Unpivot columns* o *Unpivot other columns* |
| Un dataflow que extrae y transforma todo | Staging y transformación separados |
| Columna de fecha que cambia como filtro incremental | Columna DateTime inmutable |
| Dejar Query Diagnostics encendido | Apagarlo al terminar |

## Checklist de revisión

- [ ] Conector específico; credenciales y nivel de privacidad correctos en cada origen.
- [ ] Filtros y selección de columnas al principio; el plegado comprobado paso a paso.
- [ ] Tipos fijados a mano, fechas con locale; ninguna columna *Any* en la salida.
- [ ] Errores de celda tratados o explicados; sin `Formula.Firewall` ni privacidad ignorada.
- [ ] Sin columnas relacionadas expandidas fila a fila ni consultas referenciadas que lean el origen varias veces.
- [ ] Parámetros con tipo para servidor y base; funciones para lo repetido.
- [ ] Consultas nativas con texto fijo y aprobación activa.
- [ ] Dataflows: staging separado, *Enable load* apagado en intermedias, incremental con DateTime inmutable, gateway
      empresarial al día.
- [ ] Probado con refresco completo, no solo con la vista previa.
