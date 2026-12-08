#!/usr/bin/env python3
"""Builds the daily 13 Days of Christmas (December 7-20 challenge) leaderboard email (HTML + plain text) from challenge/data/challenge.json.
Usage: python3 ci/challenge_email.py [--json path] [--out dir] [--practice]
Writes <out>/latest.html, <out>/latest.txt, <out>/latest-subject.txt. Sends nothing."""
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from character_media import email_card, asset, nodash
e_ = lambda x: x
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[1:]
J = a[a.index("--json") + 1] if "--json" in a else os.path.join(ROOT, "challenge", "data", "challenge.json")
OUTD = a[a.index("--out") + 1] if "--out" in a else os.path.join(ROOT, "challenge", "email")
PRACTICE = "--practice" in a
BASE = "https://cstrickland-hash.github.io/talk-scoreboard/"
PAGE = BASE + "challenge/"
TZ = ZoneInfo("Pacific/Honolulu")
d = json.load(open(J)); rows = d["rows"]; team = d.get("team", {}); tags = team.get("tags", {})
sample = d["mode"] == "SAMPLE"; preview = d["mode"] == "PREVIEW"
zero = all(not r.get("points") for r in d.get("rows", []))
gen = datetime.fromisoformat(d["generated_at"].replace("Z", "+00:00")).astimezone(TZ)
start = datetime.fromisoformat(d["challenge"]["start"]); end = datetime.fromisoformat(d["challenge"]["end"])
today = gen.date()
if today < start.date(): daytxt = f"{(start.date() - today).days} days to kickoff"
elif today <= end.date(): daytxt = f"Day {(today - start.date()).days + 1} of 14 · {(end.date() - today).days} days left"
else: daytxt = "Final results"
e = html.escape
EM, EM2, BUR, GOLD, GOLD2, IVORY, PAPER, INK, MUTED, LINE = "#0F2E25", "#16392F", "#6B1626", "#B8935A", "#D8BF8A", "#FBF8F1", "#F4EEE2", "#1D1B18", "#6E675C", "#E4DACA"
F = "font-family:'Cormorant Garamond',Georgia,'Times New Roman',serif;"
S = "font-family:Helvetica,Arial,sans-serif;"
def fmt(n): return f"{n or 0:,}"
def avatar(r, size):
    inner = size - 6
    if r.get("photo"):
        core = f'<img src="{BASE}{e(r["photo"])}" width="{inner}" height="{inner}" alt="" style="display:block;border-radius:50%;width:{inner}px;height:{inner}px;object-fit:cover;object-position:50% 22%;border:2px solid #fff">'
    else:
        core = (f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td width="{inner}" height="{inner}" align="center" valign="middle" '
                f'style="width:{inner}px;height:{inner}px;border-radius:50%;background:{EM};color:{GOLD2};border:2px solid #fff;{F}font-size:{inner//3}px">{e(r["initials"])}</td></tr></table>')
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" align="center"><tr><td style="padding:2px;border-radius:50%;background:{GOLD}">{core}</td></tr></table>')
# advent day for the email date
# The 13 Days of Christmas: Day 1 = Dec 7 ... Day 13 = Dec 19, Finale = Dec 20; before Dec 7 the teaser
try: ADVJ = json.load(open(os.path.join(ROOT, "challenge", "data", "advent.json"))); ADV = ADVJ["days"]
except Exception: ADVJ, ADV = {}, []
_iso = today.isoformat() if hasattr(today, "isoformat") else str(today)
if _iso < "2026-12-07" and ADVJ.get("teaser"):
    t_ = ADVJ["teaser"]; adv = {"type": "Sneak peek", "title": t_["title"], "body": t_["body"], "quote": t_["quote"], "song": t_["song"], "label": "Sneak peek", "date": "2026-12-07"}
    dlabel, dbig = "STARTS DEC 7", "7"
else:
    bn = 14 if _iso > "2026-12-20" else max(1, today.day - 6)
    adv = ADV[bn - 1] if ADV else None
    dlabel, dbig = ("BONUS", "Finale") if bn > 13 else ("DAY", str(bn))
