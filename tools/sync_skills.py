"""Descarga (vendoriza) las skills de catalog.json a un commit fijo.

Uso:
    python tools/sync_skills.py              # trae las que faltan o no coinciden con su commit
    python tools/sync_skills.py --update     # vuelve a la punta de `ref` y actualiza el commit
    python tools/sync_skills.py --only a,b   # solo esas skills (por nombre)
    python tools/sync_skills.py --all        # todos los dominios, no solo los activos en local.json

Solo descarga de github.com por https, siempre al commit fijado en catalog.json. No ejecuta nada de lo que baja.

Cada skill queda en domains/<dominio>/skills/<nombre>/ con un .source.json de procedencia
y, si el repo tiene LICENSE en la raíz, una copia LICENSE.upstream.
"""
import argparse
import datetime
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, enabled_domains, load_catalog, save_catalog, tree_hash, utf8_stdout  # noqa: E402

REPO_RE = __import__("re").compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING")


def git(*args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def rmtree(path):
    def force(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=force)
    else:
        shutil.rmtree(path, onerror=force)


def dest_of(entry):
    """skills/<name> por defecto; `dest` (relativo al dominio) para carpetas de apoyo como `common`."""
    return ROOT / "domains" / entry["domain"] / (entry.get("dest") or f"skills/{entry['name']}")


def needs_sync(entry, update):
    if entry.get("mode", "vendor") not in ("vendor", "support"):
        return False
    if update or not entry.get("commit"):
        return True
    src = dest_of(entry) / ".source.json"
    if not src.exists():
        return True
    meta = json.loads(src.read_text(encoding="utf-8"))
    if meta.get("commit") != entry["commit"]:
        return True
    # Mismo commit pero contenido tocado en local: se vuelve a bajar.
    return bool(meta.get("content_sha256")) and meta["content_sha256"] != tree_hash(dest_of(entry))


def fetch(repo, rev, entries, workdir):
    """Sparse checkout de las rutas de `entries` (y LICENSE de la raíz) en `rev`."""
    if not REPO_RE.match(repo):
        raise RuntimeError(f"repo no válido: {repo!r}")
    d = tempfile.mkdtemp(dir=workdir)
    git("init", "-q", cwd=d)
    git("config", "core.longpaths", "true", cwd=d)
    git("config", "core.autocrlf", "false", cwd=d)
    git("remote", "add", "origin", f"https://github.com/{repo}.git", cwd=d)
    # Una skill en la raíz del repo (path vacío) necesita el checkout completo.
    if all(e["path"].strip("/") for e in entries):
        patterns = [f"/{n}" for n in LICENSE_NAMES]
        for e in entries:
            p = e["path"].strip("/")
            patterns.append(f"/{p}" if e.get("kind") == "file" else f"/{p}/")
        git("sparse-checkout", "set", "--no-cone", *patterns, cwd=d)
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", rev, cwd=d)
    git("checkout", "-q", "FETCH_HEAD", cwd=d)
    return Path(d), git("rev-parse", "HEAD", cwd=d)


def wrapper_skill(entry, filename):
    url = f"https://github.com/{entry['repo']}/blob/{entry['commit']}/{entry['path']}"
    return (
        "---\n"
        f"name: {entry['name']}\n"
        f"description: {entry['description']}\n"
        "---\n\n"
        f"# {entry['name']}\n\n"
        f"Adaptado de [{entry['repo']}/{entry['path']}]({url}) ({entry.get('license', '?')}). "
        f"Formato original: {entry.get('original_type', 'fichero suelto')}.\n\n"
        f"Lee `{filename}` en esta carpeta y aplica sus indicaciones a la tarea actual.\n"
    )


def install(entry, checkout, sha):
    src = checkout / entry["path"].strip("/")
    if not src.exists():
        raise FileNotFoundError(f"{entry['repo']}: no existe {entry['path']} en {sha[:7]}")
    dest = dest_of(entry)
    if dest.exists():
        rmtree(dest)
    entry["commit"] = sha
    if entry.get("kind") == "file":
        dest.mkdir(parents=True)
        shutil.copy2(src, dest / src.name)
        (dest / "SKILL.md").write_text(wrapper_skill(entry, src.name), encoding="utf-8")
    else:
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns(".git", ".github"))
    if not any((dest / n).exists() for n in LICENSE_NAMES):
        for n in LICENSE_NAMES:
            if (checkout / n).exists():
                shutil.copy2(checkout / n, dest / "LICENSE.upstream")
                break
        else:
            # Sin fichero de licencia en el repo: deja constancia de dónde se declara.
            (dest / "LICENSE.note.md").write_text(
                f"Licencia declarada: {entry.get('license', '?')}. {entry.get('license_note', '')}\n"
                f"Origen: https://github.com/{entry['repo']}/tree/{sha}/{entry['path']}\n",
                encoding="utf-8",
            )
    source = {
        "repo": entry["repo"],
        "path": entry["path"],
        "ref": entry.get("ref", "HEAD"),
        "commit": sha,
        "license": entry.get("license"),
        "license_note": entry.get("license_note"),
        "url": f"https://github.com/{entry['repo']}/tree/{sha}/{entry['path']}",
        "fetched_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "content_sha256": tree_hash(dest),
    }
    (dest / ".source.json").write_text(json.dumps(source, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true", help="ir a la punta de ref en vez del commit fijado")
    ap.add_argument("--only", default="", help="nombres separados por comas")
    ap.add_argument("--all", action="store_true", help="todos los dominios, no solo los activos")
    args = ap.parse_args()

    catalog = load_catalog()
    only = {n.strip() for n in args.only.split(",") if n.strip()}
    active = set(catalog["domains"]) if args.all else set(enabled_domains(catalog))
    todo = [
        e for e in catalog["skills"]
        if e["domain"] in active and (not only or e["name"] in only) and needs_sync(e, args.update)
    ]
    if not todo:
        print("Nada que sincronizar.")
        return

    groups = defaultdict(list)
    for e in todo:
        rev = e.get("ref", "HEAD") if args.update or not e.get("commit") else e["commit"]
        groups[(e["repo"], rev)].append(e)

    errors = []
    with tempfile.TemporaryDirectory(prefix="skills_sync_") as work:
        for (repo, rev), entries in groups.items():
            try:
                checkout, sha = fetch(repo, rev, entries, work)
            except RuntimeError as exc:
                errors.append(f"{repo}@{rev}: {exc}")
                continue
            for e in entries:
                try:
                    install(e, checkout, sha)
                    print(f"OK  {e['domain']}/{e['name']}  <- {repo}@{sha[:7]}")
                except (FileNotFoundError, OSError) as exc:
                    errors.append(f"{e['name']}: {exc}")

    save_catalog(catalog)
    if errors:
        print("\nERRORES:")
        for err in errors:
            print("  -", err)
        sys.exit(1)


if __name__ == "__main__":
    utf8_stdout()
    main()
