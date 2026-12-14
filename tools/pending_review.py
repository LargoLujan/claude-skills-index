"""SessionStart hook: if a review proposal is pending, tell Claude in one line.

It only acts when a new session starts. With no pending proposal it prints nothing (zero context).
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
            if name.startswith("proposal-") and name.endswith(".md"):
                with open(os.path.join(REVIEWS, name), encoding="utf-8") as f:
                    if "Status: pending" in f.read(600):
                        pending.append(name)
        if pending:
            where = ROOT.replace("\\", "/") + "/reviews/"
            print(f"There are {len(pending)} skills index review proposal(s) awaiting approval in {where}: "
                  f"{', '.join(pending)}. Mention it to the user in one line and offer to go through it with the "
                  "review-index skill. Do not apply it without their approval.")
except Exception:
    pass
sys.exit(0)
