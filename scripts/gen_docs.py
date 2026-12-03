"""Genera el README.md de cada plugin y de cada skill a partir de SKILL.md, references/ y fuentes.md.

    python -I scripts/gen_docs.py            # regenera
    python -I scripts/gen_docs.py --check    # falla si algún README está desactualizado (CI)

Los README generados no se editan a mano: se corrige la skill y se regenera. Así la documentación nunca se aparta
de lo que la skill de verdad dice.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MARKET = "asuskf-skills"
REPO = "Asuskf/claude-skills"
AVISO = "<!-- Generado por scripts/gen_docs.py: no editar a mano; se corrige la skill y se regenera. -->"
FECHA = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def frontmatter(texto: str) -> dict[str, str]:
    m = re.match(r"---\r?\n(.*?)\r?\n---", texto, re.S)
    campos: dict[str, str] = {}
    for linea in (m.group(1).splitlines() if m else []):
        if ":" in linea and not linea.startswith((" ", "\t")):
            k, v = linea.split(":", 1)
            campos[k.strip()] = v.strip().strip('"')
    return campos


def partes_description(desc: str) -> tuple[str, list[str], str]:
    """Separa la description en: qué hace, frases que la disparan y lo que queda después (skills vecinas)."""
    m = re.search(r"Se dispara con (.*?)(?:\.\s+|\.$|$)(.*)", desc, re.S)
    if not m:
        return desc, [], ""
    return desc[: m.start()].strip(), re.findall(r'"([^"]+)"', m.group(1)), m.group(2).strip()


def fuentes(skill: pathlib.Path) -> tuple[int, str]:
    f = skill / "references" / "fuentes.md"
    if not f.exists():
        return 0, "-"
    filas = [ln for ln in f.read_text(encoding="utf-8").splitlines() if ln.startswith("| http")]
    fechas = FECHA.findall(f.read_text(encoding="utf-8"))
    return len(filas), max(fechas) if fechas else "-"


def titulo(archivo: pathlib.Path) -> str:
    for ln in archivo.read_text(encoding="utf-8", errors="ignore").splitlines():
        if ln.startswith("# "):
            return ln[2:].strip()
    return ""


def readme_skill(plugin: str, skill: pathlib.Path) -> str:
    texto = (skill / "SKILL.md").read_text(encoding="utf-8")
    desc = frontmatter(texto).get("description", "")
    que, disparadores, despues = partes_description(desc)
    secciones = [s for s in re.findall(r"^## (.+)$", texto, re.M)]
    n_fuentes, ultima = fuentes(skill)
    nombre = skill.name
    out = [AVISO, "", f"# `{plugin}:{nombre}`", "", f"**{titulo(skill / 'SKILL.md') or nombre}**", "", que, ""]
    if despues:
        out += [despues, ""]
    out += ["| Plugin | Fuentes leídas | Última lectura |", "|---|---|---|",
            f"| [`{plugin}`](../../README.md) | {n_fuentes} | {ultima} |", ""]
    out += ["## Instalación", "", "```text", f"/plugin marketplace add {REPO}", f"/plugin install {plugin}@{MARKET}",
            "```", ""]
    out += ["## Cuándo se activa", "",
            "Claude la carga sola cuando el pedido coincide con su descripción. Frases que la disparan:", ""]
    out += [f"- \"{d}\"" for d in disparadores] or ["- (ver la `description` en `SKILL.md`)"]
    ejemplo = disparadores[0] if disparadores else "<tu pedido>"
    out += ["", "Para forzarla:", "", "```text", f"/{plugin}:{nombre} {ejemplo}", "```", ""]
    out += ["## Qué contiene", "", "| Archivo | Contenido |", "|---|---|",
            f"| [`SKILL.md`](SKILL.md) | {', '.join(secciones)} |"]
    for f in sorted(skill.rglob("*"), key=lambda x: x.relative_to(skill).as_posix()):
        if f.is_file() and f.name not in {"SKILL.md", "README.md"} and f.suffix in {".md", ".py", ".json", ".ps1", ".sh"}:
            rel = f.relative_to(skill).as_posix()
            out.append(f"| [`{rel}`]({rel}) | {titulo(f) if f.suffix == '.md' else 'script / datos de la skill'} |")
    out += ["", "## Contexto de tu proyecto", "",
            f"Si tu repo tiene `docs/skills/{nombre}.md`, la skill lo lee primero y le da prioridad: ahí va cómo lo usa "
            "tu proyecto, sus reglas y sus brechas, que no se publican aquí. Plantilla en "
            "[docs/contexto-de-proyecto.md](../../../../docs/contexto-de-proyecto.md).", ""]
    out += ["## Mejorar esta skill", "",
            "- Dato desactualizado: abre un issue con la URL oficial "
            f"([plantilla](https://github.com/{REPO}/issues/new?template=dato-desactualizado.yml)).",
            "- Cambio propio: lee [CONTRIBUTING.md](../../../../CONTRIBUTING.md) y anota la fuente en "
            "`references/fuentes.md`.", ""]
    return "\n".join(out)


def readme_plugin(p: dict, carpeta: pathlib.Path) -> str:
    nombre = p["name"]
    out = [AVISO, "", f"# Plugin `{nombre}`", "", p.get("description", ""), "",
           "## Instalación", "", "```text", f"/plugin marketplace add {REPO}", f"/plugin install {nombre}@{MARKET}",
           "```", "", "## Skills", "", "| Skill | Qué hace | Fuentes | Última lectura |", "|---|---|---|---|"]
    for skill in sorted((carpeta / "skills").iterdir()):
        desc = frontmatter((skill / "SKILL.md").read_text(encoding="utf-8")).get("description", "")
        resumen = re.split(r"(?<=\.)\s", desc, maxsplit=1)[0].replace("|", "\\|")
        n, ultima = fuentes(skill)
        out.append(f"| [`{nombre}:{skill.name}`](skills/{skill.name}/README.md) | {resumen} | {n} | {ultima} |")
    out += ["", f"Volver al [catálogo](../../README.md#catálogo).", ""]
    return "\n".join(out)


def main() -> int:
    check = "--check" in sys.argv
    market = json.loads((RAIZ / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    desactualizados: list[str] = []
    for p in market["plugins"]:
        carpeta = RAIZ / "plugins" / p["name"]
        destinos = {carpeta / "README.md": readme_plugin(p, carpeta)}
        for skill in sorted((carpeta / "skills").iterdir()):
            if (skill / "SKILL.md").exists():
                destinos[skill / "README.md"] = readme_skill(p["name"], skill)
        for ruta, contenido in destinos.items():
            actual = ruta.read_text(encoding="utf-8") if ruta.exists() else ""
            if actual != contenido:
                desactualizados.append(ruta.relative_to(RAIZ).as_posix())
                if not check:
                    ruta.write_text(contenido, encoding="utf-8", newline="\n")
    if check and desactualizados:
        for d in desactualizados:
            print("FALLA desactualizado:", d)
        print("Corre: python -I scripts/gen_docs.py")
        return 1
    print(f"{len(desactualizados)} README {'por regenerar' if check else 'regenerados'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
