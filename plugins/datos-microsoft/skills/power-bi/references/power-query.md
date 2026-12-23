# Power Query / M: Power BI

Lo general de Power Query y M vive en la skill `power-query`; si algo difiere, manda `power-query`.

Cada práctica: regla, porqué, cómo aplicaría y fuente. Leídas el 2026-11-26. Origen candidato de los ejemplos: vistas de solo lectura en Aurora PostgreSQL, por gateway (ver
`practicas.md` C1-C5). El conector PostgreSQL y el refresco incremental siguen en `practicas.md` (C5 y B2).

## P. Fundamentos

### P1. Qué es y dónde corre
- Regla: tratar Power Query como el ETL del modelo; las transformaciones no tocan el origen. Hay dos experiencias:
  Desktop (Power BI Desktop, Excel) y Online (dataflows, Fabric). Conectores y autenticación pueden diferir por host.
- Porqué: que un conector diga "Power Query Online" no implica que esté en todos los hosts, ni que sirva sin gateway.
  Los requisitos del conector mandan sobre las instrucciones genéricas.
- Fuente: https://learn.microsoft.com/en-us/power-query/power-query-what-is-power-query

### P2. Query folding: que el origen haga el trabajo
- Regla: poner primero los pasos plegables (filtrar filas, quitar columnas, agrupar) y después los que rompen el
  plegado. Ordenar descendente + "Keep top rows" en vez de "Keep bottom rows".
- Porqué: el plegado solo ocurre después del paso de acceso a datos; un paso que no pliega rompe el plegado de los
  siguientes (los anteriores siguen plegados). En el ejemplo oficial con 3,6 M de filas: sin plegado 361 s, parcial
  184 s, completo 31 s. Orígenes sin motor (CSV, Excel) no pliegan.
- Obligatorio: en DirectQuery y Dual la consulta **debe** plegar. En el refresco incremental, el filtro por
  `RangeStart`/`RangeEnd` debe llegar al origen, plegado o dentro del SQL nativo (P4).
- Aplica cuando el origen es PostgreSQL (pliega): filtrar por `tenant_id` y por fecha antes de cualquier columna
  personalizada.
- Fuente: https://learn.microsoft.com/en-us/power-query/query-folding-basics ·
  https://learn.microsoft.com/en-us/power-query/query-folding-examples ·
  https://learn.microsoft.com/en-us/power-bi/guidance/power-query-folding

### P3. Verificar el plegado
- Regla: en Desktop, "View Native Query" (si sale deshabilitado en un paso que suele permitirlo, ese paso rompió el
  plegado); en Online, indicadores por paso (Folding, Not folding, Might fold, Opaque, Unknown) y query plan; en
  ambos, Query Diagnostics (la última consulta enviada al origen).
- Porqué: el indicador no es secuencial: "not folding" seguido de "folding" significa que hasta ese paso sí pliega.
- Fuente: https://learn.microsoft.com/en-us/power-query/step-folding-indicators ·
  https://learn.microsoft.com/en-us/power-query/query-diagnostics-folding

### P4. SQL nativo solo con parámetros y cuenta de solo lectura
- Regla: si un paso no pliega, preferir una vista en el origen; si hace falta SQL nativo, `Value.NativeQuery` con
  parámetros, nunca concatenando texto que venga de fuera (el ejemplo oficial de refresco incremental sí concatena
  `RangeStart` y `RangeEnd`, ya convertidos). Dejar activa la aprobación de consultas nativas.
- Porqué: cualquier sentencia válida se ejecuta. En DirectQuery el SQL nativo debe ser un `SELECT` sin CTE ni
  procedimientos. Sin `[EnableFolding = true]`, nada pliega después del SQL nativo; PostgreSQL y otros conectores lo
  admiten (skill `power-query`, §4.2). El refresco incremental admite SQL nativo si `RangeStart` y `RangeEnd` van dentro
  de la consulta; con datos en tiempo real (DirectQuery) debe plegar. Ojo: la guía `power-query-folding` dice que
  no puede. Las dos páginas se contradicen; aquí se sigue la de refresco incremental porque trae un ejemplo completo.
  Comprobarlo con la traza del origen.
- Aplica cuando el origen es Aurora PostgreSQL: lógica en vistas (`analytics.v_ventas`), usuario `pbi_lectura` sin permisos de escritura
  (consultas parametrizadas, nunca SQL concatenado).
- Fuente: https://learn.microsoft.com/en-us/power-bi/connect-data/incremental-refresh-overview (2026-12-22) ·
  https://learn.microsoft.com/en-us/power-bi/guidance/power-query-folding ·
  https://learn.microsoft.com/en-us/power-query/security-best-practices-power-query

## R. Parámetros y reutilización

