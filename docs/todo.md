# To do

Open tasks by who does the work. The educator and admin tracks run in parallel: building and troubleshooting the app never waits for content, and content never waits for the app. Within each role, **Now** comes first and later work is grouped by version; the admin's build work is the running list of [upcoming versions](#upcoming-versions). When a task is done, delete it; if it changed where things stand, add a dated entry to [progress](progress.md). What completes each version: [roadmap](roadmap.md).

## Educator

### Now: Version 1 MVP

- [ ] Think of 2–3 things you'd like the supervised student to explore (with a note each on what you have in mind). Add them on MentalMaps (☰ → MentalMaps): type them into the list, or tell the chat, or attach your notes with 📎 and tick what to add.

- [ ] Before the first race: check the goals on MentalMaps are what you'd like the race to practice, since its questions come from them; then sit with the supervised student for their first race.

### Later: Version 1 MVP

- [ ] Talk with Lerni yourself for a few days and watch your own MentalMap; tell the admin what's confusing, or mention it in the Tell Lerni box.
- [ ] Try the conversation with the supervised-student voice, then sit beside the supervised student for a short first conversation. Keep notes private, or mention them in the Tell Lerni box.

### Later: Version 4 The educator's Chat

- [ ] Pick one goal (acceleration or fractions) and gather a worksheet or answer key for it, to give Lerni through Chat when Version 4 arrives.

## Admin

### Now

