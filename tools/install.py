"""Install (or remove) the index in Claude Code: its own skills, the agents and the two hooks.

What it touches, and nothing else:
- ~/.claude/skills/<skill>/    the skills in user-skills/ (router, orchestrator, project-kickoff, review-index)
- ~/.claude/agents/<agent>.md  the agents in orchestrator/agents/ (plus this machine's extra tools, see below)
- ~/.claude/settings.json      adds two hooks (usage log and pending-proposal notice); the rest is left as is

Guarantees:
- `--dry-run` shows the plan without writing anything.
- Before overwriting a file that differs, a copy is saved under ~/.claude/backups/skills-index-<timestamp>/.
- Everything is recorded in ~/.claude/skills-index.install.json, and `--uninstall` removes only that (and only
  what you have not changed since).
- It installs no MCP servers and no plugins: that is always the user's decision.

Extra tools for an agent, such as the read tools of your own MCP servers, go in local.json (never committed):
    {"agent_tools": {"data-analyst": ["mcp__my-sql__query", "mcp__my-sql__describe_object"]}}
They are added to the agent's `tools:` line on install, so reinstalling keeps them. A tool the agent lists in
`disallowedTools` is refused.

Usage:
    python tools/install.py [--dry-run] [--no-agents] [--no-hooks]
    python tools/install.py --uninstall [--dry-run]

Set CLAUDE_CONFIG_DIR to use a different Claude Code folder.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ROOT, enabled_domains, load_catalog, load_local, utf8_stdout  # noqa: E402

HOOKS = {"PostToolUse": ("Read", "log_usage.py"), "SessionStart": ("startup", "pending_review.py")}


def claude_home() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def router_description(catalog: dict) -> str:
    """The router description is the only thing that always costs context: it names only the active domains."""
    covers = "; ".join(catalog["domains"][d].get("trigger", catalog["domains"][d]["title"]) for d in enabled_domains(catalog))
    return (f"Local curated index of specialist skills and MCP servers at {ROOT.as_posix()} covering: {covers}. "
            "Use it at the start of any substantial task in those areas when no already-loaded skill covers it, "
            "and whenever the user asks which skills, tools or MCP servers exist for a topic.")


def render(text: str, catalog: dict) -> str:
    return text.replace("{{ROOT}}", ROOT.as_posix()).replace("{{ROUTER_DESCRIPTION}}", router_description(catalog))


def add_local_tools(text: str, agent: str, extra) -> str:
    """Add this machine's extra tools (local.json "agent_tools") to an agent's `tools:` line.

    It can widen what an agent may use, never past its `disallowedTools`: a disallowed tool stops the install.
    An agent with no `tools:` line already has every tool, so it is left as is.
    """
    if not extra:
        return text
    if not isinstance(extra, list) or not all(isinstance(t, str) and t.strip() and not re.search(r"[,\r\n]", t)
                                              for t in extra):
        sys.exit(f"local.json agent_tools.{agent}: expected a list of tool names, without commas or line breaks")
    m = re.match(r"---\n(.*?)\n---", text, re.DOTALL)
    front = m.group(1) if m else ""

    def listed(key):
        km = re.search(rf"(?m)^{key}:[ \t]*(.*)$", front)
        return None if km is None else [t.strip() for t in km.group(1).split(",") if t.strip()]

    tools, banned = listed("tools"), listed("disallowedTools") or []
    refused = [t.strip() for t in extra if t.strip() in banned]
    if refused:
        sys.exit(f"local.json agent_tools.{agent}: {', '.join(refused)} is disallowed for this agent")
    if tools is None:
        print(f"  [note] {agent} has no tools: line (it already has every tool): its agent_tools are ignored")
        return text
    for t in extra:
        if t.strip() not in tools:
            tools.append(t.strip())
    new_front = re.sub(r"(?m)^tools:[ \t]*.*$", lambda _: "tools: " + ", ".join(tools), front, count=1)
    return text.replace(front, new_front, 1)


def plan_files(catalog: dict, agents: bool, local: dict = None) -> dict:
    """{destination: bytes} for everything that would be copied."""
    home, out = claude_home(), {}
    extra = (load_local() if local is None else local).get("agent_tools") or {}
    if not isinstance(extra, dict):
        sys.exit('local.json agent_tools: expected {"<agent>": ["<tool>", ...]}')
    for src in sorted((ROOT / "user-skills").rglob("*")):
        if src.is_file():
            rel = src.relative_to(ROOT / "user-skills")
            data = render(src.read_text(encoding="utf-8"), catalog).encode("utf-8") if src.suffix == ".md" else src.read_bytes()
            out[home / "skills" / rel] = data
    if agents:
        sources = sorted((ROOT / "orchestrator" / "agents").glob("*.md"))
        for src in sources:
            text = add_local_tools(render(src.read_text(encoding="utf-8"), catalog), src.stem, extra.get(src.stem))
            out[home / "agents" / src.name] = text.encode("utf-8")
        for name in sorted(set(extra) - {s.stem for s in sources}):
            print(f"  [note] local.json agent_tools: there is no agent named {name}")
    return out


def hook_command(script: str) -> str:
    return f'"{Path(sys.executable).as_posix()}" "{(ROOT / "tools" / script).as_posix()}"'


def hook_text(hook: dict) -> str:
    """The command and its args as one string: a hook can name its script in either
    (`"command": "python", "args": ["-I", ".../tools/log_usage.py"]` is as valid as one quoted command)."""
    return " ".join([str(hook.get("command", ""))] + [str(a) for a in hook.get("args") or []]).replace("\\", "/")


def is_ours(hook: dict) -> bool:
    """A hook of this index, from this folder or from a copy installed elsewhere (recognized by the script name)."""
    text = hook_text(hook)
    return any(f"tools/{script}" in text for _, script in HOOKS.values())


def strip_hooks(settings: dict, root: str = None) -> bool:
    """Remove this index's hooks from settings, or only those of the copy in `root`. Returns True if anything changed."""
    changed = False
    hooks = settings.get("hooks") or {}
    for event in list(hooks):
        groups = []
        for g in hooks[event]:
            kept = [h for h in g.get("hooks", [])
                    if not is_ours(h) or (root and f"{root}/tools/" not in hook_text(h))]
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
    print(f"  backup: {dest.as_posix()}")
    if not dry:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)


