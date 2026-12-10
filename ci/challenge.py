#!/usr/bin/env python3
"""December Databank Challenge (Dec 7 to 20 2026) leaderboard data.
Writes challenge/data/challenge.json. Names, counts and points only, no lead data.
Before kickoff (Dec 7 00:00 HST) it writes the official roster with everyone at 0 (mode PREVIEW) and makes no FUB calls (--sample writes the old fictional demo).
From kickoff it reads Follow Up Boss (GET only, key from env FUB_API_KEY):
  * 2 pts per outgoing call logged in FUB by a participant inside the challenge window
  * 10 pts per appointment the participant created in FUB with a start date/time, once per lead
  * Calls (and appointments) logged on a VA seat during the VA's calling window are excluded (ci/challenge_config.json va_exclusions)
  * Database count locks at kickoff (people assigned to the agent, minus Trash). Raffle % = unique contacts called / locked count.
If anything fails, the last deployed copy is kept so the live board never falls back to sample data.
Usage: python3 ci/challenge.py [--sample] [--now 2026-12-10T08:00:00-10:00]"""
import base64, json, os, random, sys, tempfile, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "ci", "challenge_config.json")))
OUT = os.path.join(ROOT, "challenge", "data", "challenge.json")
LOCK_FILE = os.path.join(ROOT, "ci", "challenge_db_lock.json")
DEPLOYED = "https://cstrickland-hash.github.io/talk-scoreboard/challenge/data/challenge.json"
UTC = timezone.utc; TZ = ZoneInfo(CFG["timezone"])
# CHALLENGE_TEST_START/END/OUT: dry runs against past weeks only (never set in CI)
START = datetime.fromisoformat(os.environ.get("CHALLENGE_TEST_START") or CFG["start"]); END = datetime.fromisoformat(os.environ.get("CHALLENGE_TEST_END") or CFG["end"])
if os.environ.get("CHALLENGE_TEST_OUT"): OUT = os.environ["CHALLENGE_TEST_OUT"]; LOCK_FILE = "/nonexistent"; DEPLOYED = "http://127.0.0.1:9/none"
PTS = CFG["points"]
iso = lambda d: d.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
parse = lambda s: datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
args = sys.argv[1:]
NOW = datetime.now(UTC)
if "--now" in args: NOW = datetime.fromisoformat(args[args.index("--now") + 1]).astimezone(UTC)
try: _RAW = json.load(open(os.path.join(ROOT, "assets", "agents", "photos.json")))["photos"]
except Exception: _RAW = {}
def _holiday(rel):
    base = os.path.basename(rel.split("?")[0]).rsplit(".", 1)[0]
    h = "challenge/img/agents/" + base + ".jpg"
    if not CFG.get("holiday_hat_photos"): return rel  # v3: real headshot in a gold frame (CSS), no pasted hats
    return h if os.path.exists(os.path.join(ROOT, h)) else rel
PLACEHOLDER = {"shilo-garner"}  # grey silhouette, not a real photo: show an initials ornament instead
PHOTOS = {n: (None if os.path.basename(r.split("?")[0]).rsplit(".", 1)[0] in PLACEHOLDER else _holiday(r)) for n, r in _RAW.items()}  # holiday (Santa hat) versions of the real headshots
def photo_for(n):
    if n in PHOTOS: return PHOTOS[n]
    if n.lower().replace(' ', '-') in PLACEHOLDER: return None
    p = [w.lower().strip(".()") for w in n.split() if w.lower().strip(".") not in ("jr", "sr")]
    d = os.path.join(ROOT, "challenge", "img", "agents")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.startswith(p[0] + "-") and f.rsplit(".", 1)[0].endswith("-" + p[-1]):
            orig = "assets/agents/" + f
            return "challenge/img/agents/" + f if CFG.get("holiday_hat_photos") or not os.path.exists(os.path.join(ROOT, orig)) else orig
    return None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from display_names import display_name  # permanent display-name overrides by FUB user id (t7412u: Mateo Ramirez)
DISPLAY = {"Harold Daniel Perea": "Daniel Perea"}

