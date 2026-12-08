"""Real character media for the 13 Days of Christmas email (Christopher, Dec 8 2026: real media only).
Used by ci/challenge_email.py and the daily 9 AM email builder. Gmail strips video and scripts, so the email uses:
  YouTube clips  -> the official studio upload's own still image (i.ytimg.com), linked to the official clip
  official GIFs  -> the verified studio channel's own GIPHY GIF (200 px wide), linked to its GIPHY page
  stock footage  -> the real-person still from Pexels footage (hosted on the Pages site), linked to the Pexels page
The page preview shows photorealistic AI versions (type ai_realistic) for idea review; the email always uses the official `alt` of each character. Set CHALLENGE_PAGE_BASE to preview before the media files are published."""
import html, os, re
PAGE = os.environ.get("CHALLENGE_PAGE_BASE", "https://cstrickland-hash.github.io/talk-scoreboard/challenge/").rstrip("/") + "/"
e = html.escape

def nodash(s):
    """The daily email must contain no dashes in visible text (prepare_challenge_email.py gate)."""
    return re.sub(r"\s*[\u2013\u2014]\s*", ", ", re.sub(r"(?<=\w)-(?=\w)", " ", s))

def asset(m):
    """(image url, width px, link url, link label, caption) for one media object."""
    t = m["type"]
    if t == "youtube":
        w = 150 if m.get("aspect") == "9/16" else 300
        return m["still"], w, m["watch"], "Watch the official clip", f'Official clip from {m["owner"]} on YouTube'
    if t == "giphy":
        return m["gif200"], 200, m["watch"], "See it on GIPHY", "Official GIF from Home Alone on GIPHY"
    return PAGE + m["still"], 300, m["watch"], "See the footage", f'Real person, stock footage by {m["creator"]} on Pexels'

def email_card(q, *, S, F, ink, muted, accent, bg, border, label="CHRISTMAS QUOTE OF THE DAY", width_attr=True):
    """One table row (<tr>) with the real still, the quote and its attribution. S and F are font-family css strings."""
    m = q.get("media")
    if not m: return ""
    if m.get("type") == "ai_realistic": m = m["alt"]  # the team email uses the official still or GIF; AI versions are for idea review only
    src, w, link, lab, cap = asset(m)
    film = m.get("film", ""); who = m.get("credit", "")
    alt = nodash(f'{q["character"]}, {film}')
    return (f'<tr><td align="center" bgcolor="{bg}" style="background-color:{bg};padding:18px 22px 6px 22px;">'
            f'<div style="font-family:{S};font-size:11px;letter-spacing:2.4px;color:{accent};font-weight:bold;">{e(label)}</div>'
            f'<a href="{e(link)}" style="text-decoration:none;"><img src="{e(src)}" width="{w}" alt="{e(alt)}" style="display:block;margin:12px auto 0 auto;width:{w}px;max-width:100%;height:auto;border:1px solid {border};border-radius:8px;"></a>'
            f'<div style="font-family:{S};font-size:11px;color:{muted};padding-top:6px;">{e(nodash(film))}{(" &middot; " + e(nodash(who))) if who else ""} &middot; <a href="{e(link)}" style="color:{muted};">{e(lab)}</a></div>'
            f'<div style="font-family:{F};font-style:italic;font-size:21px;line-height:1.3;color:{ink};padding-top:12px;">&ldquo;{e(nodash(q["line"]))}&rdquo;</div>'
            f'<div style="font-family:{S};font-size:12px;letter-spacing:1.6px;color:{accent};padding-top:8px;font-weight:bold;">&mdash; {e(q["character"]).upper()}</div>'
            f'<div style="font-family:{S};font-size:10px;color:{muted};padding-top:6px;">{e(cap)}</div>'
            f'</td></tr>')
