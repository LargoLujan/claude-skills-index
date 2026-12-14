"""PostToolUse hook (Read): records every read of an index SKILL.md in usage/usage.jsonl.

`skills_index.py install` registers it in ~/.claude/settings.json with the `Read` matcher; path filtering happens
here, so it does not depend on how each system writes paths. It stores the minimum: timestamp, domain, skill and
agent type. No project paths and no session ids. It never fails and never prints anything.
"""
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "usage", "usage.jsonl")


def norm(p: str) -> str:
    return os.path.normcase(os.path.realpath(p)).replace("\\", "/")


try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
    path = str((data.get("tool_input") or {}).get("file_path", ""))
    if path.replace("\\", "/").upper().endswith("/SKILL.MD"):
        base = norm(os.path.join(ROOT, "domains")) + "/"
        full = norm(path)
        if full.startswith(base):
            parts = full[len(base):].split("/")          # <domain>/skills/<skill>/SKILL.md
            if len(parts) == 4 and parts[1] == "skills":
                row = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       "domain": parts[0], "skill": parts[2], "agent_type": data.get("agent_type")}
                os.makedirs(os.path.dirname(LOG), exist_ok=True)
                with open(LOG, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
except Exception:
    pass
sys.exit(0)
