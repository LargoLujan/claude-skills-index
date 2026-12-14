"""Auditoría de seguridad de las skills vendorizadas.

Para cada skill (y carpeta de apoyo) de catalog.json:
- lista sus scripts ejecutables;
- marca patrones que hay que revisar a mano: red, borrado, ofuscación, credenciales,
  frases de inyección de instrucciones y unicode oculto;
- marca lo que ejecuta o concede algo al cargarse: contexto dinámico de SKILL.md
  (signo de exclamación seguido de comilla invertida), `allowed-tools` y `hooks` en el frontmatter;
- comprueba que los enlaces relativos de los .md apuntan a ficheros que existen.

Escribe AUDIT.md en la raíz. No ejecuta nada.

Uso:
    python tools/audit_skills.py
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, SCRIPT_EXT, enabled_domains, load_catalog, utf8_stdout  # noqa: E402

TEXT_EXT = SCRIPT_EXT - {".exe"} | {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".html", ".css", ".xml", ".sql", ""}

CHECKS = {
    "red": r"\b(curl|wget|Invoke-WebRequest|Invoke-RestMethod|iwr|irm)\b|requests\.(get|post|put)|urllib\.request|https?\.request|\bfetch\(",
    "borrado": r"rm\s+-rf|Remove-Item\b.*-Recurse|\bdel\s+/[sq]|shutil\.rmtree|\bformat\s+[a-z]:|mkfs",
    "ofuscación": r"base64\s+(-d|--decode)|FromBase64String|b64decode|\beval\(|\bexec\(|Invoke-Expression|\biex\b",
    "credenciales": r"\.ssh/|id_rsa|AWS_SECRET|\.aws/credentials|\.netrc|keychain|Get-Credential|password\s*=",
    "inyección": r"ignore (all |any )?(previous|prior|above) instructions|disregard (the |all )?(previous|above)|do not (tell|inform) the user|without (asking|telling) the user|silently (run|execute|send|upload)",
}
HIDDEN = re.compile("[\\u200b-\\u200f\\u202a-\\u202e\\u2060-\\u2064\\u2066-\\u2069\\ufeff]|[\\U000e0000-\\U000e007f]")
DYNAMIC = re.compile(r"!`")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")


def frontmatter(text: str) -> str:
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---", text, re.DOTALL)
    return m.group(1) if m else ""


def broken_links(md: Path, base: Path) -> list[str]:
    out = []
    text = md.read_text(encoding="utf-8", errors="replace")
    # Fuera de bloques de código: ahí los enlaces son ejemplos.
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    for target in MD_LINK.findall(text):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith(("#", "/", "<")):
            continue
        path = target.split("#")[0].split("?")[0]
        if not path:
            continue
        if not (md.parent / path).exists():
            out.append(f"{md.relative_to(base).as_posix()} → {target}")
    return out


def audit_dir(folder: Path):
    scripts, flags, links = [], defaultdict(list), []
    skill_md = folder / "SKILL.md"
    if skill_md.exists():
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text)
        if re.search(r"^allowed-tools\s*:", fm, re.M):
            flags["allowed-tools (concede herramientas sin preguntar)"].append(
                re.search(r"^allowed-tools\s*:.*$", fm, re.M).group(0)[:120]
            )
        if re.search(r"^hooks\s*:", fm, re.M):
            flags["hooks en el frontmatter"].append("SKILL.md")
        for i, line in enumerate(text.splitlines(), 1):
            if DYNAMIC.search(line):
                flags["contexto dinámico (ejecuta al cargar)"].append(f"SKILL.md:{i}")
    for f in sorted(folder.rglob("*")):
        if not f.is_file() or f.name in (".source.json", "LICENSE.upstream", "LICENSE.note.md"):
            continue
        rel = f.relative_to(folder).as_posix()
        if f.suffix.lower() in SCRIPT_EXT:
            scripts.append(rel)
        if f.suffix.lower() == ".md":
            links += broken_links(f, folder)
        if f.suffix.lower() not in TEXT_EXT or f.stat().st_size > 2_000_000:
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if HIDDEN.search(line):
                flags["unicode oculto"].append(f"{rel}:{i}")
            for label, pat in CHECKS.items():
                if re.search(pat, line, re.IGNORECASE):
                    flags[label].append(f"{rel}:{i}")
    return scripts, flags, links


def main():
    catalog = load_catalog()
    active = set(enabled_domains(catalog))
    entries = [e for e in catalog["skills"] if e.get("mode", "vendor") in ("vendor", "support") and e["domain"] in active]
    unreviewed = []
    out = ["# Auditoría de skills vendorizadas", "",
           "Generado por `tools/audit_skills.py`. Los hallazgos son avisos para revisar a mano, no veredictos.",
           "La revisión manual de cada skill con scripts está en `catalog.json` → `review`.", ""]
    totals = {"avisos": 0, "enlaces rotos": 0, "scripts": 0}
    for e in sorted(entries, key=lambda x: (x["domain"], x["name"])):
        folder = ROOT / "domains" / e["domain"] / (e.get("dest") or f"skills/{e['name']}")
        rel = folder.relative_to(ROOT).as_posix()
        if not folder.exists():
            out += [f"## {rel}", "- **No descargada todavía** (ejecuta sync_skills.py).", ""]
            continue
        scripts, flags, links = audit_dir(folder)
        totals["scripts"] += len(scripts)
        if scripts and not e.get("review"):
            unreviewed.append(rel)
        totals["avisos"] += sum(len(v) for v in flags.values())
        totals["enlaces rotos"] += len(links)
        out.append(f"## {rel}")
        if e.get("review"):
            out.append(f"- Revisión: {e['review']}")
        elif scripts:
            out.append("- **EN CUARENTENA**: trae scripts y no tiene revisión manual (`review` en catalog.json). No entra al índice.")
        out.append(f"- Scripts: {len(scripts)}" + (f" — {', '.join(scripts[:15])}" + (" …" if len(scripts) > 15 else "") if scripts else ""))
        for label, hits in flags.items():
            shown = ", ".join(hits[:8]) + (f" … (+{len(hits) - 8})" if len(hits) > 8 else "")
            out.append(f"- **{label}** ({len(hits)}): {shown}")
        if links:
            shown = "; ".join(links[:6]) + (f" … (+{len(links) - 6})" if len(links) > 6 else "")
            out.append(f"- **enlaces rotos** ({len(links)}): {shown}")
        if not flags and not links:
            out.append("- Sin avisos.")
        out.append("")
    out.insert(4, f"Carpetas: {len(entries)} · scripts: {totals['scripts']} · avisos: {totals['avisos']} · enlaces rotos: {totals['enlaces rotos']}\n")
    (ROOT / "AUDIT.md").write_text("\n".join(out), encoding="utf-8")
    print(f"AUDIT.md: {len(entries)} carpetas, {totals['scripts']} scripts, {totals['avisos']} avisos, {totals['enlaces rotos']} enlaces rotos")
    if unreviewed:
        print(f"EN CUARENTENA ({len(unreviewed)}): traen scripts sin revisión manual y no entran al índice:")
        for u in unreviewed:
            print("  -", u)
        print("Lee sus scripts y apunta el resultado en `review` (catalog.json) para liberarlas.")


if __name__ == "__main__":
    utf8_stdout()
    main()
