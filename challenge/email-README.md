# December Databank Challenge: daily leaderboard email (how to automate it)

The leaderboard email is plain HTML with inline styles and table layout, so it works in Gmail, Outlook and phone mail apps. Every image is hosted on this site, so nothing needs to be attached.

## Links
- Example email (sample data): https://cstrickland-hash.github.io/talk-scoreboard/challenge/email-example.html
- Today's email, rebuilt automatically every 30 minutes, 7 AM to 8 PM HST: https://cstrickland-hash.github.io/talk-scoreboard/challenge/email/latest.html
- Today's subject line: https://cstrickland-hash.github.io/talk-scoreboard/challenge/email/latest-subject.txt
- Plain text version: https://cstrickland-hash.github.io/talk-scoreboard/challenge/email/latest.txt
- Raw numbers (JSON): https://cstrickland-hash.github.io/talk-scoreboard/challenge/data/challenge.json
- Live page: https://cstrickland-hash.github.io/talk-scoreboard/challenge/

Until Mon Dec 7 the numbers are SAMPLE data with fictional names, and the email says so in a red banner. From Dec 7 the same links carry live Follow Up Boss numbers.

## Data fields (challenge.json)
- `mode`: `SAMPLE` or `LIVE`. Only send when it says `LIVE`.
- `generated_at`: when the numbers were pulled (UTC). Only send if it is from today.
- `rows[]`: one per agent, already ranked. Each row has `rank`, `name`, `initials`, `photo` (path on this site, or null), `calls`, `appointments`, `points`, `yesterday_points`, `yesterday_calls`, `yesterday_appointments`, `unique_called`, `db_count` (locked Dec 7), `pct_called` (0 to 1), `raffle` (true at 80% or more).
- `team`: `calls`, `appointments`, `raffle_tickets`, and `tags` with counts for `2027-Yes`, `2027-Maybe` and `2027-No`.
- `roster[]`: everyone in the challenge, with `name` and holiday `photo`.

If you build your own template, these are the spots to fill each day:
- Day counter in the header (for example "Day 3 of 14")
- "Updated" time
- Top 3: ornament 1, 2 and 3 with name, points, calls and appointments
- One table row per agent: rank, name, calls, appts, points, yesterday, raffle %
- Tag totals and the brokerage totals line
- "Led yesterday" line (the agent with the most `yesterday_points`)

## Option A: Gmail with Google Apps Script (free, about 10 minutes)
1. Go to script.google.com, signed in as the sender, and make a new project.
2. Paste this in, putting the RSVP emails in BCC:

```javascript
function sendLeaderboard() {
  var base = 'https://cstrickland-hash.github.io/talk-scoreboard/challenge/';
  var t = '?t=' + Date.now();
  var data = JSON.parse(UrlFetchApp.fetch(base + 'data/challenge.json' + t).getContentText());
  if (data.mode !== 'LIVE') return;                         // never send sample numbers
  var age = Date.now() - new Date(data.generated_at).getTime();
  if (age > 3 * 3600 * 1000) return;                        // skip stale numbers
  var html = UrlFetchApp.fetch(base + 'email/latest.html' + t).getContentText();
  var subject = UrlFetchApp.fetch(base + 'email/latest-subject.txt' + t).getContentText();
  GmailApp.sendEmail(Session.getActiveUser().getEmail(), subject,
    'Open the live leaderboard: ' + base, {
      htmlBody: html,
      bcc: 'agent1@example.com, agent2@example.com'
    });
}
```

3. Under Triggers, add a time-driven trigger: Day timer, 7 AM to 8 AM. Set the project time zone to Pacific/Honolulu (Project Settings). The board refreshes at 7:00 AM HST.
4. Run it once by hand to approve permissions. Remove the trigger after Dec 21.

## Option B: Mailchimp
1. Create an audience (or tag) of the RSVP'd agents.
2. Create an email, choose Code your own, then Paste in code, and paste the HTML from `email/latest.html`.
3. Send or schedule it. Each morning, replicate yesterday's campaign and paste the new HTML. To make it fully hands-off, use the Mailchimp Marketing API (`campaigns` plus `campaigns/{id}/content` with `html`) from a small daily script.

## Option C: Follow Up Boss
FUB email is built for leads, so Gmail or Mailchimp is usually easier for an agent list. If you still want FUB, open the leaderboard link in a browser, select all, copy, and paste it into a new FUB email. The layout may simplify, because FUB's editor does not keep every style.

## Tips
- Keep it under 100 KB so Gmail does not clip it. Today's file is about 25 KB.
- Send one email a day, between 8 AM and 9 PM HST.
- Use BCC for the agent list so addresses stay private.

## v3 additions (Dec 1 2026)
- **Morning reminder line** (burgundy bar under the header): text comes from `reminder` in `challenge/data/challenge.json` (set in `ci/challenge_config.json`).
- **Advent tile of the day** and **Villain of the Day**: pulled from `challenge/data/advent.json` for the email's date (Dec 1 to 25, HST). Edit that file to change a day's surprise, villain quote, or song.
- Images are hosted on the GitHub Pages site (`challenge/img/...`), JPG/PNG only so Outlook and Gmail render them.

