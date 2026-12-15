"""Health check for the index: confirms in seconds that everything we promise still holds.

It looks at: a valid catalog, skills downloaded and intact (content hash), an up-to-date index, quarantine,
the Claude Code installation (skills, agents, hooks), a live usage log, pending proposals, the date of the last
review and whether the last scheduled one finished. It changes nothing. Exits 1 on any failure (x); warnings (!) do not count.

Usage:
    python tools/doctor.py
"""
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index  # noqa: E402
import install as inst  # noqa: E402
from _common import ROOT, enabled_domains, load_catalog, load_local, mode_of, skill_dir, tree_hash, utf8_stdout  # noqa: E402

REVIEW_MAX_DAYS = 21
USAGE_MAX_IDLE_DAYS = 21
OK, BAD, WARN = "\u2714", "\u2718", "!"
problems = 0


def line(mark: str, text: str):
    global problems
    if mark == BAD:
        problems += 1
    print(f" {mark} {text}")


def last_run(reviews: Path):
    """(mark, text) on how the last scheduled review ended, from its log. None if none ran here: `check` leaves no log."""
    logs = sorted((reviews / "runs").glob("*.log"))
    if not logs:
        return None
    day = logs[-1].stem
    text = logs[-1].read_text(encoding="utf-8-sig", errors="replace")
    text = re.split(r"(?m)^\[[^\]]+\] check_updates\s*$", text)[-1]   # the same day may hold several runs
    ended = re.search(r"done \(exit (-?\d*)\)", text)
    if "claude is not on PATH" in text:
        problem = "only wrote the status report, because claude was not on PATH"
    elif not ended:
        problem = "has not finished (still running, or it was cut off)"
    elif ended.group(1) != "0":
        problem = f"failed (exit {ended.group(1) or 'unknown'})"
    elif not any(p.stem[len("proposal-"):] >= day for p in reviews.glob("proposal-*.md")):
        problem = "ended without writing a proposal"
    else:
        return OK, f"Scheduled review of {day} finished and wrote its proposal"
    return WARN, f"Scheduled review of {day} {problem}: see reviews/runs/{day}.log"


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    line(OK if sys.version_info >= (3, 9) else BAD, f"Python {sys.version.split()[0]} (3.9 or newer)")
    line(OK if shutil.which("git") else BAD, "git available (sync needs it)")

    try:
        catalog = load_catalog()
    except ValueError as exc:
        line(BAD, f"catalog.json is not valid JSON: {exc}")
        sys.exit(1)
    active = enabled_domains(catalog)
    line(OK, f"Catalog: {len(catalog['skills'])} entries, {len(active)} of {len(catalog['domains'])} domains active")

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
    line(BAD if unpinned else OK, f"Pinned commits: {len(vend) - len(unpinned)}/{len(vend)}"
         + (f" (not pinned: {', '.join(unpinned[:6])})" if unpinned else ""))
    if missing:
        line(WARN, f"Not downloaded: {len(missing)} of {len(vend)} -> python skills_index.py sync")
    else:
        line(OK, f"Skills downloaded: {len(vend)}/{len(vend)}")
    if tampered:
        line(BAD, f"Content differs from what was pinned ({len(tampered)}): {', '.join(tampered[:6])} -> sync and audit again")
    elif not missing:
        line(OK, "Content intact: matches the hash stored at download")

    files, warnings, quarantine = build_index.render(catalog, active)
    stale = [p for p, t in files.items() if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != t]
    stale = [p for p in stale if not p.endswith("plugin.json")]
    line(WARN if stale else OK, "Index up to date" if not stale else f"Index stale ({len(stale)} files) -> python skills_index.py build")
    if quarantine:
        line(WARN, f"Quarantined (unreviewed scripts, left out of the index): {', '.join(quarantine)}")
    for w in warnings:
        line(WARN, w)

    home = inst.claude_home()
    manifest = home / "skills-index.install.json"
    if not manifest.exists():
        line(WARN, f"Not installed in {home.as_posix()} -> python skills_index.py install")
    else:
        m = json.loads(manifest.read_text(encoding="utf-8"))
        ok_root = m.get("root") == ROOT.as_posix()
        line(OK if ok_root else BAD, "Installation points at this folder" if ok_root
             else f"The installation points at {m.get('root')}: reinstall")
        gone = [f for f in m["files"] if not (home / f).exists()]
        line(BAD if gone else OK, f"Skills and agents installed: {len(m['files']) - len(gone)}/{len(m['files'])}")
        extra = load_local().get("agent_tools") or {}
        for agent, tools in sorted(extra.items() if isinstance(extra, dict) else []):
            f = home / "agents" / f"{agent}.md"
            have = f.read_text(encoding="utf-8") if f.exists() else ""
            absent = [t for t in tools if t not in have]
            line(WARN if absent else OK, f"Extra tools for {agent} (local.json): {len(tools) - len(absent)}/{len(tools)} installed"
                 + (" -> python skills_index.py install" if absent else ""))
        if m.get("hooks"):
            try:
                settings = json.loads((home / "settings.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                settings = {}
            ours = [(ev, inst.hook_text(h)) for ev, groups in (settings.get("hooks") or {}).items() for g in groups
                    for h in g.get("hooks", []) if inst.is_ours(h)]
            here = (ROOT / "tools").as_posix() + "/"
            found = {ev for ev, text in ours if here in text}
            elsewhere = sorted({ev for ev, text in ours if here not in text})
            lost = set(inst.HOOKS) - found
            line(BAD if lost else OK, "Hooks registered" if not lost
                 else f"Hooks missing from settings.json: {', '.join(sorted(lost))} -> reinstall")
            if elsewhere:
                line(BAD, f"Hooks from another copy of the index in settings.json: {', '.join(elsewhere)} -> reinstall")

    usage = ROOT / "usage" / "usage.jsonl"
    stamps = []
    if usage.exists():
        for ln in usage.read_text(encoding="utf-8").splitlines():
            try:
                stamps.append(json.loads(ln)["ts"])
            except (ValueError, KeyError):
                pass
    if not stamps:
        line(WARN, "Usage log empty (normal right after installing)")
    else:
        idle = (now - datetime.datetime.fromisoformat(max(stamps))).days
        line(WARN if idle > USAGE_MAX_IDLE_DAYS else OK, f"Usage log: {len(stamps)} reads, last one {idle} days ago"
             + (" (has the hook stopped?)" if idle > USAGE_MAX_IDLE_DAYS else ""))

    reviews = ROOT / "reviews"
    pending = [p.name for p in sorted(reviews.glob("proposal-*.md")) if "Status: pending" in p.read_text(encoding="utf-8")[:600]]
    if pending:
        line(WARN, f"Proposals awaiting your approval: {', '.join(pending)}")
    states = sorted(reviews.glob("status-*.md"))
    if states:
        age = (datetime.date.today() - datetime.date.fromisoformat(states[-1].stem[len("status-"):])).days
        line(WARN if age > REVIEW_MAX_DAYS else OK, f"Last review {age} days ago"
             + (" (has the scheduled task stopped?)" if age > REVIEW_MAX_DAYS else ""))
    else:
        line(WARN, "No reviews yet -> python skills_index.py check")
    ran = last_run(reviews)
    if ran:
        line(*ran)

    rows = build_index.stats(files, catalog, active)
    line(OK, f"Lookup cost: {rows[0][1]} tokens for the index + {min(t for _, t in rows[1:])} to {max(t for _, t in rows[1:])} for the domain")
    print("\nAll good." if not problems else f"\n{problems} failure(s). Each line above says how to fix it.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    utf8_stdout()
    main()