def write_json(obj):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(OUT), suffix=".tmp")
    with os.fdopen(fd, "w") as fh: json.dump(obj, fh, indent=1)
    os.chmod(tmp, 0o644); os.replace(tmp, OUT)

def initials(n):
    p = [w for w in n.split() if w.lower().strip(".") not in ("jr", "sr", "ii", "iii")]
    return (p[0][0] + (p[-1][0] if len(p) > 1 else "")).upper()

def rank(rows):
    rows.sort(key=lambda r: (-r["points"], -r["appointments"], -r["calls"], r["name"]))
    for i, r in enumerate(rows):
        prev = rows[i - 1] if i else None
        r["rank"] = prev["rank"] if prev and (prev["points"], prev["appointments"]) == (r["points"], r["appointments"]) else i + 1
    return rows

def phase(now):
    if now < START: return "pre"
    if now <= END: return "live"
    return "final"

def base_doc(mode, rows, extra=None):
    d = {"generated_at": iso(NOW), "mode": mode, "phase": phase(NOW),
         "challenge": {k: CFG[k] for k in ("name", "tagline", "start", "end", "winners", "points", "raffle_threshold")},
         "rules_notes": {"excluded": CFG["excluded_note"],
                         "va_windows_hst": [{"windows_hst": v["windows_hst"], "verified": v["verified"]} for v in CFG["va_exclusions"]]},
         "rows": rank(rows), "call_tags": CFG.get("call_tags", []), "reminder": CFG.get("reminder", "")}
    if extra: d.update(extra)
    d["roster"] = roster()
    return d

def people():
    """Board participants: (fub_user_id or None, name). Christopher and other excluded ids are left out."""
    ps = [(p.get("fub_user_id"), display_name(p["name"], p.get("fub_user_id"))) for p in CFG["participants"] if p.get("fub_user_id") not in CFG["excluded_user_ids"]]
    if CFG["rsvp_user_ids"]: ps = [x for x in ps if x[0] in set(CFG["rsvp_user_ids"])]
    return ps

def zero_row(n, no_fub=False):
    d = DISPLAY.get(n, n)
    return {"name": d, "initials": initials(d), "photo": photo_for(n), "calls": 0, "appointments": 0, "points": 0, "yesterday_points": 0,
            "yesterday_calls": 0, "yesterday_appointments": 0, "unique_called": 0, "db_count": 0, "pct_called": 0, "raffle": False,
            "excluded_va_calls": 0, "tagged": None, "tagged_and_called": None, "no_fub": no_fub}

def preview():
    """Before kickoff: the official roster, everyone at 0. No FUB calls."""
    rows = [zero_row(n, i is None) for i, n in people()]
    return base_doc("PREVIEW", rows, {"preview_note": "Official roster. Everyone starts at 0. Live Follow Up Boss numbers start Monday, Dec 7 at 12:00 AM HST.",
                                       "team": {"calls": 0, "appointments": 0, "tags": {}, "raffle_tickets": 0}})

def roster():
    out = [{"name": DISPLAY.get(n, n), "initials": initials(n), "photo": photo_for(n)} for i, n in people()]
    return sorted(out, key=lambda r: (r["photo"] is None, r["name"]))

def sample():
    """Fictional elves so no real agent is shown with made-up numbers."""
    names = ["Holly Kalani", "Noel Makana", "Kris Kringle", "Ivy Pualani", "Rudy Nakoa", "Jolly Leilani", "Tinsel Kai",
             "Merry Akana", "Snow Keola", "Candy Kahale", "Jingle Mahoe", "Starla Nohea"]
    rng = random.Random(1207); rows = []
    for n in names:
        db = rng.randint(180, 900); uniq = rng.randint(int(db * .25), int(db * .95)); calls = uniq + rng.randint(5, 90)
        ap = rng.randint(0, 9); y_calls = rng.randint(0, 45); y_ap = rng.randint(0, 2)
        rows.append({"name": n, "initials": initials(n), "photo": None, "calls": calls, "appointments": ap,
                     "points": calls * PTS["call"] + ap * PTS["appointment"],
                     "yesterday_points": y_calls * PTS["call"] + y_ap * PTS["appointment"],
                     "yesterday_calls": y_calls, "yesterday_appointments": y_ap,
                     "unique_called": uniq, "db_count": db, "pct_called": round(uniq / db, 4), "raffle": uniq / db >= CFG["raffle_threshold"],
                     "excluded_va_calls": 0, "tagged": int(uniq * rng.uniform(.6, 1.0)), "tagged_and_called": 0})
        rows[-1]["tagged_and_called"] = int(rows[-1]["tagged"] * rng.uniform(.85, 1.0))
    tags = {"2027-Yes": 143, "2027-Maybe": 388, "2027-No": 512}
    return base_doc("SAMPLE", rows, {"sample_note": "SAMPLE DATA. Fictional elves, not real agents. Live Follow Up Boss numbers start Mon Dec 7 2026.",
                                      "team": {"calls": sum(r["calls"] for r in rows), "appointments": sum(r["appointments"] for r in rows), "tags": tags,
                                               "raffle_tickets": sum(r["raffle"] for r in rows)}})

