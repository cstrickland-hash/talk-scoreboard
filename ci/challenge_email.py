#!/usr/bin/env python3
"""Builds the daily December Databank Challenge leaderboard email (HTML + plain text) from challenge/data/challenge.json.
Usage: python3 ci/challenge_email.py [--json path] [--out dir] [--practice]
Writes <out>/latest.html, <out>/latest.txt, <out>/latest-subject.txt. Sends nothing."""
import html, json, os, sys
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
sample = d["mode"] != "LIVE"
gen = datetime.fromisoformat(d["generated_at"].replace("Z", "+00:00")).astimezone(TZ)
start = datetime.fromisoformat(d["challenge"]["start"]); end = datetime.fromisoformat(d["challenge"]["end"])
today = gen.date()
if today < start.date(): daytxt = f"{(start.date() - today).days} days to kickoff"
elif today <= end.date(): daytxt = f"Day {(today - start.date()).days + 1} of 14 · {(end.date() - today).days} days left"
else: daytxt = "Final results"
e = html.escape
F = "font-family:Georgia,'Times New Roman',serif;"
S = "font-family:Helvetica,Arial,sans-serif;"
PINE, CREAM, RED, GOLD, INK, MUTED = "#0E3B2C", "#F7F1E1", "#B3262E", "#C9A227", "#1F1A16", "#6B6457"
def fmt(n): return f"{n or 0:,}"
BALL = ["#B3262E", "#1d6b47", "#B8921F"]
def avatar(r, size, i=0):
    if r.get("photo"):
        return f'<img src="{BASE}{e(r["photo"])}" width="{size}" height="{size}" alt="" style="display:block;border-radius:50%;border:3px solid {GOLD};width:{size}px;height:{size}px;object-fit:cover">'
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" align="center"><tr><td width="{size}" height="{size}" align="center" valign="middle" '
            f'style="width:{size}px;height:{size}px;border-radius:50%;background:{BALL[i % 3]};border:3px solid {GOLD};color:#fff;{F}font-size:{size//3}px;font-weight:bold">{e(r["initials"])}</td></tr></table>')
pod = ""
for i in (1, 0, 2):
    if i >= len(rows): continue
    r = rows[i]; ow = 110 if i == 0 else 84; size = 84 if i == 0 else 66; pad = 0 if i == 0 else 26
    pod += (f'<td width="33%" align="center" valign="top" style="padding:{pad}px 4px 0">'
            f'<img src="{PAGE}img/ornament-{i + 1}.png" width="{ow}" alt="{i + 1}" style="display:block;margin:0 auto;width:{ow}px;height:auto">'
            f'<div style="height:8px;line-height:8px;font-size:0">&nbsp;</div>{avatar(r, size, i)}'
            f'<div style="{F}font-size:16px;font-weight:bold;color:{INK};margin-top:6px">{e(r["name"])}</div>'
            f'<div style="{S}font-size:18px;font-weight:bold;color:{RED}">{fmt(r["points"])} pts</div>'
            f'<div style="{S}font-size:12px;color:{MUTED}">{fmt(r["calls"])} calls · {fmt(r["appointments"])} appts</div></td>')
trs = ""
for k, r in enumerate(rows):
    bg = "#fbf6e8" if k % 2 else "#ffffff"; pc = round((r.get("pct_called") or 0) * 100)
    rk = (f'<img src="{PAGE}img/ornament-{r["rank"]}.png" width="26" alt="{r["rank"]}" style="display:block;width:26px;height:auto">' if r["rank"] <= 3 else str(r["rank"]))
    trs += (f'<tr style="background:{bg}"><td style="padding:7px 6px;{F}font-weight:bold;color:{PINE}">{rk}</td>'
            f'<td style="padding:7px 6px;{S}font-weight:bold;color:{INK}"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="padding-right:8px">{avatar(r, 30, k)}</td><td style="{S}font-weight:bold;color:{INK};font-size:14px">{e(r["name"])}</td></tr></table></td>'
            f'<td align="right" style="padding:9px 6px;{S}color:{INK}">{fmt(r["calls"])}</td>'
            f'<td align="right" style="padding:9px 6px;{S}color:{INK}">{fmt(r["appointments"])}</td>'
            f'<td align="right" style="padding:9px 6px;{S}font-weight:bold;color:{RED}">{fmt(r["points"])}</td>'
            f'<td align="right" style="padding:9px 6px;{S}color:#2a7a4f;font-size:13px">{("+" + fmt(r["yesterday_points"])) if r.get("yesterday_points") else "·"}</td>'
            f'<td align="right" style="padding:9px 6px;{S}color:#8a6d12;font-size:13px;font-weight:bold">{"🎟️" if r.get("raffle") else str(pc) + "%"}</td></tr>')
