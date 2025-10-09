import json, glob
from collections import defaultdict

totals = defaultdict(lambda: {"spent":0, "points":0, "wins":0})
for path in glob.glob("logs/*.jsonl"):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                ev = json.loads(line)
            except:
                continue
            if ev.get("type") == "round_result":
                for p in ev.get("players", []):
                    name = p.get("name")
                    totals[name]["points"] = p.get("points", totals[name]["points"])
                    totals[name]["spent"]  += p.get("spent", 0)
                    totals[name]["wins"]   += p.get("wins", 0)

for name, t in totals.items():
    print(f"{name:15s} points={t['points']:>4}  spent={t['spent']:>5}  wins={t['wins']:>3}")