dnum = (adv or {}).get("label", "")
# Hanging ornaments in the header (mirrors the page): only when there are real leaders (LIVE data, points > 0). Never fake leaders.
leaders = [r for r in rows if r.get("points")][:3] if d["mode"] == "LIVE" else []
TIER = {1: ("#C9A04A", "#F3D88E"), 2: ("#A9B0BA", "#EEF1F5"), 3: ("#A8642F", "#E9AE79")}
def ord_(n): return f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'}"
orn = ""
if leaders:
    cells = ""
    for i in (1, 0, 2):
        if i >= len(leaders): cells += '<td width="33%"></td>'; continue
        r = leaders[i]; t = i + 1; dark, light = TIER[t]; size = 96 if t == 1 else 74; rl = 34 if t == 1 else 12
        cells += (f'<td width="33%" align="center" valign="top" style="padding:0 4px">'
                  f'<div style="width:5px;height:{rl}px;background:#8E2236;margin:0 auto;font-size:0;line-height:0">&nbsp;</div>'
                  f'<div style="width:{size // 4}px;height:9px;background:{dark};border-radius:3px 3px 1px 1px;margin:0 auto;font-size:0;line-height:0">&nbsp;</div>'
                  f'<table role="presentation" cellpadding="0" cellspacing="0" align="center"><tr><td style="padding:7px;border-radius:50%;background:{dark};background-image:radial-gradient(circle at 34% 28%,#ffffff 0%,{light} 18%,{dark} 55%,#4a3210 100%)">{avatar(r, size)}</td></tr></table>'
                  f'<div style="{S}font-size:9.5px;letter-spacing:2px;color:{GOLD2};margin-top:9px">{ord_(r.get("rank") or t).upper()} PLACE</div>'
                  f'<div style="{F}font-size:{20 if t == 1 else 17}px;color:#FBF3E0;margin-top:3px;line-height:1.1">{e(r["name"])}</div>'
                  f'<div style="{S}font-size:11.5px;color:{GOLD2};margin-top:3px">{fmt(r.get("calls"))} {'call' if r.get("calls")==1 else 'calls'}, {fmt(r.get("appointments"))} {'appt' if r.get("appointments")==1 else 'appts'} &middot; {fmt(r.get("points"))} {'point' if r.get("points")==1 else 'points'}</div></td>')
    orn = f'<tr><td style="background:{EM};padding:0 14px 6px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table></td></tr>'
pod = ""
for i in ((1, 0, 2) if not (zero or leaders) else ()):
    if i >= len(rows): continue
    r = rows[i]; size = 96 if i == 0 else 74; pad = 0 if i == 0 else 22
    pod += (f'<td width="33%" align="center" valign="top" style="padding:{pad}px 6px 0">'
            f'<img src="{PAGE}img/ornament-{i + 1}.png" width="34" alt="{i + 1}" style="display:block;margin:0 auto 6px;width:34px;height:auto">{avatar(r, size)}'
            f'<div style="{F}font-size:19px;font-weight:bold;color:{EM};margin-top:8px;line-height:1.1">{e(r["name"])}</div>'
            f'<div style="{S}font-size:13px;color:{BUR};margin-top:4px;letter-spacing:.5px">{fmt(r["points"])} points</div>'
            f'<div style="{S}font-size:11px;color:{MUTED}">{fmt(r["calls"])} calls · {fmt(r["appointments"])} appts</div></td>')
TH = f'style="padding:10px 8px;border-bottom:1px solid {GOLD};{S}font-size:9.5px;letter-spacing:1.6px;color:{MUTED}"'
trs = ""
for k, r in enumerate(rows):
    pc = round((r.get("pct_called") or 0) * 100)
    rk = (f'<img src="{PAGE}img/ornament-{r["rank"]}.png" width="22" alt="{r["rank"]}" style="display:block;width:22px;height:auto">' if r["rank"] <= 3 else str(r["rank"])) if not zero else "·"
    td = f'style="padding:9px 8px;border-bottom:1px solid #EFE8DC;{S}font-size:13.5px;color:{INK}"'
    trs += (f'<tr><td style="padding:9px 8px;border-bottom:1px solid #EFE8DC;{F}font-size:18px;color:{EM}">{rk}</td>'
            f'<td {td}><table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="padding-right:9px">{avatar(r, 32)}</td><td style="{S}font-size:13.5px;color:{INK}">{e(r["name"])}</td></tr></table></td>'
            f'<td align="right" {td}>{fmt(r["calls"])}</td><td align="right" {td}>{fmt(r["appointments"])}</td>'
            f'<td align="right" style="padding:9px 8px;border-bottom:1px solid #EFE8DC;{S}font-size:13.5px;font-weight:bold;color:{BUR}">{fmt(r["points"])}</td>'
            f'<td align="right" style="padding:9px 8px;border-bottom:1px solid #EFE8DC;{S}font-size:12.5px;color:#2F6B4F">{("+" + fmt(r["yesterday_points"])) if r.get("yesterday_points") else "·"}</td>'
            f'<td align="right" style="padding:9px 8px;border-bottom:1px solid #EFE8DC;{F}font-size:15px;font-style:italic;color:{BUR}">{"Ticket" if r.get("raffle") else str(pc) + "%"}</td></tr>')
