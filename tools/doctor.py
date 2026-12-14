"""Diagnóstico del índice: comprueba en segundos que todo lo que prometemos sigue siendo verdad.

Mira: catálogo válido, skills descargadas e íntegras (huella de contenido), índice al día, cuarentena,
instalación en Claude Code (skills, agentes, hooks), registro de uso vivo, propuestas pendientes y fecha de
la última revisión. No modifica nada. Sale con 1 si hay algún fallo (✘); los avisos (!) no cuentan.

Uso:
    python tools/doctor.py
"""
import datetime
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index  # noqa: E402
import install as inst  # noqa: E402
from _common import ROOT, enabled_domains, load_catalog, mode_of, skill_dir, tree_hash, utf8_stdout  # noqa: E402

REVIEW_MAX_DAYS = 21
USAGE_MAX_IDLE_DAYS = 21
problems = 0


def line(mark: str, text: str):
    global problems
    if mark == "✘":
        problems += 1
    print(f" {mark} {text}")


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    line("✔" if sys.version_info >= (3, 9) else "✘", f"Python {sys.version.split()[0]} (mínimo 3.9)")
    line("✔" if shutil.which("git") else "✘", "git disponible (lo usa sync)")

    try:
        catalog = load_catalog()
    except ValueError as exc:
        line("✘", f"catalog.json no es JSON válido: {exc}")
        sys.exit(1)
    active = enabled_domains(catalog)
    line("✔", f"Catálogo: {len(catalog['skills'])} entradas, {len(active)} de {len(catalog['domains'])} dominios activos")

    vend = [e for e in catalog["skills"] if mode_of(e) in ("vendor", "support") and e["domain"] in active]
    missing, tampered, unpinned = [], [], []
    for e in vend:
        d = skill_dir(e)
        src = d / ".source.json"
        if not e.get("commit"):
            unpinned.append(e["name"])
        if not src.exists():
            missing.append(e["name"])
            continue
        meta = json.loads(src.read_text(encoding="utf-8"))
        if meta.get("commit") != e.get("commit") or (meta.get("content_sha256") and meta["content_sha256"] != tree_hash(d)):
            tampered.append(e["name"])
    line("✘" if unpinned else "✔", f"Commits fijados: {len(vend) - len(unpinned)}/{len(vend)}" + (f" — sin fijar: {', '.join(unpinned[:6])}" if unpinned else ""))
    if missing:
        line("!", f"Sin descargar: {len(missing)} de {len(vend)} → python skills_index.py sync")
    else:
        line("✔", f"Skills descargadas: {len(vend)}/{len(vend)}")
    if tampered:
        line("✘", f"Contenido distinto del que se fijó ({len(tampered)}): {', '.join(tampered[:6])} → vuelve a sincronizar y a auditar")
    elif not missing:
        line("✔", "Contenido íntegro: coincide con la huella guardada al descargar")

    files, warnings, quarantine = build_index.render(catalog, active)
    stale = [p for p, t in files.items() if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != t]
    stale = [p for p in stale if not p.endswith("plugin.json")]
    line("!" if stale else "✔", "Índice al día" if not stale else f"Índice desfasado ({len(stale)} ficheros) → python skills_index.py build")
    if quarantine:
        line("!", f"En cuarentena (scripts sin revisar, fuera del índice): {', '.join(quarantine)}")
    for w in warnings:
        line("!", w)

    home = inst.claude_home()
    manifest = home / "skills-index.install.json"
    if not manifest.exists():
        line("!", f"No instalado en {home.as_posix()} → python skills_index.py install")
    else:
        m = json.loads(manifest.read_text(encoding="utf-8"))
        ok_root = m.get("root") == ROOT.as_posix()
        line("✔" if ok_root else "✘", "Instalación apunta a esta carpeta" if ok_root else f"La instalación apunta a {m.get('root')}: reinstala")
        gone = [f for f in m["files"] if not (home / f).exists()]
        line("✘" if gone else "✔", f"Skills y agentes instalados: {len(m['files']) - len(gone)}/{len(m['files'])}")
        if m.get("hooks"):
            try:
                settings = json.loads((home / "settings.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                settings = {}
            found = {ev for ev, groups in (settings.get("hooks") or {}).items() for g in groups
                     for h in g.get("hooks", []) if inst.is_ours(str(h.get("command", "")))}
            lost = set(inst.HOOKS) - found
            line("✘" if lost else "✔", "Hooks registrados" if not lost else f"Faltan hooks en settings.json: {', '.join(sorted(lost))} → reinstala")

    usage = ROOT / "usage" / "usage.jsonl"
    stamps = []
    if usage.exists():
        for ln in usage.read_text(encoding="utf-8").splitlines():
            try:
                stamps.append(json.loads(ln)["ts"])
            except (ValueError, KeyError):
                pass
    if not stamps:
        line("!", "Registro de uso vacío (normal recién instalado)")
    else:
        idle = (now - datetime.datetime.fromisoformat(max(stamps))).days
        line("!" if idle > USAGE_MAX_IDLE_DAYS else "✔",
             f"Registro de uso: {len(stamps)} lecturas, última hace {idle} días" + (" — ¿se ha parado el hook?" if idle > USAGE_MAX_IDLE_DAYS else ""))

    reviews = ROOT / "reviews"
    pending = [p.name for p in sorted(reviews.glob("propuesta-*.md")) if "Estado: pendiente" in p.read_text(encoding="utf-8")[:600]]
    if pending:
        line("!", f"Propuestas pendientes de tu OK: {', '.join(pending)}")
    states = sorted(reviews.glob("estado-*.md"))
    if states:
        age = (now.date() - datetime.date.fromisoformat(states[-1].stem[len("estado-"):])).days
        line("!" if age > REVIEW_MAX_DAYS else "✔", f"Última revisión hace {age} días" + (" — ¿se ha parado la tarea programada?" if age > REVIEW_MAX_DAYS else ""))
    else:
        line("!", "Sin revisiones todavía → python skills_index.py check")

    rows = build_index.stats(files, catalog, active)
    line("✔", f"Coste de una consulta: {rows[0][1]} tokens el índice + entre {min(t for _, t in rows[1:])} y {max(t for _, t in rows[1:])} el dominio")
    print("\nTodo en orden." if not problems else f"\n{problems} fallo(s). Arriba se indica cómo arreglar cada uno.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    utf8_stdout()
    main()
