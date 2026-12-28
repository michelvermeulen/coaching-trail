#!/usr/bin/env python3
"""Met à jour data.json depuis Intervals.icu et prépare l'analyse de la dernière sortie.

Usage : INTERVALS_API_KEY=... python3 coach/refresh.py [--force]

Affiche une ligne d'état :
  NO_NEW_RUN <id>   la dernière sortie est déjà analysée
  NEW_RUN <id>      nouvelle sortie : son détail est dans coach/out/run.json
et CHANGED / UNCHANGED selon que data.json a été réécrit.
"""
import base64, datetime as dt, json, os, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data.json"
OUT = ROOT / "coach" / "out"
ATHLETE = "i857686"
BASE = "https://intervals.icu/api/v1"
RUN_TYPES = {"Run", "TrailRun", "VirtualRun"}

key = os.environ.get("INTERVALS_API_KEY") or Path.home().joinpath(".intervals_key").read_text().strip()
HDR = {"Authorization": "Basic " + base64.b64encode(f"API_KEY:{key}".encode()).decode(),
       "User-Agent": "coaching-trail/1.0", "Accept": "application/json"}

def get(path):
    with urllib.request.urlopen(urllib.request.Request(BASE + path, headers=HDR), timeout=30) as r:
        return json.load(r)

def pace(dist_m, sec):
    if not dist_m or not sec: return None
    s = sec / (dist_m / 1000)
    return f"{int(s // 60)}:{int(round(s % 60)):02d}".replace(":60", ":59")

def zones5(z):
    m = [round((x or 0) / 60) for x in (z or [])][:7]
    m += [0] * (7 - len(m))
    return m[:4] + [sum(m[4:])]

def fr(x): return str(x).replace(".", ",")

today = dt.date.today()
data = json.loads(DATA.read_text())
before = json.dumps({k: v for k, v in data.items() if k != "at"}, sort_keys=True, ensure_ascii=False)

acts = get(f"/athlete/{ATHLETE}/activities?oldest={today - dt.timedelta(days=120)}&newest={today + dt.timedelta(days=1)}")
acts.sort(key=lambda a: a["start_date_local"])
runs = [a for a in acts if a.get("type") in RUN_TYPES]

# Séances faites
sessions = data.get("sessions", [])
for s in sessions:
    if s.get("done") or s["day"] > today.isoformat(): continue
    same = [a for a in acts if a["start_date_local"][:10] == s["day"]]
    if s["kind"] == "strength":
        if any(a.get("type") == "WeightTraining" for a in same):
            s["done"], s["actual"] = True, "Faite"
    else:
        r = next((a for a in same if a.get("type") in RUN_TYPES), None)
        if r:
            s["done"] = True
            s["actual"] = f"{fr(round(r['distance'] / 1000, 1))} km · {pace(r['distance'], r['moving_time'])}/km · FC moy. {round(r.get('average_heartrate') or 0)}"

def session_for(a):
    d = a["start_date_local"][:10]
    return next((s for s in sessions if s["day"] == d and s["kind"] != "strength"), None)

# Dernière sortie
last = runs[-1] if runs else None
if last:
    ses = session_for(last)
    name = ses["name"] if ses else (last.get("name") or "Sortie").split("•")[-1].strip()
    data["lastRun"] = {
        "id": last["id"], "day": last["start_date_local"][:10], "hm": last["start_date_local"][11:16], "name": name,
        "km": round(last["distance"] / 1000, 2), "min": round(last["moving_time"] / 60),
        "pace": pace(last["distance"], last["moving_time"]), "hr": round(last.get("average_heartrate") or 0),
        "hrMax": round(last.get("max_heartrate") or 0), "dplus": round(last.get("total_elevation_gain") or 0),
        "zones": zones5(last.get("icu_hr_zone_times")),
    }

# Km par semaine (8 semaines, lundi)
mon = today - dt.timedelta(days=today.weekday())
weeks = [mon - dt.timedelta(weeks=i) for i in range(7, -1, -1)]
data["km"] = [{"w": f"{w.day}/{w.month}", "km": round(sum(a["distance"] for a in runs if w.isoformat() <= a["start_date_local"][:10] < (w + dt.timedelta(days=7)).isoformat()) / 1000, 1)} for w in weeks]

