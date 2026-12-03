# Informes y paginados: Power BI

Cada práctica: regla, porqué, cómo aplicaría y fuente. Leídas el 2026-11-26. Lectores de los ejemplos:
el `tenant_admin` de cada cliente en una app propia (embebido) y el equipo interno; datos de ventas.
Performance Analyzer sigue en `practicas.md` H1; la marca visual, en la skill de marca del proyecto si la hay.
Apps y alertas (sección D) leídas el 2026-11-27.

## I. Diseño de informes

### I1. Informe separado del modelo
- Regla: publicar el modelo semántico una vez y conectar los informes a él (conexión en vivo), en vez de un .pbix con
  modelo por informe.
- Porqué: un solo modelo con RLS y medidas; varios informes sin duplicar datos ni refrescos. La guía lo trata como
  patrón propio (`report-separate-from-model`).
- **POR VERIFICAR**: la página de esa guía no se leyó completa; solo aparece en el índice de guidance.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/

### I2. Temas en vez de formato a mano
- Regla: un tema JSON del informe (colores de marca, estilos por tipo de visual); usar colores del tema y no "More
  colors"; `Reset to default` en visuales formateados a mano antes de publicar.
- Porqué: al cambiar el tema solo se actualiza lo que usa colores del tema. Aplicar o importar un tema borra las
  personalizaciones de tema del informe. Las series dinámicas toman color por orden de aparición: el mismo valor
  puede cambiar de color entre visuales. Import/export de temas solo en Desktop.
- Aplica cuando hay una marca definida: un `<marca>.json` en el repo con la paleta de la marca, validado con la skill de marca y con
  contraste ≥ 4,5:1 (ver A2).
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-report-themes

### I3. Bookmarks
- Regla: bookmarks de informe para vistas guardadas y navegación con botones; desactivar "Data" en el bookmark si
  debe cambiar la vista sin reiniciar filtros; "Update" tras cambiar visibilidad en el panel Selection.
- Porqué: un bookmark guarda página, filtros, slicers, selección, orden, drill y visibilidad, no la posición de los
  visuales. Los slicers ocultos siguen filtrando. Agregar un slicer limpia su estado en bookmarks previos. Algunos
  visuales personalizados no los soportan.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-bookmarks

### I4. Drillthrough
- Regla: página de detalle oculta con el campo en "Drillthrough filters" y el botón Back automático; sin visuales
  que queden en BLANK o error con el filtro; quitar filtros de vista previa antes de publicar.
- Porqué: el campo debe estar en el visual de origen y no agregado. Cross-report drillthrough exige el mismo
  workspace, activarlo en el destino y nombres y tipos idénticos (solo en el servicio). También puede ir a un
  paginado con parámetros URL.
- Aplica cuando un resumen pide detalle: de "ventas por tienda y mes" a "detalle de pedidos", por ID de cliente.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-drillthrough ·
  https://learn.microsoft.com/en-us/power-bi/guidance/report-drillthrough

### I5. Tooltips de página solo como apoyo
- Regla: página de tamaño "Tooltip" (320 × 240 px), oculta, con campos en "Tooltip fields" y el mismo tema.
- Porqué: no son interactivos, los lectores de pantalla **no** leen su contenido, los dashboards no los soportan y
  los visuales Python/R no aparecen. Información clave nunca solo en un tooltip.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-tooltips ·
  https://learn.microsoft.com/en-us/power-bi/guidance/report-page-tooltips

## A. Accesibilidad

### A1. Lo que ya viene y lo que configura el autor
- Regla: contar con lo integrado (teclado, lector de pantalla, alto contraste, focus mode, tabla accesible con
  Alt+Shift+F11) y configurar siempre: alt text, orden de tabulación, títulos y etiquetas, marcadores y tema.
- Porqué: Power BI se compromete con WCAG 2.1, la conformidad de EE. UU. y EN 301 549, pero solo si el autor usa las
  herramientas. Shift+? muestra los atajos.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-overview ·
  https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports

