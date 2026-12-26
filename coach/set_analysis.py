#!/usr/bin/env python3
"""Écrit l'analyse du coach dans data.json.

Usage : python3 coach/set_analysis.py analyse.json
Le fichier contient :
{
  "activityId": "i123",                       # id Intervals de la sortie analysée
  "title": "Verdict en quelques mots",        # <= 60 caractères
  "summary": "2 ou 3 phrases.",               # <= 400 caractères
  "points": [{"tone": "good|watch|bad", "text": "..."}],   # 2 à 4
  "recos": ["..."],                           # 1 à 3
  "next": {"day": "YYYY-MM-DD", "name": "nom exact de la séance", "tip": "conseil pour cette séance"}
}
"""
import datetime as dt, json, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data.json"
a = json.loads(Path(sys.argv[1]).read_text())
data = json.loads(DATA.read_text())

def need(cond, msg):
    if not cond: sys.exit("analyse invalide : " + msg)

need(isinstance(a.get("activityId"), str), "activityId")
need(isinstance(a.get("title"), str) and 0 < len(a["title"]) <= 60, "title (1 à 60 caractères)")
need(isinstance(a.get("summary"), str) and 0 < len(a["summary"]) <= 400, "summary (1 à 400 caractères)")
pts = a.get("points") or []
need(2 <= len(pts) <= 4 and all(p.get("tone") in ("good", "watch", "bad") and p.get("text") for p in pts), "points (2 à 4, tone good/watch/bad)")
recos = a.get("recos") or []
need(1 <= len(recos) <= 3 and all(isinstance(r, str) and r for r in recos), "recos (1 à 3)")
nx = a.get("next")
if nx:
    need(any(s["day"] == nx.get("day") and s["name"] == nx.get("name") for s in data.get("sessions", [])),
         "next doit reprendre le jour et le nom exacts d'une séance de data.json")
    need(isinstance(nx.get("tip"), str) and 0 < len(nx["tip"]) <= 300, "next.tip (1 à 300 caractères)")

now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
data["analysis"] = {**{k: a[k] for k in ("activityId", "title", "summary", "points", "recos")},
                    "next": nx, "id": f"{a['activityId']}-{now}", "at": now,
                    "run": {k: data.get("lastRun", {}).get(k) for k in ("day", "hm", "name")}}
data["at"] = now
DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1))
print("analyse enregistrée :", data["analysis"]["id"])
