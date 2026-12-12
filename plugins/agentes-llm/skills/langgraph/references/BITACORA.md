# Bitácora de la revisión en curso

Sirve para retomar si la sesión se queda sin tokens o se corta. Se actualiza **después de cada paso**, no al final.
Al terminar la revisión, el resumen pasa a `REFINAMIENTOS.md` y esta bitácora vuelve a "sin revisión en curso".

Para retomar: leer esta bitácora, saltar lo marcado `[x]` y seguir por el primer `[ ]`. No se relee lo ya leído: los
hallazgos de cada lector quedan resumidos aquí.

Formato de una revisión:

```
## Revisión AAAA-MM-DD · revisión anterior AAAA-MM-DD
Estado: en curso
Listó check_updates.py: ...
### Pasos (los mismos números que el Paso 1 de SKILL.md)
- [ ] 1. Colmena: lectores en un mensaje, máx. 5, un grupo de archivos cada uno
- [ ] 2. Decidir: agrega, cambia o vuelve obsoleta una API o un criterio
- [ ] 3. Editar references/*.md y fuentes.md
- [ ] 4. Ejemplos: venv en el scratchpad, correrlos offline, ajustar requirements.txt
- [ ] 5. Juez (Opus, esfuerzo alto, solo diff y fuentes); aplicar o descartar sus hallazgos
- [ ] 6. REFINAMIENTOS.md, --marcar, cerrar la bitácora y contarle al usuario
### Hallazgos de los lectores
### Veredicto del juez
```

## Sin revisión en curso

Última cerrada: 2026-12-12, langgraph 1.3.3 y langchain 1.6.0, colmena de 5 lectores y juez Opus (ver `REFINAMIENTOS.md`).
