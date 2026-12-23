"""Detecta cambios en google-research/harness2 desde la última revisión.

Compara el hash (blob SHA) de cada archivo de texto relevante del repo (README, docs/, harness2/, third_party/ sin
binarios) contra el guardado en ../estado.json. Detecta archivos nuevos, modificados y eliminados.

Uso:
  python check_updates.py            # lista cambios (no toca el estado)
  python check_updates.py --marcar   # guarda el estado actual como revisado
  python check_updates.py --si-toca  # sale en silencio si la última revisión tiene < DIAS días
"""
import json
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

DIAS = 7
REPO = "google-research/harness2"
# assets/ son imágenes y video; tests/ no cambia el método.
IGNORAR = ("assets/", "tests/")
EXTENSIONES = (".md", ".py", ".yaml", ".yml", ".toml", ".json", ".sh", ".example", ".ts", ".diff")
ESTADO = Path(__file__).resolve().parent.parent / "estado.json"
RAW = f"https://raw.githubusercontent.com/{REPO}/HEAD/"

sys.stdout.reconfigure(encoding="utf-8")


def relevante(ruta: str) -> bool:
    return not ruta.startswith(IGNORAR) and ruta.endswith(EXTENSIONES)


def arbol() -> dict[str, str]:
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/git/trees/HEAD?recursive=1",
                                 headers={"User-Agent": "claude-skills-update-checker", "Accept": "application/vnd.github+json"})
    d = json.loads(urllib.request.urlopen(req, timeout=30).read())
    if d.get("truncated"):
        raise SystemExit("El árbol de GitHub vino truncado: revisar el repo a mano.")
    archivos = {x["path"]: x["sha"] for x in d["tree"] if x["type"] == "blob" and relevante(x["path"])}
    if not archivos:
        raise SystemExit("No encontré archivos relevantes: ¿cambió la estructura del repo?")
    return archivos


def main() -> None:
    args = set(sys.argv[1:])
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    ultima = estado.get("ultima_revision")
    if "--si-toca" in args and ultima and (date.today() - datetime.fromisoformat(ultima).date()).days < DIAS:
        return
    actual, previo = arbol(), estado.get("archivos", {})
    print(f"Última revisión: {ultima or 'nunca'} · archivos vigilados: {len(actual)}")
    if not previo:
        print("Sin estado previo: leer el repo completo y luego --marcar.")
    else:
        # El SHA va a la bitácora: distingue lo ya leído de un cambio posterior del mismo archivo.
        cambios = ([f"NUEVO: {RAW}{p} @{actual[p][:7]}" for p in sorted(actual.keys() - previo.keys())]
                   + [f"MODIFICADO: {RAW}{p} @{actual[p][:7]}" for p in sorted(p for p in actual.keys() & previo.keys() if actual[p] != previo[p])]
                   + [f"ELIMINADO: {p}" for p in sorted(previo.keys() - actual.keys())])
        print("\n".join(cambios) or "Sin novedades.")
    if "--marcar" in args:
        ESTADO.write_text(json.dumps({"ultima_revision": date.today().isoformat(), "archivos": actual}, indent=1),
                          encoding="utf-8")
        print(f"Estado guardado en {ESTADO}")


if __name__ == "__main__":
    assert relevante("harness2/core/prompts.py") and not relevante("assets/logo.png") and not relevante("tests/x.py")
    main()
