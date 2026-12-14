"""Instala (o quita) el índice en Claude Code: skills propias, agentes y los dos hooks.

Qué toca, y nada más:
- ~/.claude/skills/<skill>/     las skills de user-skills/ (router, orquestador, kickoff-proyecto, revisar-indice)
- ~/.claude/agents/<agente>.md  los agentes de orchestrator/agents/
- ~/.claude/settings.json       añade dos hooks (uso y aviso de propuestas); el resto del fichero no cambia

Garantías:
- `--dry-run` enseña el plan sin escribir nada.
- Antes de sobrescribir un fichero distinto se guarda copia en ~/.claude/backups/skills-index-<fecha>/.
- Se apunta todo en ~/.claude/skills-index.install.json, y `--uninstall` quita solo eso (y solo lo que no hayas
  cambiado tú después).
- No instala servidores MCP ni plugins: eso lo decide siempre el usuario.

Uso:
    python tools/install.py [--dry-run] [--no-agents] [--no-hooks]
    python tools/install.py --uninstall [--dry-run]

La carpeta de Claude Code se puede cambiar con la variable CLAUDE_CONFIG_DIR.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, enabled_domains, load_catalog, utf8_stdout  # noqa: E402

HOOKS = {"PostToolUse": ("Read", "log_usage.py"), "SessionStart": ("startup", "pending_review.py")}


def claude_home() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def router_description(catalog: dict) -> str:
    """La descripción del router es lo único que ocupa contexto siempre: solo nombra los dominios activos."""
    covers = "; ".join(catalog["domains"][d].get("trigger", catalog["domains"][d]["title"]) for d in enabled_domains(catalog))
    return (f"Local curated index of specialist skills and MCP servers at {ROOT.as_posix()} covering: {covers}. "
            "Use it at the start of any substantial task in those areas when no already-loaded skill covers it, "
            "and whenever the user asks which skills, tools or MCP servers exist for a topic.")


def render(text: str, catalog: dict) -> str:
    return text.replace("{{ROOT}}", ROOT.as_posix()).replace("{{ROUTER_DESCRIPTION}}", router_description(catalog))


def plan_files(catalog: dict, agents: bool) -> dict:
    """{destino: bytes} de todo lo que se copiaría."""
    home, out = claude_home(), {}
    for src in sorted((ROOT / "user-skills").rglob("*")):
        if src.is_file():
            rel = src.relative_to(ROOT / "user-skills")
            data = render(src.read_text(encoding="utf-8"), catalog).encode("utf-8") if src.suffix == ".md" else src.read_bytes()
            out[home / "skills" / rel] = data
    if agents:
        for src in sorted((ROOT / "orchestrator" / "agents").glob("*.md")):
            out[home / "agents" / src.name] = render(src.read_text(encoding="utf-8"), catalog).encode("utf-8")
    return out


def hook_command(script: str) -> str:
    return f'"{Path(sys.executable).as_posix()}" "{(ROOT / "tools" / script).as_posix()}"'


def is_ours(command: str) -> bool:
    return any(f"tools/{script}" in command.replace("\\", "/") for _, script in HOOKS.values())


def strip_hooks(settings: dict) -> bool:
    """Quita de settings los hooks de este índice. Devuelve True si cambió algo."""
    changed = False
    hooks = settings.get("hooks") or {}
    for event in list(hooks):
        groups = []
        for g in hooks[event]:
            kept = [h for h in g.get("hooks", []) if not is_ours(str(h.get("command", "")))]
            if len(kept) != len(g.get("hooks", [])):
                changed = True
            if kept:
                groups.append({**g, "hooks": kept})
        if groups:
            hooks[event] = groups
        else:
            del hooks[event]
            changed = True
    if not hooks:
        settings.pop("hooks", None)
    return changed


def add_hooks(settings: dict):
    strip_hooks(settings)
    hooks = settings.setdefault("hooks", {})
    for event, (matcher, script) in HOOKS.items():
        hooks.setdefault(event, []).append(
            {"matcher": matcher, "hooks": [{"type": "command", "command": hook_command(script), "timeout": 10}]})


def backup(path: Path, stamp: str, dry: bool):
    dest = claude_home() / "backups" / f"skills-index-{stamp}" / path.relative_to(claude_home())
    print(f"  copia de seguridad: {dest.as_posix()}")
    if not dry:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)


def install(args):
    catalog = load_catalog()
    home = claude_home()
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    manifest_path = home / "skills-index.install.json"
    manifest = {"root": ROOT.as_posix(), "files": {}, "hooks": not args.no_hooks}
    print(f"Destino: {home.as_posix()}" + ("  (simulación: no se escribe nada)" if args.dry_run else ""))
    for dest, data in plan_files(catalog, not args.no_agents).items():
        state = "nuevo"
        if dest.exists():
            if dest.read_bytes() == data:
                state = "sin cambios"
            else:
                state = "actualizado"
                backup(dest, stamp, args.dry_run)
        print(f"  [{state}] {dest.relative_to(home).as_posix()}")
        if not args.dry_run and state != "sin cambios":
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        manifest["files"][dest.relative_to(home).as_posix()] = sha(data)
    if not args.no_hooks:
        sp = home / "settings.json"
        try:
            settings = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
        except ValueError:
            print(f"  [error] {sp.as_posix()} no es JSON válido: no lo toco. Arréglalo o usa --no-hooks.")
            sys.exit(1)
        before = json.dumps(settings, sort_keys=True)
        add_hooks(settings)
        if json.dumps(settings, sort_keys=True) == before:
            print("  [sin cambios] settings.json (hooks ya registrados)")
        else:
            if sp.exists():
                backup(sp, stamp, args.dry_run)
            print("  [actualizado] settings.json: hooks PostToolUse(Read) y SessionStart(startup)")
            if not args.dry_run:
                home.mkdir(parents=True, exist_ok=True)
                sp.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not args.dry_run:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("Hecho. Reinicia Claude Code para que cargue las skills y los hooks.")


def uninstall(args):
    home = claude_home()
    manifest_path = home / "skills-index.install.json"
    if not manifest_path.exists():
        print("No hay instalación registrada en", manifest_path.as_posix())
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for rel, digest in manifest["files"].items():
        p = home / rel
        if not p.exists():
            continue
        if sha(p.read_bytes()) != digest:
            print(f"  [conservado] {rel} (lo has modificado tú)")
            continue
        print(f"  [quitado] {rel}")
        if not args.dry_run:
            p.unlink()
            if p.parent != home and not any(p.parent.iterdir()):
                p.parent.rmdir()
    sp = home / "settings.json"
    if sp.exists():
        settings = json.loads(sp.read_text(encoding="utf-8"))
        if strip_hooks(settings):
            print("  [actualizado] settings.json: hooks del índice quitados")
            if not args.dry_run:
                sp.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not args.dry_run:
        manifest_path.unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-agents", action="store_true")
    ap.add_argument("--no-hooks", action="store_true")
    ap.add_argument("--uninstall", action="store_true")
    args = ap.parse_args()
    (uninstall if args.uninstall else install)(args)


if __name__ == "__main__":
    utf8_stdout()
    main()