- [ ] Read the private repeat report (Claude runs it on existing labels, on your screen only; never committed).
- [ ] Check v3.7 on the iPhone and iPad (both on the same Wi-Fi as the Mac): Games, the ⭐ tap and "+3" in Chat, both MentalMap screens, and Hold to talk.
- [ ] Turn off extra usage (paid credits) on the Claude account Lerni uses (claude.ai → Settings → Usage), so Lerni can never spend credits; Lerni also rests if a call ever uses them.
- [ ] Pick Lerni's voice ([admin reference: Voice](reference/admin.md#voice); set it, then install the service again), try Hold to talk on the iPad, then with the supervised student and an adult nearby (Version 2 is done when their map grows from a spoken conversation).
- [ ] **Before the new cars load:** Claude finds a side-on photo with a free licence on Wikimedia Commons for each of 15–20 new cars and drafts their stats with a source per number (the 12 current cars get the new stats too); the Porsche 918 moves to its price when new (the admin's call, 2026-11-19); you approve each download and check the stats. Claude cuts the photos out with `scripts/lift_car.swift` and drafts `garage.json` with each photo's credit, private on the home server; it reaches production at a "ship it" deploy.
- [ ] Optionally delete the old plan files on the home server (`~/.lerni/student/plans/`); nothing reads them any more.

### Upcoming versions

What ships next, in order, one PR per row ([how versions work](roadmap.md#versions)):

First a garage worth coming back to, since every measurement needs races ([spec 09c](../plans/specs/09c-garage.md)); then longer sessions within the Claude plan's limits ([plan](../plans/longer-sessions.md)), with Chat finding what the student likes and a night job turning it into bridges and the day's questions ([why](prd/student.md#decisions)); each change is measured:

1. **v4.27, lighter chat turns:** supervised chat on Haiku 5.5 tested (the admin's call) with a switch back, and Lerni knows it has Games (real replies said it had none). The failures in 30 real supervised exchanges, read in place and confirmed by the admin, are what the picks judge: a blind paired comparison the admin picks in the session, one pick and an optional why per pair; ties set aside; Haiku kept when a Beta posterior on winning 40%+ of the rest clears 80%, both set before looking. A shorter history was checked on made-up 17-message conversations and dropped: it lost 2 of 4 early facts to save 7% of input tokens. Result: Haiku 4, Sonnet 4, 2 ties on the 10 pairs where the replies differed most (73%), so supervised chat stays on Sonnet.
2. **v4.28, Lerni remembers yesterday's chat** (the admin's call, 2026-12-04; it said it couldn't): at 05:00 Haiku reads the student's last chat day in the logs and writes a 2–3 line recap, which starts every chat that day (one small call a day, the same all day). An eval like v4.27's long history: does the reply use yesterday's fact, and does the recap ever make one up.
3. **v4.29, a local tagger in shadow:** `llama-server` with Qwen3.5-4B at 4-bit (16 GB memory, about 16 GB disk free), beside Haiku on the same exchanges, reading the logs in place (the admin's call) and keeping only agree/disagree counts; a person settles each disagreement, since agreeing with Haiku isn't being right, and reviews about 20 agreements, since both can be wrong. Reported: agreement with a Wilson range, kappa, invalid outputs, latency, and memory. Local first once `answered` agrees 90%+ within each value (overall, always giving the common answer would pass) and `skip` misses none of 60 skip cases ([the bar](../plans/longer-sessions.md#d-a-local-model-on-this-mac-tagger-first-shadow-only)); then Haiku only on what code can detect (a timeout, invalid output, the local service down), with about 1 exchange in 10 still compared. One test that a failing local service falls back, and a setting to switch back. Training only on people's labels, never on Claude's outputs without Anthropic's permission.
4. **A check, not a version yet: a storage version.** Per-student JSON files move into SQLite behind one storage interface: the riskiest part of any later migration, worth it even without Django, and the data Versions 5–7 build on.
5. **Versions 5–7** ([roadmap](roadmap.md)), gated (the admin's call, 2026-11-10): Version 5, suggested goals, built switched off until enough probe data (for example 10 🔭 taps), with a visible reason and dismissals remembered, its proposals ordered by Thompson sampling with Beta priors over areas or kinds of bridge (probe topics rarely recur), a person still accepting each (rule 5); Version 6, remembering, designed first and built once a goal's checked bank holds about 8, on the existing schedule (the goal boxes' fixed ladder of 1, 3, 7, and 14 days, not SM-2; FSRS only after about 500 reviews and the forgetting curves below), with no ⭐ for recall; Version 7, its own release after a written safety plan: a distress flag to the educator, replies checked before they're shown or spoken, a filter for personal details typed, set-aside checks everywhere, session and daily limits, worrying ungraded bonus answers shown to the educator, and a way to reach the educator for consent.

How PRs are split:

- **One row per PR:** one change, or related changes the admin grouped (with the docs they change), or one docs-only change.
- **In order:** each branch starts from `main` after the PR before it merges.
- **Each PR carries its own docs:** code manifest, todo, and progress for what it ships, and its version: the `vX.Y:` title and `version` in `pyproject.toml`.
- **Merged only by the admin,** after the "done when" is checked on the real devices.
- **The shipped version stays in use:** each PR says in a Deploying section whether it's safe to put on the home server while the family uses it, how, and the caveats ([admin reference](reference/admin.md#updating-the-home-server)).
- **When a PR merges:** tag `main` with its version, delete its row, and add a dated entry to [progress](progress.md). Work found along the way gets a new row or a task below, not a bigger PR.

Versions 1 and 2 also need sessions, not code: the educator sets goals, rehearses, and sits beside the supervised student (Educator and Student tasks above and below).

### Later

- [ ] **Bonus lines over 120 characters (seen in v4.26's eval, on main too):** about 1 in 8 grader lines runs over `MAX_WHY`, so the student sees a plain "Thanks for explaining!" instead; ask for under 100 characters, or trim at a sentence end (no eval needed).
- [ ] **Chat's prompt cache is never read (seen in v4.27):** every chat call writes about 2,000 tokens to the cache and reads none, even 33 seconds apart; find why (the history goes as one new message each turn?) before trimming anything else.
- [ ] **Chat failures the admin confirmed (2026-12-04, 30 real supervised exchanges):** asks the same question again after the student moves on; talks about its memory confusingly ("I can't see yesterday", then reuses it); the same praise opener (6 of 30); replies long enough to be talked over (4 of 30 stopped); takes a misheard name literally; a follow-up the student can't picture. Fix by persona lines, one eval case each.
- [ ] **A held-out grader set:** v4.26's 89% (kappa 0.92) came from tuning on its own answers. Fresh made-up answers to new questions, graded by the admin in the session, run once with the rules frozen; report kappa with its range, the too-generous and too-strict rates, and the share with a usable grade (not the plain "Thanks"). About 40 answers give a wide range; say so.
- [ ] **Redesign the writing checklist (the admin, 2026-12-02):** the admin doesn't like the yes/no framework (topic sentence, details, describing words, wrap-up, capitals). Propose a new one, then check its grader the way v4.26 checks the bonus grader.
- [ ] **Read Chat's new interests (about two weeks after v4.22 ships):** new interests per week from the map journal against the 4 weeks before it, and the share of supervised Chat replies ending with a question about the student (from the logs); if new interests don't rise, try a daily opener that asks about one thing they did.
- [ ] **Races per week (the baseline now; read again two weeks after v4.17 ships):** days with races per week and races on each day played, from `stats.sqlite`'s `races` table; each arrival date is a before-and-after point (an interrupted time series).
- [ ] **Read the usage meter (about a week after v4.12 ships):** `lerni stats` ends with Claude use by feature; decide whether it reorders v4.27–v4.29. The trip pauses deploys from 2026-11-19, so that week is the meter's baseline: after v4.16, compare window share and wait times before and after v4.16 (an interrupted time series).
- [ ] Reading: the shortlist's Whale Shark link answers 404; fix it in the Sheet and import again. Later: the educator edits sources in the app, and a full summary in the student's own words (spec 11).
- [ ] If a screen can't be built well in Gradio, move that one screen to Django early, beside the current app ([Beyond the family](roadmap.md)'s approach).
- [ ] **Keep more (after v4.17.3):** Upload's and the educator's attached text; writing paragraphs and spelling words in the ledger too (paragraphs are in the logs now). If an analysis needs why one candidate beat another, add the picker's scores to `written`.
- [ ] **From the shelved v4.18 (2026-11-30):** banked questions race (up to 1 a race, not again for 7 days, retired after 3 right in a row); an idea right every time (at least twice) leaves races but stays open for Version 6 recall; a Beta posterior per goal (for example P(share right > 0.9)) replaces the fixed `STRUGGLING` 0.6 and `MASTERED` 0.9 cut-offs; the educator grades real bonus and writing answers (for v4.23).
- [ ] Spelling: a photo of the class list through Upload, confirmed before it's saved (left out of v4.10; Upload can't read images yet).
- [ ] **A difficulty model (now; analysis only, a script reading `stats.sqlite`):** one logistic model of right or wrong on level, format, area, and attempt, goals sharing strength (a Rasch model with item features), against the 60–65% target. Per-question Elo waits: too few repeats until v4.18 races banked questions. If levels are off, a later version changes how they're picked.
- [ ] **Forgetting curves and learning (in about 2–3 months):** per goal, whether the 1, 3, 7, and 14-day boxes predict recall, before any FSRS; learning measured by a multiple-baseline design (bridges starting on different goals or areas at staggered times, as the educator ticks them), never by switching features off and on, since learning doesn't reverse.
- [ ] Chat for everyone (split from one Chat, 2026-10-30): an independent student's Chat proposes goals for their own map and takes feedback about the app.
- [ ] A second backup place for a broken disk: an external drive (`lerni backup run --to …` in the agent) or Time Machine. The nightly copies (v3.20) are on the same disk.
- [ ] After a week of family use: compare each feature's Claude use (Chat, tagger, Upload, the Tell Lerni box) and decide whether any can move to a cheaper model.
- [ ] Try the voice with the students before deciding whether a hosted voice (Inworld, about $18 a month) is worth it; a hosted service means student audio leaves the house, so it needs the educator's agreement first.
- [ ] Tell Lerni box: PDFs (its Claude call takes text only; Upload on My MentalMap still reads PDFs).
- [ ] `feedback.summarize` is unused since v2.14 (the chat writes the note); remove it with its test, or use it for chat feedback.
- [ ] After the first supervised sessions, if useful: count redirects per session, and a "flag this reply" button for the adult nearby.
- [ ] Try Chat on the iPad and a phone with the keyboard open; then a VoiceOver and keyboard-only pass.

### Later: Version 3 Play and points

- [ ] Embeddings, later uses ([spec 10](../plans/specs/10-local-embeddings.md#later-uses-described-not-built)): Chat's goals ranked by the student's message (if wanted), the "same as" shortlist once items rest, and near-duplicate ideas grouped in `lerni stats`; the 2026-11-10 review's deferred uses, each with its trigger ([options](../plans/v4.1-repeats-by-theme.md#the-reviews-verdicts-on-more-embedding-uses)).
- [ ] Bonus questions are sometimes missing from a set (the race eval, 2026-11-11: the old prompt wrote none in 2 runs, the new one 0, 1, and 2 in 3): find out why before Version 6 leans on them.
- [ ] Race writes take twice as long as planned (139 s for 15 questions on a full map, 2026-11-12; 70 s at v3.42), with a 13,500-character prompt: find what grew (map, bank examples, quality rules) and trim it, or write fewer a call, before v4.16's overnight supply. Slower writes also use more of the Claude plan.
- [ ] A batch on one goal repeats itself: the second write rewrote 10 of the first round's 15 questions though they were held to avoid (2026-11-11, one goal, 2 writes for 11 kept). Look at how held questions reach the prompt before the full batch.
- [ ] A week after v3.40: read the server log's counts of questions dropped by meaning; add made-up Spanish pairs to the bake-off when a Spanish miss is seen.
- [ ] Pit stop: fill a toy car's fuel gauge with quarters, then the same amount with eighths (fixed math, no Claude calls); the educator sketches the scene first.
- [ ] An educator "reset points", and Games for independent students.
- [ ] Other games: Beat builder (rhythm and fractions), Recipe mixer (ratios), Build and balance.
- [ ] One race question a set that combines two goals (from v3.46, set aside when the morning plan took its idea lists, 2026-11-10).
- [ ] A "this question seems wrong" button that doesn't use up a race (the blind check catches most wrong keys since v3.14).
- [ ] Arrivals (the v4.17 review): a car removed from `garage.json`, or no longer covered, leaves its id in the player's `hearts` and `arrived` (harmless; tidy it when points move to SQLite); check the CI badge stays green after the first merge now that `secrets` runs on pushes.
- [ ] Garage extras: read-aloud 🔊 on cards; a short "here are your keys" moment on buying (reduced motion respected); paint and a number plate bought with ⭐; shark, rocket or dinosaur bodies for students who aren't into cars; an educator preview of a student's race questions. From the 2026-11-19 engagement research ([spec 09c](../plans/specs/09c-garage.md)): an odometer of lifetime miles from right answers that unlocks tracks (desert, snow, night); a gauge and licence level (Learner → Pro → Champion) per goal; an educator's cheer shown at the next sign-in (stored text, so a rule 6 line); a weekly recap at sign-in from the night job; a weekly goal with misses forgiven, never a daily streak; racing a family member's ghost on the same questions; themed sets that unlock a car's history card; a printable deck of the student's cars; a "new car arrived" push notification, once a screen moves to Django.
- [ ] The morning plan's shortlist cut-off (`SHORTLIST`, 12): set it from the connections the admin approves or dismisses in sessions, which log their similarity and rank, once about 30 have a decision (v4.25 left it out).
- [ ] Stat duel, next (v4.23): horsepower per tonne (division) once level 5 is reached often; then a car science ladder, one small hand-written meaning set per topic, each unlocked once the one before is known (the admin's list, 2026-12-01, easiest first): parts and their jobs, gas and electric and hybrid, which wheels push, tyres and grip, weight, stopping, air pushing back, cylinders, gears, turbos, electric launch, power per weight, torque, the 4 strokes, speed squared, octane.
- [ ] Two weeks after v3.7: are Lerni's questions getting real answers, or are points just being hunted? `answered` is Claude's judgment, not a check, so spot-check it in `lerni logs`. Tune the points, or stop.
- [ ] Two weeks after v3.18 (about 2026-11-03): read the results log; is each goal at about 50–75% right? If not, change `UP_AT`/`DOWN_AT` or the level descriptions in `QUIZ_SYSTEM`.
- [ ] After a week of bonus rounds: read the results log's bonus tiers (how often nailed, partly, tried) and spot-check that grading is fair; tune `GRADE_SYSTEM` or the points if not.

### Later: Version 6 Remembering

- [ ] Personal personas: Lerni learns what each student likes over time (topics, examples, answer length), starting from the persona for their kind; visible to the student, and to the educator for a supervised student.
- [ ] Later, once the results log has months of data: embedding hints for proposals already on the map, "kind of" suggestions, and near-repeat race questions.

### Before anyone outside the family uses the app

- [ ] **The educator's weekly check (about 5 minutes a week):** about 10 one-tap judgements, picked by expected value: P(bad) × reach (how often that question or goal will race again) × severity (a wrong answer key over awkward wording), plus 1–2 random ones for an honest bad-question rate; the blind checker's pick shown beside Lerni's answer, so the educator verifies instead of solving; the why box made prominent, since a why steers every future question on that goal; and a weekly too easy / about right / too hard per goal. Signals across students count once there's more than one family.
- [ ] **Fit the P(bad) score (once the admin's review batches give about 100 labels):** a small logistic model of bad-or-not on the ledger's signals (a surprising miss, repeat misses, the checker's doubt, slow answers), checked on held-out labels before educators see its ranking.
- [ ] Delete for good, for real: erase the item from its map journal, results, and concepts (a `lerni forget` command); until then the screen says the history and nightly copies keep it (the admin's call, 2026-10-27).
- [ ] Design privacy back in (the admin, 2026-11-30): until then everything is kept. Start from rule 6 as of v4.17.1 (text only in the logs, a year; usage and awards 90 days; held items deleted when their day ends) and decide what to keep, for how long, and where.
- [ ] Replace the Claude Code adapter with an API-key adapter (`env:ANTHROPIC_API_KEY`).
- [ ] Files in Gradio's cache (uploads, any voice audio) are reachable by URL to anyone signed in; serve them only to their owner, or keep none.
- [ ] A short notice of where messages go and that answers can be wrong.
- [ ] A flood of sign-ins mustn't stall signed-in pages: run the password check off the request threads with a small limit.
- [ ] Maybe a daily cap per student.
- [ ] Run Lerni under its own standard macOS account, with only its data and Claude sign-in, and bind it to localhost once every device reaches it over Tailscale (deferred from away from home, 2026-11-10).

### Deferred review findings (small; family scale)

- [ ] Stat duel (v4.23 review): "Show me" on the duel's news line scrolls nowhere for a student with no real car yet (the 🃏 Duel button is hidden); the first round's meaning question counts toward the level at every level.
- [ ] **Race eval (v4.2–v4.4):** "level 5 still makes a race" and "1 or 2 bonus questions" each failed in 2 of 3 runs, though a level-5 rerun kept 13 of 15 (level 1 kept only 3 once in v4.6.4, its prompt unchanged); if they keep failing, look at the bonus rate in production's results and the one-goal, one-interest eval map.
- [ ] **v4.4 review:** a minus after a letter ("x-3") still reads as a space, so it doesn't match "x - 3"; fix if sums with letters come up.
- [ ] **v4.3 review:** a broken points file resets the student quietly (moved aside, by design); list `*.broken-*` files in `lerni service status` so the admin sees it.
- [ ] **Outside reviews (2026-11-10):** restore refuses while a server started by hand still runs; set-aside by meaning re-checked when a held set is raced, not only when written; a failed blind check holds its set back and counts in the banner (before Version 7); a set-aside made during bonus grading reaches its feedback line (before Version 7); backups: leave `logs/` out of `--to` copies, warn on drives without file permissions, prune `.before-restore-*`, and `status` says STALE after 2 days; one embedder call at a time (a semaphore); the embedder's output parsing (noisy stdout, NaN); the morning plan's start-up and 05:00 runs racing `ran_today`; connections keyed by interest name, so a rename drops one; interest names and goal notes unfenced in the morning and area prompts; a docs-drift pass (architecture on the blind check, learning concepts on areas, the student PRD's consent wording).
- [ ] **Chat:** Stop before the first word can be slow and a quick re-ask may say "Still answering"; the two chat panels allow 8 answers at once instead of 4 (share one concurrency id); a cancel can log "Exception ignored"; the new message isn't JSON like earlier turns; when Claude isn't set up the supervised screen greets over a disabled box; the guns redirect offered squirt guns (offer something unrelated).
- [ ] **Upload and feedback:** cap how big a .docx may expand when read, and show a friendly message for a malformed one; a file-read error can hide its cause; no server-side check for real names in proposals; "Tick what to add" shows when every idea is already on the map; `lerni feedback done` can lose an entry saved at the same moment and finds entries by position; editing feedback after checking keeps the old summary; Claude pads goal notes with restatements.
- [ ] **The map:** top interests rank by all-time days rather than the last 30; a faded explained goal can be listed twice in the block; the MentalMaps timer ticks on every page; an unreadable map file shows a Gradio error; `lerni logs` can fail if a purge runs mid-read.
- [ ] **Educator chat:** a proposal names its target, so an old one can change a newer item with the same name; Clear or a new student can be undone by a reply still arriving; 📎 notes are sent again every turn; removals are reported as "Added".
- [ ] **The educator's page (v3.25):** a student added, renamed, or archived in Settings shows in the menu and picker only after a reload; with two or more students the picker doesn't remember the last pick; an empty folded list reads "Goals (0)".
- [ ] **Tagging:** two quick answers' tags can land out of order, and a subject change counts against the newest bridge rather than the one in the answer before.
- [ ] **MentalMap list:** a redraw trusts the owner set by the last checked handler and doesn't re-check the viewer (every edit does).
- [ ] **Games:** v3.30 review: on a wrong last answer the finish fanfare and the spoken right answer overlap; v3.21 review: tapping a garage tile while a wrong answer's why shows skips to the next question (the waiting card lives only on screen); a tap within 0.8 s is dropped silently; v3.16 review: with the driven car gone from the garage file, the starter can be both the drawn car and the slow rival; the Sound switch shows "on" for a frame on the first page load while off; an all-caps rival name of about 18 letters runs a little past its label pill; the MentalMaps points line refreshes only on picking a student. Garage file: a car removed from it disappears from its owners (add a `retired` flag instead, and say so in the admin reference); one route-test path is rewritten by the test client; the picture route serves any signed-in account, has no `nosniff`, and caches a replaced picture for a day. `lift_car.swift`: a bad crop number crashes it, it keeps every foreground object (a person beside the car), writes full size, and may ignore a photo's rotation.
- [ ] **Groups:** a group ticked in the Tell Lerni box can bring back a removed name without Put back, and one failing member skips the rest; the tagger can link any two names on the map without seeing the existing groups, and "Not under" blocks one direction only.
- [ ] **Services (v3.11 review):** the crossed-data and port checks know only the default folders and ports (read the other agent file instead), and don't catch both servers run from one checkout.
- [ ] **Names (v3.12 review):** spellings that differ only in spaces and punctuation count as one, so a set-aside "he'll" also blocks "hell" and "its" blocks "it's" (it errs toward blocking); a merge that finds a group loop keeps the first link it sees, which may not be the true one.
- [ ] **Memory (v3.10 review):** a resting item named only in the tagger's `about` doesn't wake (harmless: the tagger sees only the map); the concept ledger rewrites its whole file on each right answer and is never trimmed (about 600 KB a year); the map block can keep "Goals to bridge toward" with every goal line too long to fit.
- [ ] **Right answers (v3.14 review):** `_number` reads a choice's first number, so with a sum given, "Car 2" or "0 to 60 in 3 s" can be dropped wrongly (never a wrong key let through); two choices with the same number aren't caught; `week()` groups by goal name, so a renamed goal splits; seconds include reading the last why.
- [ ] **Chat points (v3.7 review):** the ⭐ baseline is read when an answer ends, so a much faster tagger could add points before it and "+3" wouldn't show (read it when the answer starts); two answers close together announce only the second; "⭐ N +3" stays on the button until the next refresh; `games_tab` still types the header ⭐ as Markdown.
- [ ] **Garage (v3.5 review):** a driven car gone from the garage file leaves no tile saying "Driving" (the hero shows the starter); with no garage file a new player reads "Every car is yours! 🏆" over an empty Showroom; a cartoon car's Spec card holds only the ⚡ line (skip it); the Spec card's price line writes $2,500 instead of using `PRICE_PER_STAR`; car names go into the result line's Markdown unescaped; after buying on the finish screen the new car shows only on the next race; ⚡ 1–5 stands for only 3 race outcomes (⚡⚡⚡ to ⚡⚡⚡⚡⚡ race alike: use ⚡ 1–3 or a smooth boost); `usd: true` loads as $1 and `name: null` shows "None".
- [ ] **Names and races (v3.4 review):** a failed first Race tap makes a second waiting tap try Claude twice more (remember the failure for a few seconds); when the only goal is removed, its held questions still race; the Race catch-all logs nothing (log the error's type only); re-adding "shark" drops the removed "sharks" history; after Put back a kind can sit under both a group and that group's parent.
- [ ] **Safety:** nothing tells the educator when a student says they're hurt (a content-free "check in with the student" flag would); a sad-but-not-harm message ("my dog died") isn't clearly covered; the disclosure eval runs each case once and checks keywords.
- [ ] **Menu:** the closed drawer is still reachable by keyboard and VoiceOver.
- [ ] **Accounts:** two educators archiving each other leaves none (recover with `lerni student add`); password hashing runs inside the account write lock; a live session can guess its current password in Settings without the sign-in delay; a non-ASCII cookie gives a 500; an archived account is detectable by timing; `/signin` has no Origin check and `/signout` is a GET; the data folder is created 0755; a password change doesn't sign out other devices.
- [ ] **v3.44 review:** a morning call that fails is marked as run, so a restart that day doesn't retry it (retry once at the next start-up); a start-up at 5:00 can run two calls at once and save twice (make "ran today" atomic).
- [ ] **v3.42 review:** the one-car-comparison cap reads only the question's text and whole car names (not the choices, "the P1", or one name inside another); the 5:00 write-ahead sleeps in one stretch, so a clock change moves it an hour; held questions already a few races deep aren't rewritten at 5:00, so they keep the levels they were written at; a question Claude writes for a goal outside the set isn't checked against that goal's month of ideas; the Variety line's "asked before" counts spaced reviews too.
- [ ] **v3.31 review:** when the stricter answer check leaves too few questions, the agreed ones are thrown away and the next Race tap writes and checks a whole set again (hold them for the next try).
- [ ] **v3.7–v3.29 reviews (small):** a tagger `same_as` can fold an interest into a goal (allow interest to interest only); Chat's set-aside line lists 8 names and no aliases; journal lines grow large and nothing is trimmed; goal boxes, "missed lately", and reviews each define "got it" differently; `service status` exits 0 when stopped; `install` replaces the agent file before it starts; the educator's reword suggestion comes pre-ticked and hides the old notes; voice failures while running aren't logged, and Whisper's "Thank you." on near-silence reaches Claude; read-aloud: quick taps start several `say` runs, and `*` or `>` are read oddly; the race card still says more ⚡ moves the car farther; Rich markup in a log tail crashes the failure report; `usd: true` loads as $1.
- [ ] **Tests:** the role check on each educator handler, cookie expiry, and a supervised cookie calling an educator event over HTTP.

### Admin tool maintenance

- [ ] Add database, CLI, and full-workflow tests.
- [ ] Clear ruff lint debt in `src/` (99 findings on 2026-08-23, mostly style).
- [ ] Run mypy and fix type errors.
- [ ] Add `lerni --version`.
- [ ] Check empty-database, invalid-ID, and concurrent-access behavior.

## Student

### Later: Version 1 MVP

- [ ] Independent student (the admin first): talk with Lerni over a few days on your own device, add a goal on My MentalMap, and check it matches what you talked about; note what's confusing.
- [ ] Supervised student: try the MVP with the educator beside them. They can say no or stop at any time.

### Later: Version 3 Play and points

- [ ] Supervised student: a first race with the educator beside them, then answer Lerni's questions in the conversation for points; buy a car.
