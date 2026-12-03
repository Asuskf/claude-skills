<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->

# `datos-microsoft:dax`

**DAX**

Especialista en el lenguaje DAX (Power BI, Analysis Services, Fabric, Power Pivot). Cárgala antes de escribir o corregir cualquier fórmula DAX, aunque sea una medida corta: trae trampas que la memoria no cubre. Úsala para escribir, revisar, depurar u optimizar medidas, columnas y tablas calculadas, consultas DAX (DEFINE, EVALUATE) y funciones definidas por el usuario. Cubre contextos de fila y filtro, CALCULATE y sus modificadores, iteradores, funciones de ventana, inteligencia de tiempo clásica o por calendario, BLANK y errores.

El modelo (estrella, relaciones, RLS), los modos de almacenamiento y la herramienta DAX query view están en `power-bi`.

| Plugin | Fuentes leídas | Última lectura |
|---|---|---|
| [`datos-microsoft`](../../README.md) | 93 | 2026-12-02 |

## Instalación

```text
/plugin marketplace add Asuskf/claude-skills
/plugin install datos-microsoft@asuskf-skills
```

## Cuándo se activa

Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:

- "DAX"
- "escribe esta medida"
- "CALCULATE"
- "ALL o REMOVEFILTERS"
- "KEEPFILTERS"
- "SUMMARIZECOLUMNS"
- "el total no cuadra"
- "año contra año"
- "TOTALYTD"
- "SAMEPERIODLASTYEAR"
- "OFFSET"
- "WINDOW"
- "RANK"
- "EVALUATE"
- "UDF de DAX"
- "SELECTEDVALUE"
- "DIVIDE"
- "may have duplicate rows, which isn't allowed"

Para forzarla:

```text
/datos-microsoft:dax DAX
```

## Qué contiene

| Archivo | Contenido |
|---|---|
| [`SKILL.md`](SKILL.md) | Contexto del proyecto, Cómo trabajar una medida, Reglas que más fallan, Elegir la función, Límites que importan, Antipatrones, Checklist de revisión |
| [`references/fuentes.md`](references/fuentes.md) | Fuentes leídas |
| [`references/practicas.md`](references/practicas.md) | Prácticas detalladas: DAX |

## Contexto de tu proyecto

Si tu repo tiene `docs/skills/dax.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en [docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).

## Mejorar esta skill

- Dato desactualizado: abre un issue con la URL oficial ([plantilla](https://github.com/Asuskf/claude-skills/issues/new?template=dato-desactualizado.yml)).
- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en `references/fuentes.md`.