### A2. Checklist de accesibilidad por informe
- Regla:
  - Alt text en todo visual no decorativo (máx. 250 caracteres; puede ser dinámico con una medida DAX y formato
    condicional). El lector ya anuncia título y tipo: el alt text da la conclusión.
  - Orden de tabulación que siga la lectura; formas e imágenes decorativas fuera del orden.
  - Contraste de texto y fondo de al menos 4,5:1 (WCAG 2.1, criterio 1.4.3).
  - El color nunca es el único canal: marcadores con forma distinta por serie en líneas, áreas, combos y dispersión.
  - Evitar juntar verde/rojo, verde/marrón, azul/morado, verde/azul, verde claro/amarillo, azul/gris, verde/gris,
    verde/negro.
  - Títulos sin siglas ni jerga; orden de clasificación elegido a propósito (la tabla accesible lo respeta).
  - Sin video ni audio con reproducción automática; navegar los bookmarks con teclado.
- Porqué: es el checklist oficial previo a publicar.
- Aplica cuando el informe va embebido en una app propia: el informe debe pasar el mismo estándar de
  accesibilidad que la app.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports

## G. Paginados

### G1. Cuándo un paginado
- Regla: paginado para imprimir o PDF, layout exacto, tablas que se desbordan en varias páginas, o exportar a
  Excel, Word, PowerPoint, PDF, CSV, XML y MHTML. Informe de Power BI para explorar e interactuar.
- Porqué: en un informe la tabla tiene barra de desplazamiento y al imprimir solo sale lo visible; el paginado genera
  tantas páginas como filas. Además trae parámetros en cascada, subreportes, expresiones y suscripción con adjunto.
- Aplica cuando hay documentos que hoy se generan como PDF (p. ej. facturas o estados de cuenta guardados en S3):
  son el candidato natural a paginado; el panel de ventas, a informe interactivo.
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/report-paginated-or-power-bi ·
  https://learn.microsoft.com/en-us/power-bi/paginated-reports/paginated-reports-report-builder-power-bi

### G2. Licencia y herramienta
- Regla: Power BI Report Builder (descarga gratuita) para crear `.rdl`. La licencia es la misma que la de los
  informes: Free publica solo en My workspace; Pro o PPU para otros workspaces, con rol Contributor o más y permiso
  Build sobre el modelo.
- Porqué: la página oficial actual iguala los requisitos de licencia de paginados y de informes. Para **embeber**
  paginados en app owns data sí hace falta capacidad y service principal (ver `embedded.md` P1).
- **POR VERIFICAR**: límites de memoria por licencia (la página remite a soporte) y tamaño de capacidad recomendado
  (página FAQ de paginados no leída).
- Fuente: https://learn.microsoft.com/en-us/power-bi/paginated-reports/paginated-reports-report-builder-power-bi

### G3. Datos para paginados
- Regla: orígenes relacionales para volúmenes grandes (la guía usa más de 10 000 filas como referencia); agregar en
  la consulta (GROUP BY) y traer solo columnas y filas necesarias; expresiones dentro de la consulta mejor que campos
  calculados; renombrar campos antes de diseñar; borrar datasets de prueba antes de publicar.
- Porqué: los datasets sin usar también se evalúan. Filtro de dataset = se cachea hasta 10 min tras el último uso;
  parámetro de dataset = la consulta se re-ejecuta con cada valor. Un paginado **no** es frontera de seguridad:
  permisos mínimos en la credencial o RLS en el modelo; no confiar en la query string.
- Aplica cuando el paginado es multi-tenant: si lee el modelo semántico, hereda su RLS por tenant; si lee Aurora
  directo (vía gateway), filtrar por `tenant_id` en la consulta parametrizada con el usuario de solo lectura. **POR VERIFICAR** si PostgreSQL es origen
  nativo de paginados (lista de orígenes no leída).
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/report-paginated-data-retrieval

### G4. Parámetros en cascada y páginas en blanco
- Regla: parámetros en cascada (región > tienda > vendedor) con `SELECT DISTINCT` filtrado por hechos; para fecha
  fin usar `< fin + 1 día`. Para evitar páginas en blanco: ancho del cuerpo ≤ ancho de página − márgenes, recortar
  la altura sobrante y no forzar saltos de página; como último recurso, desactivar `ConsumeContainerWhitespace`.