def install(args):
    catalog = load_catalog()
    home = claude_home()
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    manifest_path = home / "skills-index.install.json"
    manifest = {"root": ROOT.as_posix(), "files": {}, "hooks": not args.no_hooks}
    print(f"Target: {home.as_posix()}" + ("  (dry run: nothing is written)" if args.dry_run else ""))
    for dest, data in plan_files(catalog, not args.no_agents).items():
        state = "new"
        if dest.exists():
            if dest.read_bytes() == data:
                state = "unchanged"
            else:
                state = "updated"
                backup(dest, stamp, args.dry_run)
        print(f"  [{state}] {dest.relative_to(home).as_posix()}")
        if not args.dry_run and state != "unchanged":
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        manifest["files"][dest.relative_to(home).as_posix()] = sha(data)
    if not args.no_hooks:
        sp = home / "settings.json"
        try:
            settings = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
        except ValueError:
            print(f"  [error] {sp.as_posix()} is not valid JSON: leaving it alone. Fix it or use --no-hooks.")
            sys.exit(1)
        before = json.dumps(settings, sort_keys=True)
        add_hooks(settings)
        if json.dumps(settings, sort_keys=True) == before:
            print("  [unchanged] settings.json (hooks already registered)")
        else:
            if sp.exists():
                backup(sp, stamp, args.dry_run)
            print("  [updated] settings.json: hooks PostToolUse(Read) and SessionStart(startup)")
            if not args.dry_run:
                home.mkdir(parents=True, exist_ok=True)
                sp.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not args.dry_run:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("Done. Restart Claude Code so it loads the skills and hooks.")


def uninstall(args):
    home = claude_home()
    manifest_path = home / "skills-index.install.json"
    if not manifest_path.exists():
        print("No recorded installation at", manifest_path.as_posix())
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for rel, digest in manifest["files"].items():
        p = home / rel
        if not p.exists():
            continue
        if sha(p.read_bytes()) != digest:
            print(f"  [kept] {rel} (you modified it)")
            continue
        print(f"  [removed] {rel}")
        if not args.dry_run:
            p.unlink()
            if p.parent != home and not any(p.parent.iterdir()):
                p.parent.rmdir()
    sp = home / "settings.json"
    if sp.exists():
        settings = json.loads(sp.read_text(encoding="utf-8"))
        if strip_hooks(settings, manifest["root"]):
            backup(sp, datetime.datetime.now().strftime("%Y%m%d-%H%M%S"), args.dry_run)
            print("  [updated] settings.json: index hooks removed")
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