## v4: The 13 Days of Christmas (Dec 1, 2026)
- Renamed to "The 13 Days of Christmas". `data/advent.json` now has 14 boxes: Day 1 = Dec 7 ... Day 13 = Dec 19, plus the Finale box on Dec 20 (`label`, `date`, `quote`, `song`). A `teaser` object drives the pre-Dec 7 opener (countdown + sneak-peek box). Old 25-day file: /workspace/xmas-challenge/advent-25day-backup.json (box only).
- Page flow: full-screen Christmas Quote of the Day opener, then a click starts the day's song and opens today's box, then "On to the scoreboard". The scoreboard shows only header + countdown, the reminder, prizes, the leaderboard (rank, name/photo, calls, appts, points, database called, raffle), totals and the song player. All 13 boxes, the quote archive, hosts and the nice list sit in a collapsed section.
- Clips are optional buttons only ("Watch the scene", "Olaf clip"). They're official studio or rights-holder uploads, embed-verified.
- The villain concept and the snowman intro are removed.
- The Render mirror (talk-scoreboard.onrender.com) serves /workspace/the-draw/site_public/challenge/, a copy. After changes, re-copy: `cp -a challenge/. /workspace/the-draw/site_public/challenge/`.

## v4.1 (Dec 1, 2026)
- Opener: the screen is gift-wrapped (burgundy wrap, gold ribbons, bow). The day's character (original art in `img/cast/*.webp`) crosses the screen with a one-line gag, then the quote card appears with one button: **See the Scoreboard**. That click starts the day's song with sound and plays the unwrap: the bow lifts, the ribbons slide off, the wrap parts, and a gold burst with sparkles fades into the scoreboard (about 2.3 seconds). Skip jumps straight to the quote. Reduced motion skips the scene and uses a short gold fade.
- Each quote in `advent.json` has `character, line, cast, move (walk/run/sneak/gallop/sled/tumble), gag`.
- There is no music UI. Autoplay with sound is tried on load; otherwise the first pointerdown, keydown or touchstart anywhere starts it. The 200x200 YouTube player stays visible under the leaderboard because YouTube requires a visible player.
- Movie clips are removed. Team photos are back in the hero. The garland uses `img/garland-sym.webp`, a mirrored version that is exactly centered.

## v5: Real media only, no intro, scrolling scoreboard (Dec 8, 2026, preview branch)
- Rule (Christopher, Dec 8 2026): every character on the page, boxes, quote archive and the 9 AM email is REAL. Real film characters come from the rights holder's own hosted media (verified studio or network YouTube channel, or a verified studio GIPHY channel). Real people come from royalty free stock (Pexels or Pixabay). Nothing drawn, animated by us, or AI made. Never download and rehost movie footage. If a character can't be sourced that way, it is not used. The rule and registry live in `challenge/data/character_media.json`.
- `ci/check_character_media.py` is the gate (run it before any push; `--offline` skips network checks). It fails on a missing media object, a channel not on the allowlist, a clip that is not embeddable or is region limited, a GIPHY uploader that is not a verified partner, missing stock files, or any return of the drawn art folders. Also play each new clip once in the page: Universal Pictures At Home clips say embeddable but fail with player error 150, so that channel is not allowed.
- To add a character: add a `quote.media` object to the day in `advent.json` (see existing days for the fields), add it to the registry, run the gate.
- `cast`, `move` and `gag` fields are gone from `advent.json`. `img/cast`, `img/villains`, `img/grump.png` and the opener art are deleted. `/workspace/xmas-challenge/sprites/key.py` and `assets_build.py` are retired (they exit with a message).
- Page: the opener, gift wrap, snow and garland are gone. The page opens straight to the scores: podium, then a scrolling leaderboard using the same auto scroll as the office scoreboard (0.7 px per 40 ms, 25 s pause after touch, 4 s hold at the end, then back to the top). Scoring data, rules, songs and the 60 s refresh are unchanged. Below the fold: prizes, 14 boxes, quote archive, hosts, roster. `?tv=1` shows only the board.
- Email: `ci/character_media.py` builds the character card (official still, or the GIPHY 200w GIF, or the stock still). Text is de-dashed through `nodash()`. The 9 AM builder staged as `/workspace/xmas-challenge/email/build_simple_email_v4_real_media.py` (copy over `build_simple_email.py` after Christopher's go).

## v6: Live page Christmas theme, scoreboard layout, photorealistic AI characters (Dec 8, 2026, preview branch)
- Direction (Christopher, t7249u): keep the live page's Christmas look (emerald, burgundy, gold, garland, hanging ornaments for the top 3, snow, Cormorant Garamond and Inter) on the scoreboard layout (podium plus the auto scrolling leaderboard, same scroll timing). No intro, no full screen opener.
- Characters: each one is a photorealistic AI generated version (Grok Imagine: a still plus a 5 second live action loop, played muted, looped and lazy loaded). Files live in `challenge/media/ai/<character>.jpg` and `.mp4`. They are for idea review and must not be shared outside the preview. Cartoon, drawn, illustrated or 3D animated art is blocked by `ci/check_character_media.py`.
- Each AI asset keeps the official source as `media.alt` (studio or network YouTube clip, verified studio GIPHY GIF, or Pexels footage). The card links to it as "see the original scene". The 9 AM email keeps using the `alt` (official still or GIF) because the email goes to the team.
- To add a character: generate a photorealistic still and loop, put them in `challenge/media/ai/`, add a `media` object of type `ai_realistic` with `style: photorealistic`, a prompt that says photorealistic and not a cartoon, and an official `alt`. Run the gate.