- Porqué: la guía dice que los procedimientos almacenados no se soportan hoy con orígenes de gateway (SQL Server,
  Oracle, Teradata).
- Fuente: https://learn.microsoft.com/en-us/power-bi/guidance/paginated-report-cascading-parameter ·
  https://learn.microsoft.com/en-us/power-bi/guidance/report-paginated-blank-page

### G5. Suscripciones y pipelines de paginados
- Regla: suscripción por correo diaria, semanal o por hora con el PDF completo adjunto; suscripciones dinámicas por
  destinatario en lugar de las data-driven de SSRS (no soportadas). Deployment pipelines también los mueven.
- Porqué: no se pueden fijar a dashboards; los document maps solo salen al exportar; no hay datasets ni data sources
  compartidos (.rds/.rsd).
- Aplica cuando se envían PDFs a correos de clientes: los datos salen de la app; exige acuerdo con el cliente y que
  la suscripción a externos esté permitida en tenant settings (practicas G1).
- Fuente: https://learn.microsoft.com/en-us/power-bi/paginated-reports/paginated-reports-report-builder-power-bi

## D. Distribución interna: apps y alertas

Para el equipo interno (usuarios de Entra). A los clientes de una app propia se llega con embed
(`embedded.md`), no con apps.

### D1. Una app de workspace por workspace, audiencias para ordenar
- Regla: publicar el contenido como workspace app; audiencias (hasta 25 por app) para mostrar a cada grupo lo
  suyo; grupos de seguridad en vez de personas; no activar "Allow access to hidden content" si una audiencia no
  debe ver algo; revisar a mano qué se da en "share" y "build" de los modelos.
- Porqué: una app por workspace; 10 000 usuarios o grupos por app y 1 000 por audiencia (los usuarios del workspace
  cuentan una vez por audiencia). Publicar o actualizar exige Pro o PPU; ver exige Pro o PPU salvo en P o F64+.
  Ocultar contenido a una audiencia no es seguridad: con "Allow access to hidden content", un enlace directo lo abre.
  Quitar permisos en una actualización no se los quita a quien ya los tenía (hay que hacerlo en el modelo). El
  contenido nuevo llega oculto a todas las audiencias. Quitar un informe o despublicar borra marcadores y
  comentarios de los usuarios. Modelos en otro workspace o encadenados: dar permiso aparte. Los IDs de los ítems
  en la app no son los del workspace (ojo al cruzar con el activity log).
- Aplica siempre: la seguridad por tenant sigue siendo RLS; las audiencias solo ordenan. Copilot de apps está en retiro
  (`admin-automatizacion.md` K3): no planear sobre él. Las org apps (preview) son la evolución; no se usan aquí.
- Fuente: https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-create-distribute-apps

### D2. Alertas de datos solo en tiles de dashboard
- Regla: alertas sobre tiles numéricos (tarjetas, KPI, medidores) fijados desde un informe a un dashboard, con
  correo opcional o Power Automate. Para alertas sobre informes, Activator de Fabric (`msft-fabric`).
- Porqué: solo se evalúan cuando el modelo se refresca y solo si el dato cambió; la frecuencia es como máximo una
  por hora o por día. Cada alerta la ve solo quien la crea, sin copropiedad (cambiar de dueño = recrearla); hasta 250
  alertas por persona sumando todos sus modelos. No van con medidas de fecha u hora. Fuera de My workspace exigen Pro (o capacidad Premium).
- Aplica cuando interesa vigilar el dato: avisar al equipo si los pedidos del día caen a cero tras el refresco nocturno. Para alertas
  de infraestructura, CloudWatch (`aws-observabilidad-costos`), no Power BI. Razonamiento propio.
- Fuente: https://learn.microsoft.com/en-us/power-bi/create-reports/service-set-data-alerts

## Sin cubrir (POR VERIFICAR)

- Suscripciones por correo de informes interactivos (la de paginados está en G5): página no leída.
- Lista de orígenes nativos de paginados y FAQ de capacidad para paginados.