mover = max(rows, key=lambda r: r.get("yesterday_points") or 0) if rows else None
movertxt = (f'<b>{e(mover["name"])}</b> led yesterday with <b>+{fmt(mover["yesterday_points"])} points</b> '
            f'({fmt(mover["yesterday_calls"])} calls, {fmt(mover["yesterday_appointments"])} appointments).') if mover and mover.get("yesterday_points") else "Fresh board. Every dial counts from here."
reminder = d.get("reminder") or "Don't forget to tag everyone you called yesterday in FUB (2027-Yes, 2027-Maybe or 2027-No)."
reminder = reminder.replace("Morning reminder: ", "")
reminder = reminder[0].upper() + reminder[1:]
ribbon = ""
if sample:
    ribbon = (f'<tr><td style="background:#fff;border-bottom:1px dashed {GOLD};{S}font-size:12.5px;color:{BUR};text-align:center;padding:10px 14px">'
              f'{"PRACTICE EMAIL · " if PRACTICE else ""}Sample data: fictional names and numbers. Live Follow Up Boss numbers start Monday, Dec 7.</td></tr>')
elif preview:
    ribbon = (f'<tr><td style="background:#fff;border-bottom:1px solid {GOLD};{S}font-size:12.5px;color:{EM};text-align:center;padding:10px 14px">'
              f'{"PRACTICE EMAIL · " if PRACTICE else ""}Official roster: {len(d.get("rows", []))} agents, everyone at 0. Live Follow Up Boss numbers start Monday, Dec 7 at 12:00 AM HST.</td></tr>')
villain = ""
if adv:
    v = adv["quote"]; s_ = adv["song"]
    cardrow = email_card(v, S=S, F=F, ink="#FBF3E0", muted="#b9b19f", accent=GOLD2, bg=EM, border=GOLD, label=f"CHRISTMAS QUOTE OF THE DAY · {dnum.upper()}")
    villain = (cardrow +
               f'<tr><td style="background:{EM};padding:4px 30px 28px;text-align:center">'
               f'<div style="{S}font-size:11.5px;color:#b9b19f;margin-top:10px">Today\u2019s song: {e(s_["title"])}, {e(s_["artist"])}. Plays on the live page.</div>'
               f'</td></tr>')
    body = e(adv["body"]); extra = adv.get("extra") or ""
    if extra == "leader" and rows: body += f' Right now that is <b>{e(rows[0]["name"])}</b>.'
    if extra.startswith("A:"): body += f'<br><span style="color:{MUTED};font-size:12px">Answer on the live page.</span>'
    advtile = (f'<tr><td style="padding:26px 26px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid {LINE};background:#fff"><tr>'
               f'<td width="86" align="center" valign="middle" style="background:{PAPER};border-right:1px solid {LINE};padding:16px 6px"><div style="{S}font-size:9px;letter-spacing:2px;color:{GOLD}">{dlabel}</div><div style="{F}font-size:{26 if len(dbig)>2 else 40}px;color:{EM};line-height:1">{e(dbig)}</div></td>'
               f'<td valign="middle" style="padding:16px 18px"><div style="{S}font-size:9.5px;letter-spacing:2.2px;color:{GOLD}">TODAY&#8217;S BOX · {e(adv["type"].upper())}</div>'
               f'<div style="{F}font-size:21px;color:{EM};margin-top:4px">{e(adv["title"])}</div><div style="{S}font-size:13px;color:{INK};margin-top:6px;line-height:1.5">{body}</div></td></tr></table></td></tr>')
