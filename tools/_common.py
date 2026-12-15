"""Shared pieces for the index tools. Standard library only."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog.json"
LOCAL = ROOT / "local.json"          # settings for this machine (not committed)
# Documents, data and images. Any other file in a skill counts as a script: an unknown type has to be read, not trusted.
DOC_EXT = {".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml", ".xml", ".csv", ".css",
           ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf"}
DOC_NAMES = re.compile(r"(licen[cs]e|notice|copying|readme|changelog)(\.upstream)?|\.gitignore|\.gitattributes", re.IGNORECASE)
PROGRAM_START = (b"#!", b"MZ", b"\x7fELF")   # a script or a binary, whatever its name says
META_FILES = (".source.json", "LICENSE.upstream", "LICENSE.note.md")


def utf8_stdout():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def save_catalog(catalog: dict):
    CATALOG.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_local() -> dict:
    if LOCAL.exists():
        try:
            return json.loads(LOCAL.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    return {}


def save_local(data: dict):
    LOCAL.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def enabled_domains(catalog: dict) -> list:
    """Domains active on this machine. Without local.json, all of them."""
    chosen = load_local().get("domains")
    if not chosen:
        return list(catalog["domains"])
    return [d for d in catalog["domains"] if d in chosen]


def mode_of(entry: dict) -> str:
    return entry.get("mode", "vendor")


def skill_dir(entry: dict) -> Path:
    """skills/<name> by default; `dest` (relative to the domain) for support folders."""
    return ROOT / "domains" / entry["domain"] / (entry.get("dest") or f"skills/{entry['name']}")


def tree_hash(folder: Path) -> str:
    """sha256 of a skill's content (paths and bytes), excluding the provenance files."""
    h = hashlib.sha256()
    for f in sorted(p for p in folder.rglob("*") if p.is_file() and p.name not in META_FILES):
        h.update(f.relative_to(folder).as_posix().encode("utf-8") + b"\0")
        h.update(f.read_bytes() + b"\0")
    return h.hexdigest()


def is_script(path: Path) -> bool:
    if path.suffix.lower() not in DOC_EXT and not DOC_NAMES.fullmatch(path.name):
        return True
    with path.open("rb") as f:
        return f.read(4).startswith(PROGRAM_START)


def count_scripts(folder: Path) -> int:
    return sum(1 for p in folder.rglob("*") if p.is_file() and p.name not in META_FILES and is_script(p))


def frontmatter(text: str) -> dict:
    """name and description from a SKILL.md frontmatter, with no external dependencies."""
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---\s*(\n|$)", text, re.DOTALL)
    out = {"_raw": m.group(1) if m else ""}
    for key in ("name", "description"):
        km = re.search(rf"^{key}:\s*(.+)$", out["_raw"], re.MULTILINE)
        if km:
            out[key] = km.group(1).strip().strip("'\"")
    return out


def est_tokens(text: str) -> int:
    """Rough estimate (4 characters per token); good for comparing, not for billing."""
    return (len(text) + 3) // 4