### R1. Parámetros con tipo
- Regla: parámetros (`Manage Parameters`) para servidor, base y rangos; siempre con tipo; "Required" si no tienen
  sentido vacíos. Valores sugeridos: cualquier valor, lista o una consulta que devuelva lista.
- Porqué: un parámetro cambia el argumento de varios pasos o de una función a la vez. La lista sugerida no obliga:
  se puede escribir otro valor. Los parámetros multivalor (tipo List, con filtros In / Not in) solo existen en Power
  Query Online.
- Aplica cuando hay varios entornos: `PgServidor` y `PgBase` como parámetros para apuntar el mismo PBIP a dev y prod (y reglas de parámetro en
  deployment pipelines); `RangeStart`/`RangeEnd` para el incremental (practicas B2).
- Fuente: https://learn.microsoft.com/en-us/power-query/power-query-query-parameters

### R2. Consultas referenciadas no se reutilizan
- Regla: referenciar evita duplicar lógica, pero cada consulta que referencia vuelve a ejecutar la referenciada.
  Si el origen es caro, poner una capa intermedia (Dataflow Gen2, o dataflow legacy con Pro/PPU sin Fabric).
- Porqué: en el ejemplo oficial la base se ejecuta tres veces; `Table.Buffer` no lo evita (vive en una ejecución).
- Aplica cuando el origen es una base con pausa (p. ej. Aurora Serverless v2 a 0 ACU): cada lectura la despierta; menos consultas al origen = menos tiempo despierta.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/power-query-referenced-queries

### R3. Vista previa en segundo plano
- Regla: con muchas consultas en Import, desactivar "Allow data preview to download in the background" (por archivo).
- Porqué: Power Query guarda hasta 1 000 filas de vista previa por consulta y puede alargar el refresco en Desktop.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/power-query-background-refresh

## S. Privacidad y seguridad

### S1. Niveles de privacidad, sin Fast Combine
- Regla: asignar nivel a cada origen (Private, Organizational, Public); no activar "Ignore the Privacy Levels" (Fast
  Combine). None solo en desarrollo controlado.
- Porqué: el Data Privacy Firewall impide que el plegado envíe datos de un origen a otro. Private no se pliega hacia
  ningún otro origen; solo Public+Public u Organizational+Organizational comparten en ambos sentidos. Fast Combine
  puede exponer datos sensibles y además no lo respeta el servicio para modelos semánticos.
- Aplica cuando se combinan orígenes: la base de la app como Organizational (o Private si se mezcla con un origen externo). Nunca combinar datos
  personales con una API pública en la misma consulta.
- Fuente: https://learn.microsoft.com/en-us/power-query/privacy-levels

### S2. Errores Formula.Firewall
- Regla: si aparece "references other queries or steps, so it may not directly access a data source", unir acceso y
  referencia en una sola consulta o un solo paso, en vez de apagar el firewall.
- Porqué: una partición puede acceder a orígenes compatibles o referenciar otras particiones, no ambas cosas. Los
  parámetros simples no rompen particiones.
- Fuente: https://learn.microsoft.com/en-us/power-query/data-privacy-firewall

### S3. Buenas prácticas de seguridad del conector
- Regla: conexión cifrada siempre ("Use Encrypted Connection"); no desactivar la revocación de certificados; Entra ID
  cuando exista; mínimo privilegio; conectores no certificados bloqueados; R y Python solo con scripts de confianza.
- Porqué: las credenciales se guardan cifradas y fuera del modelo; quien administra el origen puede verlas.
- Aplica cuando el origen es Aurora o RDS: TLS con la CA de RDS en la máquina del gateway (practicas C5).
- Fuente: https://learn.microsoft.com/en-us/power-query/security-best-practices-power-query

## T. Diagnóstico

### T1. Query Diagnostics, solo cuando hace falta
- Regla: Tools > Start/Stop diagnostics (sin Stop se pierden las trazas); "Diagnose Step" para un paso. Leer
  "Exclusive duration %" dentro de un mismo Id y la columna "Data source query" para ver qué se envió al origen.
- Porqué: no cubre el refresco completo en el servicio. Power Query hace evaluaciones que el usuario no pidió
  (metadatos, paralelismo): consultas repetidas no siempre son un error. **Apagar al terminar**: los logs pueden
  contener nombres de consulta, rutas y valores de parámetros.
- Fuente: https://learn.microsoft.com/en-us/power-query/query-diagnostics ·
  https://learn.microsoft.com/en-us/power-query/security-best-practices-power-query

## Sin cubrir (POR VERIFICAR)

- Dataflows Gen1 vs Gen2 a detalle (solo mencionados como capa intermedia; Gen2 es de Fabric, ver `msft-fabric`).
- Credenciales en el servicio por conexión del gateway y su rotación (practicas C5 ya deja POR VERIFICAR la rotación).