# ---------------- live ----------------
def get(path, **params):
    key = os.environ.get("FUB_API_KEY") or sys.exit("FUB_API_KEY missing")
    auth = "Basic " + base64.b64encode((key + ":").encode()).decode()
    url = "https://api.followupboss.com/v1/" + path + ("?" + urllib.parse.urlencode(params) if params else "")
    for attempt in range(6):
        req = urllib.request.Request(url, headers={"Authorization": auth, "X-System": "TheDraw", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=40) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500: time.sleep(3 + attempt * 3); continue
            raise
        except (urllib.error.URLError, TimeoutError): time.sleep(3 + attempt * 3)
    raise RuntimeError("FUB unavailable for " + path)

def page_back(path, key, since, max_pages):
    params = dict(limit=100, sort="-created"); out = []; nxt = None
    for _ in range(max_pages):
        if nxt: params["next"] = nxt
        d = get(path, **params); rows = d.get(key, [])
        if not rows: break
        stop = False
        for r in rows:
            if r["created"] < since: stop = True; continue
            out.append(r)
        nxt = d.get("_metadata", {}).get("next")
        if stop or not nxt: break
    return out

def total(**params):
    return int(get("people", limit=1, fields="id", **params).get("_metadata", {}).get("total", 0))

def in_va_window(uid, ts):
    loc = ts.astimezone(TZ); hm = loc.strftime("%H:%M")
    for v in CFG["va_exclusions"]:
        if v["user_id"] != uid: continue
        for w in v["windows_hst"]:
            if loc.weekday() in w["days"] and w["start"] <= hm < w["end"]: return v
    return None

def deployed_copy():
    try:
        with urllib.request.urlopen(DEPLOYED + "?t=" + str(int(time.time())), timeout=30) as r: return json.load(r)
    except Exception: return None

def live():
    ids = {i: n for i, n in people() if i is not None}
    no_fub = [n for i, n in people() if i is None]
    active = {u["id"] for u in get("users", limit=200).get("users", []) if u.get("status") == "Active"}
    ids = {k: v for k, v in ids.items() if k in active}
    # database count lock: committed file wins, then the deployed copy's lock, then count now (first run after kickoff)
    lock = None
    if os.path.exists(LOCK_FILE): lock = json.load(open(LOCK_FILE))
    if not lock:
        dep = deployed_copy()
        if dep and dep.get("mode") == "LIVE" and dep.get("db_lock"): lock = dep["db_lock"]
    if not lock: lock = {"locked_at": iso(NOW), "counts": {}}
    for uid in ids:
        if str(uid) not in lock["counts"]:
            lock["counts"][str(uid)] = max(0, total(assignedUserId=uid) - total(assignedUserId=uid, stage="Trash"))
    upto = min(NOW, END.astimezone(UTC))
    calls = [c for c in page_back("calls", "calls", iso(START), 600) if parse(c["created"]) <= upto]
    appts = [a for a in page_back("appointments", "appointments", iso(START), 200) if parse(a["created"]) <= upto]
    today0 = NOW.astimezone(TZ).replace(hour=0, minute=0, second=0, microsecond=0); y0 = today0 - timedelta(days=1)
    S = {uid: dict(calls=0, appts=0, ycalls=0, yappts=0, uniq=set(), va=0) for uid in ids}
    for c in calls:
        uid = c.get("userId")
        if uid not in S or (c.get("isIncoming") and not CFG["count_incoming_calls"]): continue
        ts = parse(c["created"])
        if in_va_window(uid, ts): S[uid]["va"] += 1; continue
        S[uid]["calls"] += 1
        if c.get("personId"): S[uid]["uniq"].add(c["personId"])
        if y0 <= ts.astimezone(TZ) < today0: S[uid]["ycalls"] += 1
    # Appointments are UNIQUE PER LEAD across the whole challenge (Christopher, Dec 7 2026 9:36 AM HST):
    # two appointments on the same lead count once, even if set by different agents. The earliest one counts.
    seen = set()
    for a in sorted(appts, key=lambda a: a["created"]):
        uid = a.get("createdById")
        if uid not in S or not a.get("start"): continue
        ts = parse(a["created"]); v = in_va_window(uid, ts)
        if v and v.get("also_exclude_appointments"): continue
        leads = [i.get("personId") for i in (a.get("invitees") or []) if i.get("personId")]
        if not leads or any(l in seen for l in leads): continue
        seen.update(leads); S[uid]["appts"] += 1
        if y0 <= ts.astimezone(TZ) < today0: S[uid]["yappts"] += 1
    call_tags = CFG.get("call_tags", [])
    def tagged_ids(uid):
        out = set()
        for t in call_tags:
            nxt = None
            for _ in range(100):
                q = dict(limit=100, assignedUserId=uid, tags=t, fields="id")
                if nxt: q["next"] = nxt
                d = get("people", **q); out.update(p["id"] for p in d.get("people", []))
                nxt = d.get("_metadata", {}).get("next")
                if not nxt or not d.get("people"): break
        return out
    rows = []
    for uid, s in S.items():
        tg = tagged_ids(uid) if call_tags else set()
        n = DISPLAY.get(ids[uid], ids[uid]); db = lock["counts"].get(str(uid), 0); u = len(s["uniq"])
        m = (CFG.get("manual_db_counts") or {}).get(str(uid)); db_pending = False
        if isinstance(m, dict):
            if isinstance(m.get("count"), int) and m["count"] > 0: db = m["count"]
            else: db_pending = True
        rows.append({"db_pending": db_pending,
                     "name": n, "initials": initials(n), "photo": photo_for(ids[uid]), "calls": s["calls"], "appointments": s["appts"],
                     "points": s["calls"] * PTS["call"] + s["appts"] * PTS["appointment"],
                     "yesterday_points": s["ycalls"] * PTS["call"] + s["yappts"] * PTS["appointment"],
                     "yesterday_calls": s["ycalls"], "yesterday_appointments": s["yappts"],
                     "unique_called": u, "db_count": db, "pct_called": round(u / db, 4) if db else 0,
                     "raffle": bool(db) and u / db >= CFG["raffle_threshold"], "excluded_va_calls": s["va"],
                     "tagged": len(tg), "tagged_and_called": len(tg & s["uniq"])})
    rows += [zero_row(n, True) for n in no_fub]
    tags = {}
    for t in CFG["tags"]:
        try: tags[t] = total(tags=t)
        except Exception: tags[t] = None
    return base_doc("LIVE", rows, {"db_lock": lock, "team": {"calls": sum(r["calls"] for r in rows), "appointments": sum(r["appointments"] for r in rows),
                                                             "tags": tags, "raffle_tickets": sum(r["raffle"] for r in rows)}})

if __name__ == "__main__":
    if "--sample" in args:
        write_json(sample()); print("challenge: SAMPLE data written"); sys.exit(0)
    if phase(NOW) == "pre":
        write_json(preview()); print("challenge: PREVIEW (official roster at 0) written"); sys.exit(0)
    try:
        doc = live(); write_json(doc); print("challenge: LIVE rows", len(doc["rows"]))
    except Exception as e:
        dep = deployed_copy()
        if dep and dep.get("mode") == "LIVE": write_json(dep); print("challenge: FUB failed, kept deployed copy:", type(e).__name__)
        else: print("challenge: FUB failed, nothing new written:", type(e).__name__)
        sys.exit(0)
