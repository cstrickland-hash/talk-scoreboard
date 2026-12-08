#!/usr/bin/env python3
"""Gate for the 13 Days of Christmas character media (Christopher, Dec 8 2026: real media only).
Usage: python3 ci/check_character_media.py [--offline]
Reads challenge/data/advent.json + challenge/data/character_media.json. Exit 1 if any quote has no media, media from a
source that is not allowed, or media that is not live (404, not embeddable, region limited). Also fails if drawn or AI
character art folders come back. Sends nothing, changes nothing."""
import json, os, re, sys, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OFFLINE = "--offline" in sys.argv
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120 Safari/537.36", "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1"}
def get(u, method="GET"):
    r = urllib.request.Request(u, headers=UA, method=method)
    return urllib.request.urlopen(r, timeout=30)
reg = json.load(open(os.path.join(ROOT, "challenge/data/character_media.json")))
adv = json.load(open(os.path.join(ROOT, "challenge/data/advent.json")))
fails, oks = [], []
def bad(tag, msg): fails.append(f"FAIL {tag}: {msg}")
def ok(tag, msg): oks.append(f"ok   {tag}: {msg}")
def check(tag, q):
    m = q.get("media")
    if not m: return bad(tag, f"{q.get('character')} has no media")
    t = m.get("type"); al = reg["allowed"].get(t)
    if not al: return bad(tag, f"media type {t!r} is not allowed")
    if t == "youtube":
        if m["owner"] not in al["owners"]: return bad(tag, f"owner {m['owner']!r} not in the official channel list")
        if OFFLINE: return ok(tag, f"youtube {m['id']} (offline, not verified)")
        try:
            o = json.load(get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote("https://www.youtube.com/watch?v=" + m["id"])))
            if o["author_name"] != m["owner"]: return bad(tag, f"channel is {o['author_name']!r}, expected {m['owner']!r}")
            h = get("https://www.youtube.com/watch?v=" + m["id"]).read().decode("utf8", "replace")
            j = json.loads(re.search(r"ytInitialPlayerResponse\s*=\s*(\{.+?\});(?:var|</script>)", h, re.S).group(1))
            ps = j["playabilityStatus"]; mf = j["microformat"]["playerMicroformatRenderer"]
            if ps.get("status") != "OK": return bad(tag, f"not playable: {ps.get('reason')}")
            if not ps.get("playableInEmbed"): return bad(tag, "embedding is disabled")
            if "US" not in mf.get("availableCountries", ["US"]): return bad(tag, "blocked in the US")
            get(m["still"], "HEAD")
            ok(tag, f"youtube {m['id']} {m['owner']} embeddable, {len(mf.get('availableCountries', []))} countries")
        except Exception as e: bad(tag, f"youtube check failed: {e}")
    elif t == "giphy":
        if OFFLINE: return ok(tag, f"giphy {m['id']} (offline, not verified)")
        try:
            h = get("https://giphy.com/gifs/" + m["id"]).read().decode("utf8", "replace").replace('\\"', '"')
            i = h.find('"id":"%s"' % m["id"]); k = h.find('"username":"', i) if i >= 0 else -1
            up = re.match(r'"username":"([^"]+)"', h[k:]).group(1) if k >= 0 else None
            blob = re.search(r'"username":"%s","display_name":[^{}]{0,900}?"user_type":"partner"[^{}]{0,600}?"is_verified":true' % re.escape(up or "x"), h)
            names = {up} if (up and blob) else set()
            if not names & set(al["usernames"]): return bad(tag, f"uploader {up!r} is not a verified studio channel on the list")
            for k in ("mp4", "still", "gif200"): get(m[k], "HEAD")
            ok(tag, f"giphy {m['id']} verified partner {sorted(names & set(al['usernames']))}")
        except Exception as e: bad(tag, f"giphy check failed: {e}")
    elif t == "stock_video":
        if m["owner"] not in al["owners"]: return bad(tag, f"owner {m['owner']!r} not Pexels or Pixabay")
        for k in ("src", "still"):
            if not os.path.exists(os.path.join(ROOT, "challenge", m[k])): return bad(tag, f"missing file {m[k]}")
        if not m.get("license") or not m.get("creator"): return bad(tag, "license or creator missing")
        ok(tag, f"stock {m['src']} {m['owner']} / {m['creator']}")
for d in adv["days"]: check(f"day {d['day']} ({d['quote']['character']})", d["quote"])
if adv.get("teaser"): check("teaser", adv["teaser"]["quote"])
for banned in ("challenge/img/cast", "challenge/img/villains", "challenge/img/grump.png"):
    if os.path.exists(os.path.join(ROOT, banned)): bad("banned art", banned + " exists (drawn or AI character art)")
idx = open(os.path.join(ROOT, "challenge/index.html")).read()
for s in ("img/cast/", "img/villains/", "m-walk", "class=\"actor"):
    if s in idx: bad("page", f"index.html still references drawn character art ({s})")
known = set(reg["characters"])
for d in adv["days"]:
    if d["quote"]["character"] not in known: bad(f"day {d['day']}", f"{d['quote']['character']!r} is not in character_media.json characters")
print("\n".join(oks + fails)); print(f"\n{len(oks)} ok, {len(fails)} failed")
sys.exit(1 if fails else 0)
