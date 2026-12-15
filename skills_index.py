#!/usr/bin/env python3
"""skills-index: a local index of Claude Code skills, consulted on demand.

    python skills_index.py setup                 everything in one go: download, audit, index and install
    python skills_index.py setup --domains data-engineering,microsoft-data
                                                 the same, with only those domains
    python skills_index.py domains               list the domains and which ones are active here
    python skills_index.py sync [--update]       download skills at their pinned commit (or move the pins)
    python skills_index.py audit                 look for scripts and risky patterns -> AUDIT.md
    python skills_index.py build [--stats]       regenerate the indexes (and measure their token cost)
    python skills_index.py install [--dry-run]   install the router, agents and hooks into ~/.claude
    python skills_index.py uninstall             remove only what it installed
    python skills_index.py check                 compare with upstream (read-only) -> reviews/status-*.md
    python skills_index.py doctor                verify that everything still holds

Needs only Python 3.9+ and git. No dependencies to install.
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
            sys.exit(f"Unknown domain: {', '.join(unknown)}. Valid: {', '.join(catalog['domains'])}")
        local["domains"] = chosen
    save_local(local)


def show_domains():
    catalog = load_catalog()
    active = set(enabled_domains(catalog))
    for slug, meta in catalog["domains"].items():
        n = sum(1 for e in catalog["skills"] if e["domain"] == slug and e.get("mode", "vendor") == "vendor")
        print(f" [{'x' if slug in active else ' '}] {slug:<22} {n:>3} skills  {meta['title']}")
    print("\nChange with: python skills_index.py setup --domains a,b   (or --domains all)")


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
            if i + 1 == len(rest):
                sys.exit("--domains needs a value: a comma-separated list, or all. See: python skills_index.py domains")
            set_domains(rest[i + 1])
            del rest[i:i + 2]
        for step in ("sync", "audit", "build"):
            print(f"\n== {step} ==", flush=True)   # the steps are other processes: keep the order when piped
            if run(step):
                sys.exit(f"\n'{step}' failed: nothing was installed. Fix the above and run setup again.")
        print("\n== install ==", flush=True)
        if run("install", *rest):
            sys.exit(1)
        print("\n== doctor ==", flush=True)
        sys.exit(run("doctor"))
    elif cmd in TOOLS:
        sys.exit(run(cmd, *rest))
    else:
        sys.exit(f"Unknown command: {cmd}\n{__doc__}")


if __name__ == "__main__":
    main()