else:
    advtile = ""
prz = "".join(f'<td width="33%" valign="top" style="padding:0 5px"><img src="{PAGE}img/prizes/{f}" width="180" alt="" style="display:block;width:100%;max-width:180px;height:auto;border:1px solid {LINE}"><div style="{S}font-size:9px;letter-spacing:2px;color:{GOLD};margin-top:8px">{p}</div><div style="{F}font-size:16px;color:{EM};line-height:1.15;margin-top:2px">{t}</div></td>'
              for f, p, t in [("hilton.jpg", "FIRST", "A night at the Hilton Waikiki"), ("sunset-sail.jpg", "SECOND", "Sunset cruise for two"), ("printing.jpg", "THIRD", "Three months of free printing")])
html_out = f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The 13 Days of Christmas</title></head>
<body style="margin:0;padding:0;background:{IVORY}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{IVORY}"><tr><td align="center" style="padding:20px 8px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%;background:#fff;border:1px solid {LINE}">
<tr><td style="background:{EM};padding:0;text-align:center"><img src="{PAGE}img/garland-email.jpg" width="640" alt="" style="display:block;width:100%;height:auto"></td></tr>
{orn}
<tr><td style="background:{EM};text-align:center;padding:4px 24px 30px">
 <div style="{S}font-size:10.5px;letter-spacing:3.2px;color:{GOLD2}">TALK REALTY · {e(daytxt.upper())}</div>
 <div style="{F}font-size:40px;line-height:1.05;color:#FBF3E0;margin-top:12px">The 13 Days of <i style="color:{GOLD2}">Christmas</i></div>
 <div style="{S}font-size:11.5px;letter-spacing:2.4px;color:{GOLD2};margin-top:12px">DAY 1 DEC 7 · FINALE DEC 20, 2026 · DAILY LEADERBOARD</div>
</td></tr>
<tr><td style="background:{BUR};color:#FBF3E0;{S}font-size:13.5px;text-align:center;padding:12px 18px;border-top:1px solid {GOLD};border-bottom:1px solid {GOLD}"><span style="color:{GOLD2}">&#10022;</span> <b style="color:#F1E3C2">Good morning.</b> {e(reminder)}</td></tr>
{ribbon}
<tr><td style="padding:26px 26px 0;text-align:center"><div style="{S}font-size:10px;letter-spacing:2.6px;color:{GOLD}">STANDINGS</div><div style="{F}font-size:30px;color:{EM};margin-top:6px">Top of the Nice List</div>
 <div style="{S}font-size:12px;color:{MUTED};margin-top:4px">{"Sample · " if sample else ""}Updated hourly, 8 AM to 8 PM HST · Last updated {gen.strftime("%a %b %-d, %-I:%M %p")} HST</div></td></tr>
<tr><td style="padding:22px 18px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{pod}</tr></table></td></tr>
<tr><td style="padding:16px 26px 0;text-align:center;{S}font-size:13px;color:{MUTED}">{movertxt}</td></tr>
<tr><td style="padding:22px 18px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;border:1px solid {LINE}">
 <tr><td {TH}>#</td><td {TH}>AGENT</td><td align="right" {TH}>CALLS</td><td align="right" {TH}>APPTS</td><td align="right" {TH}>POINTS</td><td align="right" {TH}>YDAY</td><td align="right" {TH}>RAFFLE</td></tr>
 {trs}
