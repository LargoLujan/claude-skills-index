"""Deterministic check of the index (no LLM): versions, archived or deleted sources, licenses and usage.

For each downloaded skill it compares the pinned commit with later commits that touch ITS path (changes elsewhere
in the repo do not count), and checks whether the repo is archived, the path is gone or the license changed. For
GitHub links it checks that the repo exists, whether it is archived and when it last moved. It also summarizes the
usage recorded by the hook (usage/usage.jsonl). All GitHub access is read-only (tools/ghread.py).

Two optional catalog fields keep the report down to what needs a decision:
- "hold": {"seen": "<sha>", "reason": "..."}  keeps a skill at its pin on purpose. It is listed as held until its
  path changes again after commit <sha>; then it is updatable like any other.
- "repo_license"  the license of the repository, when the skill's own folder declares a different one.

Writes reviews/status-YYYY-MM-DD.md and .json ("to_do" counts what needs a decision). Changes nothing else.

Usage:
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

STALE_DAYS = 365          # repo with no activity for a year
USAGE_WINDOW_DAYS = 60    # before this, "unused" means nothing
USAGE_STALE_DAYS = 21     # no reads for this long means the usage log has probably stalled


def gh(path: str):
    """Read-only: GET against the GitHub API (see tools/ghread.py)."""
    return ghread.get(path)


def parse_date(s: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def code_span(text: str) -> str:
    """Upstream text goes into GitHub issues: as code, an @name or a #123 in it notifies and links nobody."""
    return "`" + text.replace("`", "'") + "`"


def repo_of_url(url: str):
    m = re.match(r"https://github\.com/([^/]+)/([^/#?]+)", url or "")
    return f"{m.group(1)}/{m.group(2)}" if m else None


