#!/usr/bin/env python3
"""Gate for the 13 Days of Christmas character media (Christopher, Dec 8 2026, 12:47 PM: official movie stills and clips of the actual characters are the primary media; AI generated images are not allowed on the page).
Usage: python3 ci/check_character_media.py [--offline]
Reads challenge/data/advent.json + challenge/data/character_media.json. Exit 1 if any quote has no media, media from a
source that is not allowed, media that is not live (404, not embeddable, region limited), or any
AI generated media (type ai_realistic, challenge/media/ai files, or AI wording on the page). Also fails if the old drawn
character art folders come back. Sends nothing, changes nothing."""
import json, os, re, sys, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OFFLINE = "--offline" in sys.argv
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120 Safari/537.36", "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1"}
def get(u, method="GET"):
    import time
    for i in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA, method=method), timeout=30)
        except Exception:
            if i == 2: raise
            time.sleep(1.5)
reg = json.load(open(os.path.join(ROOT, "challenge/data/character_media.json")))
adv = json.load(open(os.path.join(ROOT, "challenge/data/advent.json")))
fails, oks = [], []
def bad(tag, msg): fails.append(f"FAIL {tag}: {msg}")
def ok(tag, msg): oks.append(f"ok   {tag}: {msg}")
def check_ai(tag, q, m, al):
    miss = [k for k in al["required_fields"] if not m.get(k)]
    if miss: return bad(tag, f"ai asset missing fields {miss}")
    if m["owner"] not in al["generators"]: return bad(tag, f"generator {m['owner']!r} not approved")
    if m.get("style") != al["style"]: return bad(tag, f"style is {m.get('style')!r}, must be {al['style']!r}")
    pr = m["prompt"].lower()
    if "photoreal" not in pr: return bad(tag, "prompt does not ask for photorealistic")
    if "not a cartoon" not in pr and "not cartoon" not in pr: return bad(tag, "prompt must say it is not a cartoon")
    scrub = pr.replace("not a cartoon", "").replace("not an illustration", "").replace("not cartoon", "")
    for w in al["banned_words"]:
        if w in scrub: return bad(tag, f"prompt contains banned style word {w!r}")
    for k in ("src", "still"):
        f = os.path.join(ROOT, "challenge", m[k])
        if not os.path.exists(f): return bad(tag, f"missing file {m[k]}")
        sz = os.path.getsize(f)
        if sz < 20000 or sz > 3_000_000: return bad(tag, f"{m[k]} size {sz} outside 20 KB to 3 MB")
    try:
        from PIL import Image, ImageFilter, ImageStat
        im = Image.open(os.path.join(ROOT, "challenge", m["still"])).convert("RGB")
        if im.width < 900: return bad(tag, f"still is only {im.width}px wide")
        q5 = im.resize((320, 180)).point(lambda v: v // 8)
        colors = len(set(q5.get_flattened_data() if hasattr(q5,'get_flattened_data') else q5.getdata()))
        edge = ImageStat.Stat(im.convert("L").filter(ImageFilter.FIND_EDGES)).stddev[0]
        if colors < 300 or edge < 2: return bad(tag, f"still is flat or line art (colors {colors}, edge {edge:.1f}). Note: this only catches flat art; real photorealism is checked by the style field, the prompt rules and a person reviewing the character sheet")
    except ImportError:
        pass
    alt = m["alt"]
    if alt.get("type") == "ai_realistic": return bad(tag, "alt must be the official source, not another AI asset")
    n = len(fails); check(tag + " [alt]", {**q, "media": alt})
    if len(fails) > n: return
    ok(tag, f"ai {m['id']} photorealistic, {os.path.getsize(os.path.join(ROOT, 'challenge', m['src']))//1024} KB loop")
def check(tag, q):
    m = q.get("media")
    if not m: return bad(tag, f"{q.get('character')} has no media")
    t = m.get("type"); al = reg["allowed"].get(t)
    if not al: return bad(tag, f"media type {t!r} is not allowed (cartoon, drawn or other art is blocked)")
    if t == "ai_realistic": return bad(tag, "AI generated media is not allowed on the page; use the official still or clip of the actual character")
    if "media/ai/" in json.dumps(m): return bad(tag, "references an AI media file (challenge/media/ai)")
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
for banned in ("challenge/img/cast", "challenge/img/villains", "challenge/img/grump.png", "challenge/media/ai"):
    if os.path.exists(os.path.join(ROOT, banned)): bad("banned art", banned + " exists (drawn or AI character art)")
idx = open(os.path.join(ROOT, "challenge/index.html")).read()
for s in ("img/cast/", "img/villains/", "m-walk", "class=\"actor"):
    if s in idx: bad("page", f"index.html still references drawn character art ({s})")
for s in ("media/ai/", "ai_realistic"):
    if s in idx: bad("page", f"index.html still references AI generated character media ({s})")
import re as _re
_foot = _re.search(r"<footer>(.*?)</footer>", idx, _re.S)
if _foot and _re.search(r"\bAI\b|generated|idea review", _foot.group(1)): bad("page", "footer still has AI or idea review wording")
else: ok("page", "footer has no AI wording")
if "ai_realistic" in json.dumps(adv): bad("data", "advent.json still contains AI generated media")
known = set(reg["characters"])
for d in adv["days"]:
    if d["quote"]["character"] not in known: bad(f"day {d['day']}", f"{d['quote']['character']!r} is not in character_media.json characters")
print("\n".join(oks + fails)); print(f"\n{len(oks)} ok, {len(fails)} failed")
sys.exit(1 if fails else 0)
