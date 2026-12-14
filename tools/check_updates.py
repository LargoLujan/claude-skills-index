"""Comprobación determinista del índice (sin LLM): versiones, fuentes archivadas o borradas, licencias y uso.

Para cada skill descargada compara el commit fijado con los commits posteriores que tocan SU ruta (no cuenta
cambios en otras partes del repo), y mira si el repo está archivado, si la ruta ya no existe o si cambió la
licencia. Para los enlaces de GitHub mira si el repo existe, está archivado y cuándo se movió por última vez.
Resume el uso registrado por el hook (usage/usage.jsonl).

Escribe reviews/estado-AAAA-MM-DD.md y .json. No modifica nada más.

Uso:
    python tools/check_updates.py
"""
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ghread  # noqa: E402
from _common import ROOT, enabled_domains, load_catalog, mode_of, utf8_stdout  # noqa: E402

STALE_DAYS = 365          # repo sin movimiento en un año
USAGE_WINDOW_DAYS = 60    # antes de esto, «sin uso» no significa nada


USAGE_STALE_DAYS = 21     # sin lecturas en este tiempo, el registro de uso probablemente está parado


def gh(path: str):
    """Solo lectura: GET a la API de GitHub (ver tools/ghread.py)."""
    return ghread.get(path)


def parse_date(s: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def repo_of_url(url: str):
    m = re.match(r"https://github\.com/([^/]+)/([^/#?]+)", url or "")
    return f"{m.group(1)}/{m.group(2)}" if m else None


def main():
    utf8_stdout()
    catalog = load_catalog()
    active = set(enabled_domains(catalog))
    now = datetime.datetime.now(datetime.timezone.utc)
    today = now.date().isoformat()

    repos = {}

    def repo_info(repo):
        if repo not in repos:
            data, err = gh(f"repos/{repo}")
            repos[repo] = {"error": err} if err else {
                "archived": data.get("archived", False),
                "license": (data.get("license") or {}).get("spdx_id"),
                "pushed_at": data.get("pushed_at"),
                "branch": data.get("default_branch"),
                "full_name": data.get("full_name"),
            }
        return repos[repo]

    vendored, links = [], []
    for e in catalog["skills"]:
        mode = mode_of(e)
        if e["domain"] not in active:
            continue
        if mode in ("vendor", "support"):
            info = repo_info(e["repo"])
            row = {"name": e["name"], "domain": e["domain"], "repo": e["repo"], "path": e["path"], "commit": e.get("commit")}
            if info.get("error"):
                row["status"] = "repo-inaccesible"
                row["detail"] = info["error"]
                vendored.append(row)
                continue
            row["archived"] = info["archived"]
            if e.get("license") and info["license"] and info["license"] not in (e["license"], "NOASSERTION", "NONE"):
                row["license_change"] = f"{e['license']} → {info['license']}"
            path = e["path"].strip("/")
            # ¿Sigue existiendo la ruta en la rama principal?
            if path:
                _, err = gh(f"repos/{e['repo']}/contents/{quote(path)}?ref={info['branch']}")
                row["path_deleted"] = bool(err and err.startswith("404"))
            # Commits posteriores al fijado que tocan la ruta.
            pinned, err = gh(f"repos/{e['repo']}/commits/{e.get('commit')}") if e.get("commit") else (None, "sin commit")
            if err:
                row["status"] = "commit-desconocido"
                row["detail"] = err
                vendored.append(row)
                continue
            since = pinned["commit"]["committer"]["date"]
            q = f"repos/{e['repo']}/commits?sha={info['branch']}&since={since}&per_page=30"
            if path:
                q += f"&path={quote(path)}"
            newer, _ = gh(q)
            newer = [c for c in (newer or []) if c["sha"] != e.get("commit")]
            row["commits_newer"] = len(newer)
            row["last_change"] = newer[0]["commit"]["committer"]["date"] if newer else None
            row["newer_messages"] = [c["commit"]["message"].splitlines()[0][:90] for c in newer[:5]]
            if row.get("path_deleted"):
                row["status"] = "ruta-borrada"
            elif row["archived"]:
                row["status"] = "archivado"
            elif newer:
                row["status"] = "actualizable"
            else:
                row["status"] = "al-dia"
            vendored.append(row)
        elif mode == "link":
            repo = repo_of_url(e.get("url", ""))
            row = {"name": e["name"], "domain": e["domain"], "url": e.get("url")}
            if repo:
                info = repo_info(repo)
                if info.get("error"):
                    row["status"] = "inaccesible"
                    row["detail"] = info["error"]
                else:
                    age = (now - parse_date(info["pushed_at"])).days if info.get("pushed_at") else None
                    row["pushed_days_ago"] = age
                    row["status"] = "archivado" if info["archived"] else ("parado" if age and age > STALE_DAYS else "vivo")
            else:
                row["status"] = "no-github"
            links.append(row)

    # Uso registrado por el hook.
    usage_file = ROOT / "usage" / "usage.jsonl"
    counts, last, by_agent = Counter(), {}, defaultdict(Counter)
    first_ts = None
    if usage_file.exists():
        for line in usage_file.read_text(encoding="utf-8").splitlines():
            try:
                u = json.loads(line)
            except ValueError:
                continue
            key = u.get("skill")
            counts[key] += 1
            last[key] = max(last.get(key, ""), u.get("ts", ""))
            by_agent[key][u.get("agent_type") or "principal"] += 1
            first_ts = min(first_ts or u.get("ts", ""), u.get("ts", ""))
    window_days = (now - parse_date(first_ts)).days if first_ts else 0
    last_ts = max(last.values()) if last else None
    idle_days = (now - parse_date(last_ts)).days if last_ts else None
    usage_stalled = idle_days is not None and idle_days > USAGE_STALE_DAYS
    usage_ok = window_days >= USAGE_WINDOW_DAYS and not usage_stalled

    result = {
        "date": today,
        "usage_window_days": window_days,
        "usage_window_enough": usage_ok,
        "usage_idle_days": idle_days,
        "usage_stalled": usage_stalled,
        "vendored": vendored,
        "links": links,
        "usage": {k: {"count": counts[k], "last": last.get(k), "by_agent": dict(by_agent[k])} for k in counts},
    }
    out_dir = ROOT / "reviews"
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"estado-{today}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Informe legible.
    by_status = defaultdict(list)
    for r in vendored:
        by_status[r["status"]].append(r)
    L = [f"# Estado del índice — {today}", "",
         "Generado por `tools/check_updates.py` (sin LLM). Base para la propuesta de revisión.", "",
         f"- Skills descargadas: {len(vendored)} · al día: {len(by_status['al-dia'])} · actualizables: {len(by_status['actualizable'])}"
         f" · archivadas: {len(by_status['archivado'])} · ruta borrada: {len(by_status['ruta-borrada'])}"
         f" · con error: {len(by_status['repo-inaccesible']) + len(by_status['commit-desconocido'])}",
         f"- Enlaces: {len(links)} · archivados: {sum(1 for l in links if l['status'] == 'archivado')}"
         f" · parados más de {STALE_DAYS} días: {sum(1 for l in links if l['status'] == 'parado')}"
         f" · inaccesibles: {sum(1 for l in links if l['status'] == 'inaccesible')}",
         f"- Uso registrado: {sum(counts.values())} lecturas de {len(counts)} skills en {window_days} días."
         + (f" **Registro parado**: última lectura hace {idle_days} días; revisa el hook con `python skills_index.py doctor`."
            if usage_stalled else "")
         + ("" if usage_ok else f" **Ventana insuficiente** (< {USAGE_WINDOW_DAYS} días útiles): no proponer quitar por falta de uso."),
         ""]
    for status, title in (("ruta-borrada", "Ruta borrada en origen"), ("archivado", "Repo archivado"),
                          ("actualizable", "Con cambios en origen desde el commit fijado"),
                          ("repo-inaccesible", "Repo inaccesible"), ("commit-desconocido", "Commit fijado no encontrado")):
        rows = by_status.get(status)
        if not rows:
            continue
        L += [f"## {title}", ""]
        for r in rows:
            extra = ""
            if status == "actualizable":
                extra = f" — {r['commits_newer']} commits, último {r['last_change'][:10]}: " + "; ".join(r["newer_messages"][:3])
            if r.get("license_change"):
                extra += f" — **licencia cambiada: {r['license_change']}**"
            if r.get("detail"):
                extra += f" — {r['detail']}"
            L.append(f"- `{r['domain']}/{r['name']}` ({r['repo']}){extra}")
        L.append("")
    lic = [r for r in vendored if r.get("license_change")]
    if lic and not any(r["status"] == "actualizable" for r in lic):
        L += ["## Cambios de licencia", ""] + [f"- `{r['domain']}/{r['name']}`: {r['license_change']}" for r in lic] + [""]
    bad_links = [l for l in links if l["status"] in ("archivado", "parado", "inaccesible")]
    if bad_links:
        L += ["## Enlaces a revisar", ""]
        L += [f"- `{l['domain']}/{l['name']}`: {l['status']}" + (f" ({l.get('pushed_days_ago')} días sin push)" if l.get("pushed_days_ago") else "") for l in bad_links]
        L.append("")
    L += ["## Uso por skill", ""]
    support = {e["name"] for e in catalog["skills"] if mode_of(e) == "support"}
    names = sorted({(r["domain"], r["name"]) for r in vendored if r["name"] not in support})
    for d, n in names:
        c = counts.get(n, 0)
        L.append(f"- `{d}/{n}`: {c} lecturas" + (f", última {last[n][:10]}" if n in last else ""))
    (out_dir / f"estado-{today}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"reviews/estado-{today}.md: {len(by_status['actualizable'])} actualizables, "
          f"{len(by_status['archivado']) + len(by_status['ruta-borrada'])} a quitar o sustituir, "
          f"{len(bad_links)} enlaces a revisar, uso {sum(counts.values())} lecturas en {window_days} días")


if __name__ == "__main__":
    main()
