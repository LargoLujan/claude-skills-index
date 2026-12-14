"""Hook SessionStart: si hay una propuesta de revisión pendiente, se lo dice a Claude en una línea.

Solo actúa al arrancar una sesión nueva. Sin propuesta pendiente no imprime nada (cero contexto).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVIEWS = os.path.join(ROOT, "reviews")

try:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
    if data.get("source", "startup") == "startup" and os.path.isdir(REVIEWS):
        pending = []
        for name in sorted(os.listdir(REVIEWS)):
            if name.startswith("propuesta-") and name.endswith(".md"):
                with open(os.path.join(REVIEWS, name), encoding="utf-8") as f:
                    if "Estado: pendiente" in f.read(600):
                        pending.append(name)
        if pending:
            where = ROOT.replace("\\", "/") + "/reviews/"
            print(f"Hay {len(pending)} propuesta(s) de revisión del índice de skills pendiente(s) de OK en {where}: "
                  f"{', '.join(pending)}. Menciónalo al usuario en una línea y ofrécele revisarla con la skill "
                  "revisar-indice. No la apliques sin su OK.")
except Exception:
    pass
sys.exit(0)