def main():
    utf8_stdout()
    catalog = load_catalog()
    active = set(enabled_domains(catalog))
    now = datetime.datetime.now(datetime.timezone.utc)
    today = datetime.date.today().isoformat()   # local date, like the run log and the proposal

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
                row["status"] = "repo-unreachable"
                row["detail"] = info["error"]
                vendored.append(row)
                continue
            row["archived"] = info["archived"]
            expected = e.get("repo_license") or e.get("license")
            if expected and info["license"] and info["license"] not in (expected, "NOASSERTION", "NONE"):
                row["license_change"] = f"{expected} → {info['license']}"
            path = e["path"].strip("/")
            # Does the path still exist on the default branch?
            if path:
                _, err = gh(f"repos/{e['repo']}/contents/{quote(path)}?ref={info['branch']}")
                row["path_deleted"] = bool(err and err.startswith("404"))
            # Commits after the pinned one that touch the path.
            pinned, err = gh(f"repos/{e['repo']}/commits/{e.get('commit')}") if e.get("commit") else (None, "no commit")
            if err:
                row["status"] = "commit-unknown"
                row["detail"] = err
                vendored.append(row)
                continue
            since = pinned["commit"]["committer"]["date"]
            q = f"repos/{e['repo']}/commits?sha={info['branch']}&since={since}&per_page=30"
            if path:
                q += f"&path={quote(path)}"
            newer, err = gh(q)
            if err:   # without this list "current" would be a guess
                row["status"] = "commit-unknown"
                row["detail"] = err
                vendored.append(row)
                continue
            newer = [c for c in (newer or []) if c["sha"] != e.get("commit")]
            row["commits_newer"] = len(newer)
            row["last_change"] = newer[0]["commit"]["committer"]["date"] if newer else None
            row["newer_messages"] = [c["commit"]["message"].splitlines()[0][:90] for c in newer[:5]]
            if row.get("path_deleted"):
                row["status"] = "path-deleted"
            elif row["archived"]:
                row["status"] = "archived"
            elif newer and newer[0]["sha"] == (e.get("hold") or {}).get("seen"):
                row["status"] = "held"
                row["detail"] = e["hold"]["reason"]
            elif newer:
                row["status"] = "updatable"
            else:
                row["status"] = "current"
            vendored.append(row)
        elif mode == "link":
            repo = repo_of_url(e.get("url", ""))
            row = {"name": e["name"], "domain": e["domain"], "url": e.get("url")}
            if repo:
                info = repo_info(repo)
                if info.get("error"):
                    row["status"] = "unreachable"
                    row["detail"] = info["error"]
                else:
                    age = (now - parse_date(info["pushed_at"])).days if info.get("pushed_at") else None
                    row["pushed_days_ago"] = age
                    row["status"] = "archived" if info["archived"] else ("stale" if age and age > STALE_DAYS else "alive")
            else:
                row["status"] = "non-github"
            links.append(row)

    # Usage recorded by the hook.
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
            by_agent[key][u.get("agent_type") or "main"] += 1
            first_ts = min(first_ts or u.get("ts", ""), u.get("ts", ""))
    window_days = (now - parse_date(first_ts)).days if first_ts else 0
    last_ts = max(last.values()) if last else None
    idle_days = (now - parse_date(last_ts)).days if last_ts else None
    usage_stalled = idle_days is not None and idle_days > USAGE_STALE_DAYS
    usage_ok = window_days >= USAGE_WINDOW_DAYS and not usage_stalled

    lic = [r for r in vendored if r.get("license_change")]
    bad_links = [l for l in links if l["status"] in ("archived", "stale", "unreachable")]
    to_do = sum(1 for r in vendored if r["status"] not in ("current", "held") or r.get("license_change")) + len(bad_links)

    result = {
        "date": today,
        "domains_checked": sorted(active),
        "to_do": to_do,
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
    (out_dir / f"status-{today}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Human-readable report.
    by_status = defaultdict(list)
    for r in vendored:
        by_status[r["status"]].append(r)
    L = [f"# Index status — {today}", "",
         "Generated by `tools/check_updates.py` (no LLM). Input for the review proposal.", "",
         f"**{to_do} item(s) need a decision.**" if to_do else "**Nothing needs a decision.**", "",
         f"- Domains checked: {len(active)} of {len(catalog['domains'])}"
         + ("" if len(active) == len(catalog["domains"]) else " (the ones active on this machine, see `local.json`)"),
         f"- Skills downloaded: {len(vendored)} · current: {len(by_status['current'])} · updatable: {len(by_status['updatable'])}"
         f" · held on purpose: {len(by_status['held'])}"
         f" · archived: {len(by_status['archived'])} · path deleted: {len(by_status['path-deleted'])}"
         f" · errors: {len(by_status['repo-unreachable']) + len(by_status['commit-unknown'])}",
         f"- Links: {len(links)} · archived: {sum(1 for l in links if l['status'] == 'archived')}"
         f" · stale for over {STALE_DAYS} days: {sum(1 for l in links if l['status'] == 'stale')}"
         f" · unreachable: {sum(1 for l in links if l['status'] == 'unreachable')}",
         f"- Usage recorded: {sum(counts.values())} reads of {len(counts)} skills over {window_days} days."
         + (f" **Log stalled**: last read {idle_days} days ago; check the hook with `python skills_index.py doctor`."
            if usage_stalled else "")
         + ("" if usage_ok else f" **Window too short** (< {USAGE_WINDOW_DAYS} useful days): do not propose removals for lack of use."),
         ""]
    for status, title in (("path-deleted", "Path deleted upstream"), ("archived", "Repo archived"),
                          ("updatable", "Changed upstream since the pinned commit"),
                          ("repo-unreachable", "Repo unreachable"), ("commit-unknown", "Could not be compared with upstream"),
                          ("held", "Held at its pin on purpose")):
        rows = by_status.get(status)
        if not rows:
            continue
        L += [f"## {title}", ""]
        for r in rows:
            extra = ""
            if status == "updatable":
                extra = f" — {r['commits_newer']} commits, latest {r['last_change'][:10]}: " + "; ".join(code_span(m) for m in r["newer_messages"][:3])
            if r.get("detail"):
                extra += f" — {r['detail']}"
            L.append(f"- `{r['domain']}/{r['name']}` ({r['repo']}){extra}")
        L.append("")
    if lic:
        L += ["## License changes", ""] + [f"- `{r['domain']}/{r['name']}`: {r['license_change']}" for r in lic] + [""]
    if bad_links:
        L += ["## Links to review", ""]
        L += [f"- `{l['domain']}/{l['name']}`: {l['status']}" + (f" ({l.get('pushed_days_ago')} days without a push)" if l.get("pushed_days_ago") else "") for l in bad_links]
        L.append("")
    if counts:   # with no usage log, as in CI, this would be every skill with 0 reads
        L += ["## Usage by skill", ""]
        support = {e["name"] for e in catalog["skills"] if mode_of(e) == "support"}
        for d, n in sorted({(r["domain"], r["name"]) for r in vendored if r["name"] not in support}):
            L.append(f"- `{d}/{n}`: {counts.get(n, 0)} reads" + (f", last {last[n][:10]}" if n in last else ""))
    (out_dir / f"status-{today}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"reviews/status-{today}.md: {len(by_status['updatable'])} updatable, "
          f"{len(by_status['held'])} held, "
          f"{len(by_status['archived']) + len(by_status['path-deleted'])} to remove or replace, "
          f"{len(bad_links)} links to review, usage {sum(counts.values())} reads over {window_days} days")


if __name__ == "__main__":
    main()
