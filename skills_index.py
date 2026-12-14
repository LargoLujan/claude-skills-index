#!/usr/bin/env python3
"""skills-index: un índice local de skills para Claude Code que se consulta bajo demanda.

    python skills_index.py setup                 todo de una vez: descarga, audita, indexa e instala
    python skills_index.py setup --domains data-engineering,microsoft-data
                                                 lo mismo, pero solo con esos dominios
    python skills_index.py domains               lista los dominios y cuáles tienes activos
    python skills_index.py sync [--update]       descarga las skills al commit fijado (o las actualiza)
    python skills_index.py audit                 busca scripts y patrones peligrosos -> AUDIT.md
    python skills_index.py build [--stats]       regenera los índices (y mide su coste en tokens)
    python skills_index.py install [--dry-run]   instala router, agentes y hooks en ~/.claude
    python skills_index.py uninstall             quita solo lo que instaló
    python skills_index.py check                 compara con el origen (solo lectura) -> reviews/estado-*.md
    python skills_index.py doctor                comprueba que todo sigue en orden

Solo necesita Python 3.9+ y git. Sin dependencias que instalar.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from _common import enabled_domains, load_catalog, load_local, save_local, utf8_stdout  # noqa: E402

TOOLS = {"sync": "sync_skills.py", "audit": "audit_skills.py", "build": "build_index.py",
         "install": "install.py", "check": "check_updates.py", "doctor": "doctor.py"}


def run(tool: str, *args) -> int:
    return subprocess.call([sys.executable, str(ROOT / "tools" / TOOLS[tool]), *args])


def set_domains(value: str):
    catalog = load_catalog()
    local = load_local()
    if value == "all":
        local.pop("domains", None)
    else:
        chosen = [d.strip() for d in value.split(",") if d.strip()]
        unknown = [d for d in chosen if d not in catalog["domains"]]
        if unknown:
            sys.exit(f"Dominio desconocido: {', '.join(unknown)}. Válidos: {', '.join(catalog['domains'])}")
        local["domains"] = chosen
    save_local(local)


def show_domains():
    catalog = load_catalog()
    active = set(enabled_domains(catalog))
    for slug, meta in catalog["domains"].items():
        n = sum(1 for e in catalog["skills"] if e["domain"] == slug and e.get("mode", "vendor") == "vendor")
        print(f" [{'x' if slug in active else ' '}] {slug:<22} {n:>3} skills  {meta['title']}")
    print("\nCambiar: python skills_index.py setup --domains a,b   (o --domains all)")


def main():
    utf8_stdout()
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]
    if cmd == "domains":
        show_domains()
    elif cmd == "uninstall":
        sys.exit(run("install", "--uninstall", *rest))
    elif cmd == "setup":
        if "--domains" in rest:
            i = rest.index("--domains")
            set_domains(rest[i + 1])
            del rest[i:i + 2]
        for step in ("sync", "audit", "build"):
            print(f"\n== {step} ==")
            if run(step):
                sys.exit(f"\n«{step}» ha fallado: no instalo nada. Corrige lo de arriba y repite setup.")
        print("\n== install ==")
        if run("install", *rest):
            sys.exit(1)
        print("\n== doctor ==")
        sys.exit(run("doctor"))
    elif cmd in TOOLS:
        sys.exit(run(cmd, *rest))
    else:
        sys.exit(f"Orden desconocida: {cmd}\n{__doc__}")


if __name__ == "__main__":
    main()
