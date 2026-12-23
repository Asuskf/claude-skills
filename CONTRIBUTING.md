# Contribuir

Gracias por mejorar estas skills. Una skill buena es corta, verificable y cita la fuente de lo que afirma.

## Qué aceptamos

- **Corrección**: una práctica, cuota o precio que cambió. Incluye la URL oficial y la fecha en que la leíste.
- **Práctica nueva**: en `references/practicas.md`, con su fuente; si es de las más importantes, una línea en
  `SKILL.md`.
- **Skill nueva**: un especialista con un alcance claro que no se solape con otra skill.
- **Plugin nuevo**: solo si agrupa varias skills de un mismo dominio.

## Reglas

1. **Fuente en cada práctica.** Documentación oficial primero; blogs del fabricante después. Si algo no se pudo
   verificar, se marca `POR VERIFICAR`, no se adivina.
2. **Citas textuales de menos de 15 palabras.** Se resume con palabras propias; no se copian páginas.
3. **`SKILL.md` de menos de 200 líneas** y `description` de menos de 1000 caracteres, sin `: ` ni ` #` si va sin
   comillas (es YAML inválido y la skill puede cargar sin descripción). El detalle va en `references/`.
4. **`name` igual a la carpeta.** El prefijo del plugin lo agrega Claude Code (`aws:aws-s3`).
5. **Nada privado.** Ni secretos, ni nombres de clientes o empresas, ni rutas, brechas o decisiones de un proyecto.
   Eso va en el repo del proyecto, en `docs/skills/<skill>.md` (ver [docs/contexto-de-proyecto.md](docs/contexto-de-proyecto.md)).
   `scripts/validar.py` y gitleaks lo revisan.
6. **Español neutro**, frases cortas y concretas, una idea por viñeta.

## Cómo escribir o actualizar una skill

Copia [plantillas/SKILL.md](plantillas/SKILL.md) y [plantillas/fuentes.md](plantillas/fuentes.md). El proceso
recomendado es el de la skill `trabajo-con-agentes:crear-subagentes`:

1. **Leer en paralelo**: varios subagentes leen las fuentes oficiales, cada uno su parte, y devuelven hechos con URL.
2. **Concluir**: una persona o el agente principal cruza los informes y escribe la skill.
3. **Revisar**: un juez nuevo (Opus con esfuerzo alto), que no ve la conclusión, contrasta la skill con las fuentes
   y devuelve hallazgos. Si se corrige un hallazgo alto, un segundo juez Opus revisa lo corregido.
4. **Probar**: un pedido que debe activar la skill y otro que no.

## Probar en local

```bash
git clone https://github.com/Asuskf/claude-skills
cd claude-skills
claude plugin marketplace add ./
claude plugin install aws@asuskf-skills
```

En Claude Code, `/reload-plugins` toma tus cambios sin reinstalar. Para un solo plugin:
`claude --plugin-dir ./plugins/aws`.

## Antes del PR

```bash
python -I scripts/validar.py     # valida y regenera el catálogo del README
python -I scripts/gen_docs.py    # regenera el README de cada plugin y skill
claude plugin validate .
```

Commits con [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/):
`docs(aws-s3): actualiza el precio de S3 Express`, `feat(terraform): agrega skill terraform-azurerm`.
Usa la plantilla del PR y anota las fuentes nuevas en `references/fuentes.md`.