mover = max(rows, key=lambda r: r.get("yesterday_points") or 0) if rows else None
ros = [r for r in d.get("roster", [])]
cells = ""
for k, r in enumerate(ros):
    if k and k % 8 == 0: cells += "</tr><tr>"
    cells += (f'<td width="12.5%" align="center" valign="top" style="padding:6px 2px">{avatar(r, 52, k)}'
              f'<div style="{S}font-size:10px;line-height:1.2;color:{PINE};margin-top:4px">{e(r["name"].split()[0])}</div></td>')
nice = (f'<tr><td style="padding:18px 18px 0"><div style="{F}font-size:22px;font-weight:bold;color:{PINE}">On the Nice List this year</div>'
        f'<div style="{S}font-size:12px;color:{MUTED}">Everyone in the challenge, Santa hats on 🎅</div>'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:6px"><tr>{cells}</tr></table></td></tr>') if ros else ""
movertxt = (f'<b>{e(mover["name"])}</b> led yesterday with <b>+{fmt(mover["yesterday_points"])} pts</b> '
            f'({fmt(mover["yesterday_calls"])} calls, {fmt(mover["yesterday_appointments"])} appts).') if mover and mover.get("yesterday_points") else "Fresh board. Every dial counts from here."
ribbon = ""
if sample:
    ribbon = (f'<tr><td style="background:{RED};color:#fff;{S}font-size:14px;font-weight:bold;text-align:center;padding:10px 14px;border-top:2px dashed #E6C766;border-bottom:2px dashed #E6C766">'
              f'{"PRACTICE EMAIL · " if PRACTICE else ""}SAMPLE DATA. Fictional elves, not real agents. Live Follow Up Boss numbers start Mon Dec 7.</td></tr>')
html_out = f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>December Databank Challenge</title></head>
<body style="margin:0;padding:0;background:{CREAM}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{CREAM}"><tr><td align="center" style="padding:16px 8px">
<table role="presentation" width="640" cellpadding="0" cellspacing="0" style="max-width:640px;width:100%;background:#fffdf6;border:1px solid #e3d6b5;border-radius:16px;overflow:hidden">
<tr><td style="background:{PINE};text-align:center;padding:26px 18px 18px;border-bottom:5px solid {GOLD}">
 <div style="{S}font-size:12px;letter-spacing:3px;color:#E6C766">TALK REALTY · 🎄 · {e(daytxt.upper())}</div>
 <div style="{F}font-size:34px;line-height:1.1;font-weight:bold;color:{CREAM};margin-top:8px">December <i style="color:#E6C766">Databank</i> Challenge</div>
 <div style="{S}font-size:15px;color:#EFE5CC;margin-top:6px">Mele Kalikimaka · Dec 7 to 20 · Daily leaderboard</div>
</td></tr>
<tr><td height="10" style="background:{RED};font-size:0;line-height:0;border-bottom:4px solid #F7F1E1">&nbsp;</td></tr>
{ribbon}
<tr><td style="padding:20px 18px 6px">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
  <td width="130" valign="middle"><img src="{PAGE}img/david-santa-real.jpg" width="120" height="120" alt="Santa David" style="display:block;border-radius:50%;border:4px solid {RED}"></td>
  <td valign="middle" style="padding-left:12px"><div style="background:#fff;border:2px solid {RED};border-radius:16px;padding:12px 14px;{F}font-style:italic;font-weight:bold;font-size:17px;color:#8E1C23">“Santa Claus wants you to have a great Christmas and a great business!”</div>
  <div style="{S}font-size:13px;color:{MUTED};margin-top:8px">{movertxt}</div></td>
 </tr></table>
</td></tr>
<tr><td style="padding:6px 18px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
 <td align="center" width="33%"><img src="{PAGE}img/devin-elf-real.jpg" width="72" height="72" alt="Devin the Elf" style="display:block;margin:0 auto;border-radius:50%;border:3px solid {GOLD}"><div style="{S}font-size:12px;color:{INK};margin-top:4px"><b>Devin the Elf</b></div></td>
 <td align="center" width="33%"><img src="{PAGE}img/amelia-elf-real.jpg" width="72" height="72" alt="Amelia the Elf" style="display:block;margin:0 auto;border-radius:50%;border:3px solid {GOLD}"><div style="{S}font-size:12px;color:{INK};margin-top:4px"><b>Amelia the Elf</b></div></td>
 <td align="center" width="33%"><img src="{PAGE}img/christopher-reindeer-real.jpg" width="72" height="72" alt="Christopher the Reindeer" style="display:block;margin:0 auto;border-radius:50%;border:3px solid {GOLD}"><div style="{S}font-size:12px;color:{INK};margin-top:4px"><b>Christopher</b> · cheering, not competing</div></td>
</tr></table></td></tr>
<tr><td style="padding:14px 18px 0"><div style="{F}font-size:24px;font-weight:bold;color:{PINE}">Top of the Nice List</div>
 <div style="{S}font-size:12px;color:{MUTED}">{"SAMPLE · " if sample else ""}Updated {gen.strftime("%a %b %-d, %-I:%M %p")} HST</div></td></tr>
<tr><td style="padding:12px 18px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{pod}</tr></table></td></tr>
<tr><td style="padding:18px 18px 4px"><div style="{F}font-size:22px;font-weight:bold;color:{PINE}">Full Leaderboard</div>
 <div style="{S}font-size:12px;color:{MUTED}">2 pts per call logged in FUB · 10 pts per appointment set · Tiebreaker: most appointments</div></td></tr>
<tr><td style="padding:6px 12px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;font-size:14px">
 <tr style="{S}font-size:10px;letter-spacing:1px;color:{MUTED}"><td style="padding:6px;border-bottom:2px solid {GOLD}">#</td><td style="padding:6px;border-bottom:2px solid {GOLD}">AGENT</td><td align="right" style="padding:6px;border-bottom:2px solid {GOLD}">CALLS</td><td align="right" style="padding:6px;border-bottom:2px solid {GOLD}">APPTS</td><td align="right" style="padding:6px;border-bottom:2px solid {GOLD}">PTS</td><td align="right" style="padding:6px;border-bottom:2px solid {GOLD}">YDAY</td><td align="right" style="padding:6px;border-bottom:2px solid {GOLD}">RAFFLE</td></tr>
 {trs}
</table></td></tr>
<tr><td style="padding:18px 18px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="6"><tr>
 <td width="33%" align="center" style="background:#E8F2EC;border:2px solid #2a7a4f;border-radius:12px;padding:10px"><div style="{F}font-size:24px;font-weight:bold;color:#1d5a3a">{fmt(tags.get("2027-Yes"))}</div><div style="{S}font-size:12px;color:#1d5a3a">2027-Yes</div></td>
 <td width="33%" align="center" style="background:#FBF3DA;border:2px solid {GOLD};border-radius:12px;padding:10px"><div style="{F}font-size:24px;font-weight:bold;color:#7d6312">{fmt(tags.get("2027-Maybe"))}</div><div style="{S}font-size:12px;color:#7d6312">2027-Maybe</div></td>
 <td width="33%" align="center" style="background:#F8E4E4;border:2px solid {RED};border-radius:12px;padding:10px"><div style="{F}font-size:24px;font-weight:bold;color:#8E1C23">{fmt(tags.get("2027-No"))}</div><div style="{S}font-size:12px;color:#8E1C23">2027-No</div></td>
</tr></table><div style="{S}font-size:13px;color:{MUTED};text-align:center;margin-top:6px">Brokerage total: {fmt(team.get("calls"))} calls · {fmt(team.get("appointments"))} appointments · {fmt(team.get("raffle_tickets"))} raffle tickets</div></td></tr>
{nice}
<tr><td style="padding:16px 18px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
 <td valign="middle" style="padding-right:10px"><div style="background:#fff;border:2px solid #4b6b1f;border-radius:14px;padding:10px 12px;{F}font-style:italic;font-weight:bold;font-size:15px;color:#3b5216">The Holiday Grump says: “Bah! Nobody calls their WHOLE database in two weeks.” Prove him wrong today. 📞</div></td>
 <td width="96" valign="middle"><img src="{PAGE}img/grump.png" width="96" alt="The Holiday Grump" style="display:block;width:96px;height:auto"></td>
</tr></table></td></tr>
<tr><td style="padding:18px"><div style="background:#EFE5CC;border-left:5px solid {RED};border-radius:10px;padding:12px 14px;{F}font-style:italic;font-size:16px;color:{PINE}">Today's script: “Hey [name]! I'm calling everyone in my world before the year ends. What are your big plans for 2027? Is real estate anywhere on the radar?”</div>
 <div style="{S}font-size:13px;color:{INK};margin-top:10px">Tag every contact <b>2027-Yes</b>, <b>2027-Maybe</b> or <b>2027-No</b> with a one line note. 🎟️ Call 80% of your locked database to earn a raffle ticket.</div></td></tr>
<tr><td align="center" style="padding:0 18px 22px"><a href="{PAGE}" style="display:inline-block;background:{RED};color:#fff;text-decoration:none;{S}font-weight:bold;font-size:16px;padding:13px 26px;border-radius:999px;border:2px solid {GOLD}">See the live leaderboard 🎄</a></td></tr>
<tr><td style="background:{PINE};text-align:center;padding:18px;border-top:5px solid {GOLD}">
 <div style="{F}font-size:17px;color:#E6C766">Know who's ready to move. Build stronger relationships.</div>
 <div style="{S}font-size:14px;color:{CREAM};margin-top:4px">Happy dialing &amp; Mele Kalikimaka!</div>
 <div style="{S}font-size:11px;color:#cfc6ad;margin-top:10px">🎄 Open the live page for the music (Carol of the Bells, rock).<br>Prizes: 1st one night at the Hilton Waikiki · 2nd sunset cruise for two · 3rd free printing for 3 months.<br>Only calls and appointments logged in Follow Up Boss count. Calls placed by a VA or assistant are left out. Final day Sun Dec 20, log everything by 11:59 PM HST.</div>
</td></tr>
</table></td></tr></table></body></html>'''
txt = [f"December Databank Challenge · {daytxt}", ("SAMPLE DATA. Fictional elves, not real agents. Live numbers start Mon Dec 7." if sample else ""), ""]
for r in rows: txt.append(f'{r["rank"]}. {r["name"]}: {fmt(r["points"])} pts ({fmt(r["calls"])} calls, {fmt(r["appointments"])} appts){" · raffle ticket" if r.get("raffle") else ""}')
txt += ["", "Live leaderboard: " + PAGE, "", "Know who's ready to move. Build stronger relationships. Happy dialing & Mele Kalikimaka!"]
subj = ("PRACTICE - " if PRACTICE else "") + f"December Databank Challenge leaderboard · {gen.strftime('%a %b %-d')}" + (" (SAMPLE DATA)" if sample else "")
os.makedirs(OUTD, exist_ok=True)
open(os.path.join(OUTD, "latest.html"), "w").write(html_out)
open(os.path.join(OUTD, "latest.txt"), "w").write("\n".join(txt))
open(os.path.join(OUTD, "latest-subject.txt"), "w").write(subj)
if "--example" in a:
    open(os.path.join(ROOT, "challenge", "email-example.html"), "w").write(html_out)
print(subj)
