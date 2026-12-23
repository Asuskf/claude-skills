"""Valida la estructura del marketplace y de cada skill, y regenera el catálogo del README.

    python -I scripts/validar.py            # valida y regenera el catálogo
    python -I scripts/validar.py --check    # solo valida; falla si el catálogo del README está desactualizado (CI)

Reglas (ver CONTRIBUTING.md):
- Cada plugin de `.claude-plugin/marketplace.json` existe en `plugins/<nombre>/` con `.claude-plugin/plugin.json`.
- Cada skill vive en `plugins/<plugin>/skills/<skill>/SKILL.md`, con frontmatter `name` igual a la carpeta y una
  `description` de menos de 1000 caracteres; sin ': ' ni ' #' en valores sin comillas (YAML inválido).
- SKILL.md de menos de 200 líneas; el detalle va en `references/`.
- Si la skill tiene `references/`, incluye `fuentes.md` (de dónde sale cada práctica).
- Ningún archivo contiene marcadores de contenido privado de un proyecto (ver PRIVADO).
Sale con 1 si algo falla.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PLUGINS = RAIZ / "plugins"
README = RAIZ / "README.md"
INICIO, FIN = "<!-- catalogo:inicio -->", "<!-- catalogo:fin -->"

# Marcadores de contexto privado de un proyecto: lo propio de cada repo va en su `docs/skills/<skill>.md`, no aquí.
# La lista de nombres a vigilar es privada: vive en `.privado.local` (una regex por línea, ignorado por git), para no
# publicar los mismos nombres que se quieren proteger. Sin ese archivo solo se revisan los patrones genéricos.
GENERICOS = [r"docs/skills/[a-z0-9-]+\.md:\d+", r"Brechas del código actual"]
_LOCAL = RAIZ / ".privado.local"
_PATRONES = GENERICOS + (
    [ln.strip() for ln in _LOCAL.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    if _LOCAL.exists() else []
)
PRIVADO = re.compile("|".join(f"(?:{x})" for x in _PATRONES), re.I)
LIMITE_LINEAS = 200
LIMITE_DESC = 1000


def frontmatter(texto: str) -> dict[str, str]:
    r"""Campos del frontmatter; une los valores de varias líneas (`description: >`).

    >>> frontmatter("---\nname: x\ndescription: >\n  Hace algo.\n  Úsala ya.\n---\n")
    {'name': 'x', 'description': 'Hace algo. Úsala ya.'}
    """
    m = re.match(r"---\r?\n(.*?)\r?\n---", texto, re.S)
    campos: dict[str, str] = {}
    clave = ""
    for linea in (m.group(1).splitlines() if m else []):
        if linea.startswith((" ", "\t")):
            if clave:
                campos[clave] = f"{campos[clave]} {linea.strip()}".strip()
        elif ":" in linea:
            clave, valor = (parte.strip() for parte in linea.split(":", 1))
            campos[clave] = "" if valor in {">", ">-", "|", "|-"} else valor.strip('"')
    return campos


def primera_frase(desc: str) -> str:
    """Lo que hace la skill, sin la lista de disparadores; "p. ej." no termina la frase.

    >>> primera_frase("Cubre bases (p. ej. Aurora) y colas. Se dispara con x.")
    'Cubre bases (p. ej. Aurora) y colas.'
    """
    return re.split(r"(?<=\.)(?<!p\. ej\.)\s(?=[A-ZÁÉÍÓÚ¿])", desc, maxsplit=1)[0]


def yaml_ambiguo(texto: str) -> bool:
    r"""True si un valor sin comillas lleva ': ' o ' #': es YAML inválido o cortado, y la skill puede cargar sin campos.

    >>> yaml_ambiguo("---\ndescription: Spark a fondo: otra skill\n---\n")
    True
    >>> yaml_ambiguo("---\ndescription: >\n  Spark a fondo: otra skill\n---\nnota: a: b\n")
    False
    """
    cabecera = re.split(r"\r?\n---", texto, maxsplit=1)[0]
    return bool(re.search(r"^[\w-]+: (?![\"'>|\[{]).*(?:: | #)", cabecera, re.M))


def main() -> int:
    check = "--check" in sys.argv
    errores: list[str] = []
    market = json.loads((RAIZ / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    filas: list[str] = []
    total = 0
    for p in market["plugins"]:
        nombre = p["name"]
        carpeta = PLUGINS / nombre
        manifiesto = carpeta / ".claude-plugin" / "plugin.json"
        if not manifiesto.exists():
            errores.append(f"{nombre}: falta .claude-plugin/plugin.json")
            continue
        if json.loads(manifiesto.read_text(encoding="utf-8")).get("name") != nombre:
            errores.append(f"{nombre}: el name de plugin.json no coincide con el marketplace")
        filas += ["", f"### `{nombre}`", "", p.get("description", ""), "",
                  "| Skill | Para qué sirve |", "|---|---|"]
        for skill in sorted((carpeta / "skills").iterdir()):
            md = skill / "SKILL.md"
            if not md.exists():
                errores.append(f"{nombre}/{skill.name}: falta SKILL.md")
                continue
            texto = md.read_text(encoding="utf-8")
            fm = frontmatter(texto)
            desc = fm.get("description", "")
            if fm.get("name") != skill.name:
                errores.append(f"{nombre}/{skill.name}: name '{fm.get('name')}' distinto de la carpeta")
            if yaml_ambiguo(texto):
                errores.append(f"{nombre}/{skill.name}: valor sin comillas con ': ' o ' #' en el frontmatter (YAML inválido)")
            if not desc or len(desc) >= LIMITE_DESC:
                errores.append(f"{nombre}/{skill.name}: description vacía o de {len(desc)} caracteres")
            if len(texto.splitlines()) >= LIMITE_LINEAS:
                errores.append(f"{nombre}/{skill.name}: SKILL.md con {len(texto.splitlines())} líneas")
            if (skill / "references").is_dir() and not (skill / "references" / "fuentes.md").exists():
                errores.append(f"{nombre}/{skill.name}: references/ sin fuentes.md")
            for f in skill.rglob("*"):
                # estado.json guarda rutas de sitios externos vigilados (p. ej. un feature_list.json de otro repo):
                # es dato de terceros, no contexto de un proyecto propio.
                if f.is_file() and f.name != "estado.json" and f.suffix in {".md", ".py", ".json", ".txt", ".ps1", ".sh"}:
                    for n, linea in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                        if PRIVADO.search(linea):
                            errores.append(f"{f.relative_to(RAIZ)}:{n}: contenido privado de un proyecto")
            resumen = primera_frase(desc).replace("|", "\\|")
            filas.append(f"| [`{nombre}:{skill.name}`](plugins/{nombre}/skills/{skill.name}/SKILL.md) | {resumen} |")
            total += 1
    catalogo = "\n".join([INICIO, f"\n{total} skills en {len(market['plugins'])} plugins.", *filas, "", FIN])
    readme = README.read_text(encoding="utf-8")
    nuevo = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIN), lambda _: catalogo, readme, flags=re.S)
    if nuevo != readme:
        if check:
            errores.append("README.md: el catálogo está desactualizado; corre python -I scripts/validar.py")
        else:
            README.write_text(nuevo, encoding="utf-8")
            print("README.md: catálogo regenerado")
    for e in errores:
        print("FALLA", e)
    print(f"{total} skills revisadas; {len(errores)} errores")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