</table><div style="{S}font-size:11px;color:{MUTED};margin-top:8px;text-align:center">2 points per call logged in FUB · 10 per appointment set · Raffle ticket at 80% of your database called</div></td></tr>
<tr><td style="padding:22px 26px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid {LINE}"><tr>
 <td width="25%" align="center" style="padding:14px 4px;border-right:1px solid {LINE}"><div style="{F}font-size:26px;color:{EM}">{fmt(team.get("calls"))}</div><div style="{S}font-size:9px;letter-spacing:1.6px;color:{MUTED}">TEAM CALLS</div></td>
 <td width="25%" align="center" style="padding:14px 4px;border-right:1px solid {LINE}"><div style="{F}font-size:26px;color:{EM}">{fmt(tags.get("2027-Yes"))}</div><div style="{S}font-size:9px;letter-spacing:1.6px;color:{MUTED}">2027 YES</div></td>
 <td width="25%" align="center" style="padding:14px 4px;border-right:1px solid {LINE}"><div style="{F}font-size:26px;color:{EM}">{fmt(tags.get("2027-Maybe"))}</div><div style="{S}font-size:9px;letter-spacing:1.6px;color:{MUTED}">2027 MAYBE</div></td>
 <td width="25%" align="center" style="padding:14px 4px"><div style="{F}font-size:26px;color:{EM}">{fmt(team.get("raffle_tickets"))}</div><div style="{S}font-size:9px;letter-spacing:1.6px;color:{MUTED}">RAFFLE TICKETS</div></td>
</tr></table></td></tr>
{advtile}
<tr><td style="padding:26px 0 0">&nbsp;</td></tr>
{villain}
<tr><td style="padding:26px 21px 0"><div style="{S}font-size:10px;letter-spacing:2.6px;color:{GOLD};text-align:center;margin-bottom:12px">THE PRIZES</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{prz}</tr></table></td></tr>
<tr><td align="center" style="padding:28px 18px 30px"><a href="{PAGE}" style="display:inline-block;background:{EM};color:#F1E3C2;text-decoration:none;{S}font-size:14px;letter-spacing:1.2px;padding:14px 30px;border:1px solid {GOLD}">VIEW THE LIVE LEADERBOARD</a></td></tr>
<tr><td style="background:{EM};text-align:center;padding:20px 22px;border-top:1px solid {GOLD}">
 <div style="{F}font-size:18px;font-style:italic;color:{GOLD2}">Know who's ready to move. Build stronger relationships.</div>
 <div style="{S}font-size:11px;color:#b9b19f;margin-top:10px;line-height:1.6">Only calls and appointments logged in Follow Up Boss count. Calls placed by an assistant on an agent's line during their calling hours are left out. Final day Sunday, Dec 20: log everything by 11:59 PM HST.</div>
</td></tr>
</table></td></tr></table></body></html>'''

txt = [f"The 13 Days of Christmas · {daytxt}", ("SAMPLE DATA. Fictional names, not real agents. Live numbers start Mon Dec 7." if sample else f"Official roster: {len(rows)} agents, everyone at 0. Live numbers start Mon Dec 7." if preview else ""), "Good morning. " + reminder, ""]
if leaders: txt += ["Top 3: " + " · ".join(f'{ord_(r.get("rank") or k + 1)} {r["name"]} ({fmt(r.get("calls"))} {'call' if r.get('calls')==1 else 'calls'}, {fmt(r.get("appointments"))} {'appt' if r.get('appointments')==1 else 'appts'}, {fmt(r.get("points"))} {'point' if r.get('points')==1 else 'points'})' for k, r in enumerate(leaders)), ""]
for r in rows: txt.append(f'{r["rank"]}. {r["name"]}: {fmt(r["points"])} pts ({fmt(r["calls"])} calls, {fmt(r["appointments"])} appts){" · raffle ticket" if r.get("raffle") else ""}')
if adv: txt += ["", f'Quote of the day ({e_(adv["quote"]["character"])}): "{nodash(adv["quote"]["line"])}"', "Watch it: " + asset(adv["quote"]["media"])[2]]
txt += ["", "Live leaderboard: " + PAGE, "", "Know who's ready to move. Build stronger relationships. Happy dialing & Mele Kalikimaka!"]
subj = ("PRACTICE - " if PRACTICE else "") + f"The 13 Days of Christmas leaderboard · {gen.strftime('%a %b %-d')}" + (" (SAMPLE DATA)" if sample else "")
os.makedirs(OUTD, exist_ok=True)
open(os.path.join(OUTD, "latest.html"), "w").write(html_out)
open(os.path.join(OUTD, "latest.txt"), "w").write("\n".join(txt))
open(os.path.join(OUTD, "latest-subject.txt"), "w").write(subj)
if "--example" in a:
    open(os.path.join(ROOT, "challenge", "email-example.html"), "w").write(html_out)
print(subj)
