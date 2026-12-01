# December Databank Challenge: page, data, daily email (built Nov 30 2026, Christopher t6301u)

## Where it lives
- Page (always on, GitHub Pages): https://cstrickland-hash.github.io/talk-scoreboard/challenge/
- Same page on the scoreboard front door: https://talk-scoreboard.onrender.com/challenge/ (box copy in /workspace/the-draw/site_public/challenge/, reads data from the GitHub Pages JSON)
- Repo: /workspace/talk-scoreboard-pages (cstrickland-hash/talk-scoreboard). Files: challenge/index.html, challenge/img/*, challenge/data/challenge.json, ci/challenge.py, ci/challenge_config.json, ci/challenge_email.py
- Workflow: .github/workflows/refresh.yml runs ci/challenge.py right after the main KPI pull (continue-on-error), every 30 min 7 AM to 8 PM HST. FUB key = existing FUB_API_KEY repo secret.

## Data rules (ci/challenge.py)
- Before Mon Dec 7 00:00 HST: SAMPLE data only (12 fictional elves), no FUB calls. Page + email carry SAMPLE banners.
- From kickoff: outgoing calls logged in FUB by each participant, 2 pts each; appointments created by the participant with a start date/time, 10 pts, once per (agent, lead). Window Dec 7 00:00 to Dec 20 23:59:59 HST. Most points wins, tiebreak appointments.
- Christopher (FUB 60) is excluded. Participants = ci/config.json roster minus 60 (42 people) until rsvp_user_ids is filled in ci/challenge_config.json.
- Database count locks on the first run after kickoff: people assigned in FUB minus Trash stage, saved inside the deployed JSON (db_lock) and reused; to freeze it permanently commit ci/challenge_db_lock.json. Raffle = unique contacts called / locked count >= 80%.
- VA exclusion: Joey Carter Jr. (FUB 130) calls AND appointments logged 1:00 PM to 9:00 PM HST any day are excluded (Elle's dialing window). Source: FUB call log Oct 29 to Nov 24 2026, all of seat 130's dialing sessions fell in that band. NOT confirmed by Elle or Christopher. Dry run Nov 23 to 29: 224 of 224 Joey-seat calls excluded, 0 counted.
- If FUB fails mid-challenge, the last deployed LIVE copy is kept.
- Dry run (past week): CHALLENGE_TEST_START=... CHALLENGE_TEST_END=... CHALLENGE_TEST_OUT=/tmp/x.json python3 ci/challenge.py --now ...

## Daily email to RSVP'd participants (NOT live)
1. Christopher/Devin give the RSVP list (names + emails). Put FUB ids in ci/challenge_config.json rsvp_user_ids and the emails in /workspace/xmas-challenge/rsvp.json (not in the public repo).
2. Box routine, daily Dec 8 to Dec 21 at 7:30 AM HST (after the 7:00 AM refresh): curl the deployed challenge.json, run `python3 ci/challenge_email.py --json <file> --out /workspace/xmas-challenge/email`, check mode == LIVE and generated_at is today, then send ONE email from cstrickland@pineapplehi.com, To: cstrickland@pineapplehi.com, BCC: RSVP list, subject from latest-subject.txt. Dec 7 send = kickoff email (zeros). Dec 21 = final results.
3. Guards: skip and alert Christopher if data is SAMPLE or stale (> 3 h old); never send twice the same day (log in /workspace/xmas-challenge/sent-log.jsonl); inside 8 AM to 9 PM HST.
4. Needs Christopher's go before the first live send (routine not created yet).