# Forme
well = get(f"/athlete/{ATHLETE}/wellness?oldest={today - dt.timedelta(days=100)}&newest={today}")
well.sort(key=lambda w: w["id"])
withctl = [w for w in well if w.get("ctl") is not None]
if withctl:
    cur = withctl[-1]
    recent = [w for w in well if w["id"] >= (today - dt.timedelta(days=7)).isoformat()]
    lastval = lambda k: next((w[k] for w in reversed(recent) if w.get(k)), None)
    data["form"] = {"day": cur["id"], "tsb": round(cur["ctl"] - cur["atl"]), "ctl": round(cur["ctl"]),
                    "hrv": round(lastval("hrv")) if lastval("hrv") else None,
                    "rhr": round(lastval("restingHR")) if lastval("restingHR") else None,
                    "atl": round(cur["atl"])}
    # Moyennes habituelles sur 30 jours, pour comparer la valeur du jour
    base = [w for w in well if (today - dt.timedelta(days=30)).isoformat() <= w["id"] < today.isoformat()]
    for k, out in (("restingHR", "rhrAvg"), ("hrv", "hrvAvg")):
        vals = [w[k] for w in base if w.get(k)]
        data["form"][out] = round(sum(vals) / len(vals)) if len(vals) >= 5 else None
    byday = {w["id"]: w for w in withctl}
    pts = []
    for i in range(13, 0, -1):
        d = (mon - dt.timedelta(weeks=i)).isoformat()
        w = byday.get(d) or next((x for x in reversed(withctl) if x["id"] <= d), None)
        if w: pts.append({"d": d, "v": round(w["ctl"])})
    pts.append({"d": cur["id"], "v": round(cur["ctl"])})
    data["ctlHist"] = pts

# Nouvelle sortie à analyser ?
done_id = (data.get("analysis") or {}).get("activityId")
force = "--force" in sys.argv
if last and (last["id"] != done_id or force):
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        ivs = get(f"/activity/{last['id']}/intervals").get("icu_intervals", [])
    except Exception:
        ivs = []
    upcoming = [s for s in sessions if not s.get("done") and s["day"] >= today.isoformat()][:4]
    detail = {
        "activity": {**data["lastRun"], "title": last.get("name"), "load": last.get("icu_training_load"),
                     "intensity": last.get("icu_intensity"), "decoupling": last.get("decoupling"),
                     "cadence": last.get("average_cadence"), "rpe": last.get("icu_rpe"), "feel": last.get("feel")},
        "laps": [{"type": i.get("type"), "km": round((i.get("distance") or 0) / 1000, 2), "min": round((i.get("moving_time") or 0) / 60, 1),
                  "pace": pace(i.get("distance"), i.get("moving_time")), "hr": i.get("average_heartrate"), "hrMax": i.get("max_heartrate"),
                  "dplus": i.get("total_elevation_gain")} for i in ivs][:30],
        "planned": session_for(last),
        "previousRuns": [{"day": a["start_date_local"][:10], "km": round(a["distance"] / 1000, 1), "pace": pace(a["distance"], a["moving_time"]),
                          "hr": round(a.get("average_heartrate") or 0), "dplus": round(a.get("total_elevation_gain") or 0)} for a in runs[-6:-1]],
        "wellness7d": [{k: w.get(k) for k in ("id", "ctl", "atl", "hrv", "restingHR", "sleepSecs", "readiness")} for w in well[-7:]],
        "form": data.get("form"), "kmWeeks": data["km"][-4:],
        "upcoming": [{"day": s["day"], "hm": s["hm"], "name": s["name"], "min": s["min"], "info": s.get("info"), "kind": s["kind"]} for s in upcoming],
        "races": data.get("races"),
        "zonesBpm": {"Z1": "<143", "Z2": "143-150", "Z3": "151-158", "Z4": "159-167", "Z5+": "168-181"},
    }
    (OUT / "run.json").write_text(json.dumps(detail, ensure_ascii=False, indent=1))
    print("NEW_RUN", last["id"])
else:
    print("NO_NEW_RUN", last["id"] if last else "-")

after = json.dumps({k: v for k, v in data.items() if k != "at"}, sort_keys=True, ensure_ascii=False)
if after != before:
    data["at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print("CHANGED")
else:
    print("UNCHANGED")
