"""Hook PostToolUse (Read): apunta en usage/usage.jsonl cada lectura de un SKILL.md del índice.

Lo registra `skills_index.py install` en ~/.claude/settings.json con matcher `Read`; el filtro por ruta se hace
aquí, así que no depende de cómo escriba cada sistema las rutas. Guarda lo mínimo: fecha, dominio, skill y tipo de
agente. Ni rutas del proyecto ni identificadores de sesión. Nunca falla ni imprime nada.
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
            parts = full[len(base):].split("/")          # <dominio>/skills/<skill>/SKILL.md
            if len(parts) == 4 and parts[1] == "skills":
                row = {"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       "domain": parts[0], "skill": parts[2], "agent_type": data.get("agent_type")}
                os.makedirs(os.path.dirname(LOG), exist_ok=True)
                with open(LOG, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
except Exception:
    pass
sys.exit(0)
