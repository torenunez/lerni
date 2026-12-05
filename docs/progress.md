# Progress

Where things really stand, then a dated log, newest first. Completed work is recorded here; nothing here is a future task. The plan and each version's status: [roadmap](roadmap.md). Next steps: [to-do list](todo.md).

Record each kind of "done" only when it actually happens, with the date: code built, content approved, app ready, a student session held. Passing tests show code behaves as specified; they don't make anything ready for a student.

## Current state (2026-12-04, v4.27 on the home server, reachable away from home over Tailscale: Versions 1 and 2 built: the conversation, MentalMaps, HTTPS, and voice; Version 3's race, garage, stat duel, and Chat points; Version 9's spelling, blocks, money, rulers, reading, and writing in races)

- **Built:** the student app's core (student accounts, sign-in, Lerni's conversations, the MentalMap with its tagger and logs kept a year, Upload and educator feedback, and the educator agent); `lerni serve` with a sign-in page and one app with a ☰ menu by role: an independent student's Chat, My MentalMap (an editable list, the picture, and Upload), and Settings; an educator's student page (a Suggest a goal box, goal progress this week by area, the folded list, and the picture), opened at sign-in, with Students in Settings; a supervised student's Chat, full screen, and Games (a race for points spent on real cars; educators race too); good answers in Chat earn points too. Hold to talk with spoken answers; a Claude usage warning and rest; race checks by meaning, on the home server's own model. Both servers run as LaunchAgents (`lerni service`). The admin tool (`lerni`, with `lerni student`, `lerni logs`, `lerni feedback`, and `lerni stats`). A [code manifest](code-manifest.md) of every file. Tests: 294 passed.
- **Designed:** the interest map, goals, the tagger, upload, feedback, and the supervised conversation ([specs/04-interest-map.md](../plans/specs/04-interest-map.md)); approved with PR #12. Harder races, practice on the map, and probes ([spec 09b](../plans/specs/09b-harder-races.md)). Local embeddings ([spec 10](../plans/specs/10-local-embeddings.md)). The order from here: Versions 4–7 ([roadmap](roadmap.md)).
- **Not yet:** a recorded supervised session (the supervised student has used it informally).

When something changes, update this section and add a log entry below.

## Log

### 2026-12-04 (lighter chat, v4.27)

- v4.27 ([plan](../plans/v4.27-lighter-chat.md)): supervised Chat got its own model setting and a blind paired comparison against Haiku (`compare.py`). The admin first confirmed 7 failures in 30 real supervised exchanges, then picked the 10 pairs where the replies differed most: Haiku 4, Sonnet 4, 2 ties (73%, under the 80% bar), so it stays on Sonnet. Lerni now knows it has Games and never points to videos. A shorter history lost 2 of 4 early facts to save 7%, so it was dropped. The memory pair showed Lerni can't recall yesterday, which became v4.28.

### 2026-12-02 (a grader check, v4.26)

- v4.26 ([plan](../plans/v4.26-grader-check.md)): the admin graded 19 made-up bonus answers in the session, and `scripts/eval_graders.py` compares the real grader with them (`agreement.py`: the table, a linear-weighted kappa with a bootstrap range, generosity). The old rules agreed on 44% (kappa 0.55): too strict on nailed ("every key idea"), too generous on tried. The tier rules were rewritten to the admin's scale: 89% (kappa 0.92, 0.79–1.00), tuned on the same set, so real answers in the audit are the honest test. The writing checklist waits for a redesign (to-do).

### 2026-12-01 (set-aside calibration, v4.25)

- v4.25 ([plan](../plans/v4.25-calibration.md)): the admin labeled 24 example questions in the session (the rows stay on the home server). `ASIDE` moved from 0.55 to 0.48: it now catches 4 of the 6 rows the admin wouldn't race, where 0.55 caught 1, and blocks one good row by mistake. The two still missed sound more like their own goal; the writer's prompt is the main guard. The writer gained two rules from the same labels: no rounding question whose answer is 0, and no "which is more" between equal numbers. At the deploy, the admin's new set-aside topics were added to the student's map through the map's code. Rule 5 now says labels needed while building are asked for in the session. The shortlist cut-off waits for the connections' own decisions (to-do).

### 2026-12-01 (the question audit, v4.24)

- v4.24 ([plan](../plans/v4.24-review-batch.md)): `lerni audit draw`, `mark`, and `report`, run weekly in a Claude session (rule 5). About 10 rows from the week's ledger in three strata: up to 5 likely wrong (a miss on a goal usually right, or an idea missed twice), 3 more at random, and up to 2 the blind check doubted. Each is drawn uniformly within its stratum and shown shuffled, so the group stays hidden, and every chance is logged. The admin replies by number; ok goes into the checked bank as Good, while bad and fix never race again and steer the writer. `report` gives a stratified share of bad questions with a 95% range for the writer's rate (add-two smoothing, no finite-population correction), the targeting's lift, and the blind check's precision. The command is `lerni audit` because `lerni review` is the admin tool's spaced review. The first batch is ready after the student's next races: the ledger has held question text only since v4.17.3. Replaces the shelved v4.18 check screen.

### 2026-12-01 (stat duel, v4.23)

- v4.23 ([plan](../plans/v4.23-stat-duel.md)): 🃏 Duel in Games, between races, once the student owns a real car. Five rounds of their own cars against the bot's (any garage car here, never a covered one): pick horsepower, 0–60, or top speed, each with a few words on what it means; the better number wins. One question by level follows: what the stats mean first (the admin's call: horsepower, acceleration, and top speed before any maths), then which number wins, rounding, how many more, and seconds quicker, checked exactly as decimals. The first round of every duel stays a meaning question. 1 ⭐ per right answer, at most 10 a day; the level moves every 5 answers (`duel/<username>.json`); each answer goes to the ledger. Fixed maths, no Claude calls. News line and ✨ NEW on the Duel button. Named v4.20 until today; it ships as v4.23, so versions only go up, and the upcoming rows move to v4.24–v4.28.

### 2026-11-30 (Chat finds interests, v4.22)

- v4.22 ([plan](../plans/v4.22-chat-interests.md)): the supervised persona answers the student's question first, then about every other reply ends with an easy question about them (a favorite, something they did or made, something they wonder about), sometimes about something new beyond their usual interests, as a choice of two or a short open question; the safety rules in code still forbid personal details. No new screen, so no news line. Evals: `eval_supervised.py` 10 of 10 (3 new). Moved ahead of the stat duel (the admin, 2026-11-30).

### 2026-11-30 (what's new pops, v4.19.2)

- v4.19.2 ([plan](../plans/v4.19.2-whats-new.md)): new things pop for the student (the admin's request; option A, a banner card, with D's marker, from a mockup of four). The newest line in `news.py` the student hasn't dismissed shows once at the top of Games, with Show me (jumps to the spot) and Got it, read aloud for a supervised student; the spot wears ✨ NEW for 5 days from its first showing. The first line is v4.19's Spec cards and 🏆. Rule 10 now asks every student-facing PR for its line.

### 2026-11-30 (bridges in races, v4.19.1)

- v4.19.1 ([plan](../plans/v4.19.1-bridges.md)): bridges from interests to goals inside the race, no new screen (the admin's call, replacing a planned row of question buttons). A new question format, "the idea behind it" (how something in an interest works, worked out with a goal's skill: "Each Rimac Nevera has 4 electric motors. How many in 5?"), is in every written set and kept by the picker, one a race when held. The writer sees every car stat (top speed, weight, year, country too) and may explain listed engine words truly, never with an unlisted number. Probes prefer the science behind an interest. Morning-plan hooks use an interest as what it is for the student (the dismissed "Bolide → Subject" read it as a meteor). Bulk decisions now happen in a Claude session, and educator feedback is designed for the most leverage from about 5 minutes a week (rule 5). Evals: `eval_race.py bridges` 2 of 2 (the first run's Multiplication bridge was about equal groups, not cars; the wording was tightened), `eval_morning.py` 6 of 6.

### 2026-11-30 (spec cards and parking bays, v4.19)

- v4.19 ([spec 09c](../plans/specs/09c-garage.md)): My cars is a row of parking bays, one for every car here: the student's own with a Spec card (top speed, 0–60, horsepower, weight, year, country, price) and a 🏆 on the best in their garage for top speed, 0–60, horsepower, and weight (worked out on each draw; none for price, which would reward cost), the rest as grey outlines, titled "N of M". The four new stats are optional in the garage file. v4.18 (check a few questions) was shelved the same day: the admin's Sheet batches cover feedback for now, and the to-do list holds the plan for making the most of an educator's 5 minutes a week.

### 2026-11-30 (the question ledger, v4.17.3)

- v4.17.3: the question ledger (`ledger/<user>/<day>.jsonl`) keeps each race question's life as events, for the admin's four analyses (variety, difficulty, the quality funnel, before and after): each writer call with its model, app version, prompt fingerprint, whole input, and whole reply; each candidate with a stable `qid`, checked or doubted; held ones dropped as the map moves on; each slot shown (choice, typed, reading, bonus); and each answer with the pick or what was typed, nudges included. `stats.sqlite` folds it into `questions` (one row per question, its `outcome` answered, unanswered, doubted, dropped, or never shown), `writes`, and `question_events`. v4.17.2's race lines in the logs stop; `lerni ledger backfill` copies any, once.

### 2026-11-30 (keep everything, v4.17.2)

- v4.17.2: keep everything (the admin's decision: Lerni is in learning and optimization mode, and only the family uses it on the home server). Rule 6 is rewritten: no retention limits; the only limits are the public repo and outside services. Conversation logs, Claude usage counts, and points awards are no longer deleted. Every race question and reading passage (with its writing prompts) is logged when written, checked or doubted, raced or not, and every race answer with the pick; until now only a hash and labels were kept. `q` joins each line to the results. Next, v4.17.3 turns this into a question ledger built for analysis.

### 2026-11-20 (the night job after the outage, v4.17.1)

- v4.17.1: the night job's writing moved from 02:00 to 09:00, tried again every half hour until 12:00. Every Claude call from 02:00 to 06:36 had failed on two nights while every daytime call worked, so the home internet is out from about midnight to 9 (the admin's report); the morning plan hadn't run since 2026-11-16. Yesterday's held items are still deleted at midnight, since that needs no internet (rule 6).

### 2026-11-19 (new arrivals, v4.17)

- v4.17 ([plan](../plans/v4.17-new-arrivals.md), [spec 09c](../plans/specs/09c-garage.md)): new arrivals. Covered cars (`"coming": true` in `garage.json`) sit under the Showroom with a ❤️ each; one arrives each Friday, the cheapest the student hearts (else the cheapest), and a covered car is never sold, even to a direct call. The educator's progress card shows the next car and the hearts. The roadmap puts a garage worth coming back to first (the admin's call, after the student raced less): v4.17 new arrivals, v4.18 check a few questions, v4.19 spec cards, v4.20 a stat duel, then the rest moved down three. Also README badges (CI, version, license), CI tests on merges to `main`, and the commit check ignoring the repo's own public address. Review (fresh Opus): a ❤️ tap during a delivery could buy the car (fixed, with a regression test); the badge line was refused by the commit check (the admin's call: ignore the repo's address). Tests: 330 pass. The new cars' photos (Wikimedia Commons) and stats, and the Porsche 918's price when new, are loaded at the deploy.

### 2026-11-18 (the night job, v4.16)

- v4.16 ([plan](../plans/v4.16-night-job.md)): the night job. At 02:00 (retries until 06:00), one run per supervised student: yesterday's held items deleted, interest–goal pairs shortlisted by meaning with the local embedder (12, provisional), the morning plan proposing only from the shortlist, then the day's 6 races and first passage. Every job time in `schedule.py`, with a table in the admin reference. Each connection keeps its rank and similarity, and its outcome as numbers once it closes; the stats copy has a `connections` table for the tick rate by rank. The morning eval showed names alone barely separate the pairs on a small map, so the cut-off waits for v4.18's labels. The admin's calls: split from check a few questions (v4.17), and ship before calibrating.

### 2026-11-18 (the roadmap after v4.14, v4.15)

- v4.15 (docs only): the roadmap reordered around the admin's ideas. The night job (v4.16: bridges shortlisted by meaning, the morning plan, the day's questions, with check a few questions and a log for analysis), Chat asking what the student likes (v4.17), a grader check (v4.18), lighter chat (v4.19), a local tagger (v4.20), then a storage check before Versions 5–7. Measurement decisions (labels only from people; a difficulty model now; methods per version) and a rule 6 line for the educator's grades of real answers. Version 10, Beyond the family, gates anyone outside the family; no Django now.

### 2026-11-18 (writing races, v4.14)

- v4.14 ([plan](../plans/v4.14-paragraph.md)): writing races. Once a day, the race right after the first reading race is one typed paragraph to a prompt written with that passage (a response or a creative one, taking turns, at no extra Claude call). A 5-item checklist (capitals and the sentence count by code, the rest by the small model), one thing done well and one to try, one revision; each ✓ moves the car. Misspellings go to the Spelling fold as suggestions, added on the educator's tick. The paragraph only in the conversation logs. The admin's calls: a writing race, once a day.

### 2026-11-17 (reading races, v4.13)

- v4.13 ([plan](../plans/v4.13-reading.md)): reading races. A passage above the track from the educator's picks (27, from a shortlist Sheet, kept in the data folder), at a level Lerni checks with the Flesch–Kincaid grade; `.gov` pages fetched so facts come from the page. Five questions: the kind (tap), why (said or typed), a choice, sentences in order (taps), and an open answer graded by the small model with one describing-word nudge. The educator's Reading fold and `lerni stats` show the level and last week's counts. Eval 6 of 6 after one 404 link was swapped. A fresh review's findings fixed; from now on reviews fix only what breaks the main path, loses data, or breaks a rule (CLAUDE.md rule 4). Tests: 326 pass.

### 2026-11-17 (usage meter, CI, and secret scanning, v4.12)

- v4.12 ([plan](../plans/v4.12-usage-meter.md)): every Claude call leaves one numbers-only line in `usage/<day>.jsonl`, named by its feature (`with using(...)`), and `lerni stats` shares the 5-hour and weekly windows' movement out by feature. A real call confirmed the SDK's token fields and that window shares arrive before the result. GitHub Actions now checks each PR (ruff on changed files, 39 tests marked `ci`, gitleaks), with a weekly full-history scan. A gitleaks scan of all 426 commits found one false positive (prose), now in `.gitleaksignore`; nothing to rotate. A fresh review's findings fixed. Tests: 322 pass.

### 2026-11-17 (rulers in races, v4.11.2)

- v4.11.2 ([plan](../plans/v4.11.2-rulers.md)): rulers join blocks and money as a picture track. A two-sided ruler, centimeters on top and inches below at one real scale (the admin's call), so the link between them shows every time. Six levels from reading centimeters to converting and comparing; lengths are exact fractions, typed as 1.5, 1 1/2, or 1½. A fresh review's 8 findings fixed. Tests: 319 pass.

### 2026-11-17 (money in races, v4.11.1)

- v4.11.1 ([plan](../plans/v4.11.1-money.md)): money joins blocks as a picture track; a race's picture goes to the track that needs it most, and one sitting out gets needier each time. Real United States Mint coin images (public domain, in the repo) at their real sizes relative to each other, the admin's calls; bills drawn. Six levels from a coin's worth to making change, amounts in whole cents, typed as 35, 1.35, or $1.35. A fresh review's 6 findings fixed. Tests: 317 pass.

### 2026-11-17 (typed questions in races, v4.11)

- v4.11 ([plan](../plans/v4.11-typed-in-races.md)): one game, the admin's call. Races switch between multiple choice, spelling words, and blocks by themselves: at least one of each kind available, the spare questions to the kind missed most lately or with the most due. Blocks (levels 1-6 toward multiplication, an emoji from an interest or squares) come with a Math goal; a typed answer moves the cars like a choice. The student's Spelling section and its own stars went; the educator's Spelling fold stays. Money (v4.11.1) and rulers (v4.11.2) come next. Tests: 312 pass.

### 2026-11-17 (reach wording, v4.10.1)

- v4.10.1: the startup line and the architecture said "home network only", out of date since Tailscale (v4.8); they now say the home network or the family's tailnet, never public.

### 2026-11-17 (Spelling, v4.10)

- v4.10 ([plan](../plans/v4.10-spelling.md)): Spelling, its own ☰ section for a supervised student and educators. Lerni says a word, a sentence, and the word again, slowly with a 1 s pause each side (the admin's iPad check); the student types it and code grades it, with autocorrect off. The educator's class list comes first, then Lerni's picks from the student's interests; missed words come back the next day, and 4 right in a row (1, 3, 7, 14 days apart) is learned. 2 ⭐ a word and 5 for a perfect round, up to 50 a day. The eval passes 9 of 9; a fresh review's 7 findings are fixed. A photo of the list waits for Upload to read images. Tests: 309 pass.

### 2026-11-17 (Tell Lerni ships as v4.9)

- Tell Lerni on questions, built as v4.7, rebased onto v4.8 and renumbered v4.9 so versions stay in order (the admin's call); Version 9's PRs move to v4.10, v4.11, v4.13, and v4.14, and the rows after them to v4.15–v4.17. The morning plan's retries (v4.6.3) pass the guidance notes too. Tests: 294 pass.

### 2026-11-17 (away from home documented, v4.8; new ways to answer planned)

- v4.8 ([plan](../plans/v4.8-away-from-home.md)): the Tailscale setup in the admin reference (placeholders only) and a Version 8 story in the student PRD. The iPad is tagged and reaches only production; both phones follow the members rule. Timing on cellular and a deploy over SSH were dropped.
- Version 9, new ways to answer ([spec 11](../plans/specs/11-new-ways-to-answer.md)): from the admin's notes after a meeting with the supervised student's teacher: typed answers and spelling, picture math (blocks, coins and bills, rulers), reading in three kinds of text with the 5 Ws, and a first paragraph. Spelling and picture math come before the usage meter, reading and the paragraph after it (v4.9–v4.13; the rows after them move to v4.14–v4.16).

### 2026-11-16 (Tailscale live; a home-screen icon, v4.6.5 built)

- Away from home: v4.6.4 merged and deployed. Production and development are served over Tailscale, tailnet only (ports 443 and 8443), and production works on the admin's phone over cellular. The tailnet's access rules were already in place: members reach only Lerni's two ports, a device tagged for the iPad only production, and only the admin applies tags. The docs PR stays v4.8.
- v4.6.5 ([plan](../plans/v4.6.5-app-icon.md)): bookmarks on the home screen showed a plain gray letter. The admin picked the MentalMap icon from a mockup: green for production, gray with a red DEV band for development. The icon is served to anyone (the phone fetches it signed out), and the pages name the bookmark Lerni or Lerni Dev.

### 2026-11-16 (harder questions at the top; v4.6.4 built)

- v4.6.4 ([plan](../plans/v4.6.4-harder-top.md)): v4.6.3 merged and deployed. The win-rate check-in found levels 4 and 5 answered right far above the 60% target and races won far above 1 in 3, with level 5 a ceiling; levels 1–3 sat near the target, and the rivals' pace matches it (a win needs 4 of 5). A level 6 now sits above 5: three steps, or the wrong step in a rival's worked answer. Levels, steps, and rivals are otherwise unchanged. The race eval's `levels` case passes at 1, 5, and 6; level 6 reads somewhat harder by eye. Tests: 287 pass.

### 2026-11-14 (goal priorities and a fair share; v4.6.3 built)

- v4.6.3 ([plan](../plans/v4.6.3-goal-ranks.md)): v4.6.2 merged and deployed. Goals have a priority, High, Medium, or Low (the admin chose plain words over P1/P2/P3), set per area with a per-goal override, Medium until set. Race sets take the goals furthest behind their fair share: priority (2×, 1×, 0.5×) times how each is going over 14 days (1.5× under 60% right, 0.5× at 90% or more). The boxes' daily-to-14-day swing no longer picks goals. A 14-day simulation on a copy of production's data, with Math and Language on High: a 2-goal area fell from about 19% of questions to 10%, and every goal stayed between about 3% and 6%. Also: the 5:00 write-ahead failed two mornings running with only `ResultError` in the log; it now tries again every half hour until 9:00, and a failed call logs its reason and status (never its text).

### 2026-11-12 (Tell Lerni on questions; v4.7 built)

- v4.7 ([plan](../plans/v4.9-tell-lerni.md)): Tell Lerni proposes guidance notes (`guidance.py`, up to 10, all goals or one), one-level changes for "too easy" or "too hard", and answer keys with two wrong choices, answered blind on the small model; each is saved only from a tick, and the race writer and the morning plan follow the notes. The educator eval's new cases pass (11 of 11). A ✗'s why moved to v4.9, with the sample it marks. A fresh review's fixes: a key touching something set aside is never proposed, the rating batch follows guidance, a tick sets the level its label showed, a failed save waits to be ticked again, and both system prompts say guidance never overrides their rules.

### 2026-11-12 (words-only race questions; v4.6.2 built)

- v4.6.2 ([plan](../plans/v4.6.2-words-only.md)): music questions came up often and were missed, because they asked about a staff the student can't see (where a note sits, what a note looks like); each miss brought the goal back the next day. The race writer now answers from words alone: no picture or sound the screen doesn't show. The new eval case (`eval_race.py words`) found 7 staff questions on the old prompt; on the new one the facts are given in words and no question asks what a note looks or sounds like. A goal about the staff itself is the educator's to reword. And each goal now takes its own turn, at most 2 from one area a set (before, each area got one turn, so a 2-goal area's goals came up far more often); a simulation showed it's fairer but a small shift, since misses drive most of it.

### 2026-11-12 (questions ahead on disk; v4.6.1 built)

- v4.6.1 ([plan](../plans/v4.6.1-ahead-on-disk.md)): the student's race hung on production after the day's two deploys. Each restart threw away the questions written ahead (memory only), and the live write that replaced them timed out. Held questions and bonuses now go to `ahead/<user>.json` after each write and each race, are loaded at start-up, and are deleted once their day ends (`ahead.py`). Pulled forward from v4.9, with v4.7 rebased after it. Also: one real write was timed at 139 s against a 150 s limit (the code assumed 70 s), so about half timed out; the limit is now 300 s.

### 2026-11-12 (the map picture; v4.6 built)

- v4.6 ([plan](../plans/v4.6-map-general.md)): the MentalMap picture draws only general interests and goals; a kind's links move to its group (`roots`, `picture_view` in `interests.py`), and circles grow with all-time days (radius 9 + 4.5 × √days, at most 40), so a busy interest no longer stops at "strong". Kinds stay in the list. v4.5 merged and deployed the same day.

### 2026-11-11 (bulk ratings; v4.5 built)

- v4.5 ([plan](../plans/v4.5-bulk-labels.md)): `lerni race batch` writes about 8 checked questions per goal on a temporary copy of the data (nothing recorded), for a Google Sheet in the admin's account; `lerni race labels` reads the ratings into the checked bank (`bank.py`). Each write now shows up to 2 good questions and 3 marked wrong (with the problem or notes) for its goals, and a question marked wrong never races. Banked questions don't race yet. A Good row's notes go beside its example; `--goal` writes a batch for one goal. The sheet puts Rating (a dropdown) and Notes right after Goal, and Claude infers the problem from the notes. A test round on a made-up student (34 rated) showed the ratings steering the next write (simpler habitat questions after "too hard") and gaps for later: realistic numbers, plain choices, explaining a term first, and notes that apply to every goal. The admin also chose longer sessions within the Claude plan's limits ([plan](../plans/longer-sessions.md)): a usage meter first, then overnight writing, lighter chat turns, and a local tagger in shadow; and a map picture of general interests only. Question quality from those notes joined v4.5: plain choices, realistic numbers, hard words explained first, no tacked-on sentences, and no history twist (it kept coming out as "Long ago, …"); the new race eval cases (`eval_race.py quality`) failed on the old prompt and pass on the new. Then the admin grouped the upcoming work into fewer PRs: question quality joins v4.5; then the map picture (v4.6), Tell Lerni (v4.7), the usage meter with minimal CI (v4.8), overnight write-ahead with the daily check (v4.9), lighter chat (v4.10), and the local tagger (v4.11).

### 2026-11-11 (review fixes; v4.4 built)

- v4.4 ([plan](../plans/v4.4-review-fixes.md)), from the v4.3 review: the spare fill never races one idea on a goal twice, so a review can't race twice; a restore treats a session version it can't read as 1 instead of stopping halfway; a minus after another sign, or before a letter, stays a sign; due reviews list each idea once; a goal suggestion refused because its notes changed leaves the list at once; the concept file is read once per change; writes use macOS's full flush. From the admin's example (an "odd one out" built from an equation's parts): a planned format that can't make a sensible question becomes "how it works". The car eval case now allows no comparison, since the prompt says at most one. Question fingerprints changed in v4.2 and v4.4 for sums like 6/2 or x^2, so stats group old and new rows of such a question apart. The admin chose a bulk labelling pass in a Google Sheet next (v4.5), before the daily sample (v4.6) and Tell Lerni (v4.7). Tests: 273 passed.

### 2026-11-10 (fixes; v4.3 built)

- v4.3 ([plan](../plans/v4.3-fixes.md)), from the v4.2 review: a review id counts as used only once its question is kept; one sum written two ways is one idea again (− and -, × and *, 6/2 and 6 / 2), and a minus after "(" or "=" stays; a goal's connection counts as its interest's turn, so its third question goes elsewhere; a set compares only a car number two cars in reach list. From the outside reviews: a goal suggestion is refused (and tidied away) once its goal's notes change; a restore keeps today's passwords and sign-ins; a broken points file is moved aside instead of breaking Games, an unreadable points or concept file is never written over, and writes reach the disk before the swap. The v4.2 race eval: 21 of 23 (the car case lacked the set's car number in the eval itself, now fixed; the bonus case missed once). Tests: 270 passed.

### 2026-11-10 (race fixes; v4.2 built)

- v4.2 ([plan](../plans/v4.2-race-fixes.md)): labels and question hashes keep their math ("1/2 + 1/4" and "1/2 − 1/4" are two ideas); repeats are checked within each goal, so an idea from one goal can be a first on another; each review has an id Claude returns, so a reworded review moves its idea; the prompt lost its one example label and asks for a different angle too; a goal takes at most one quantity format a set, a set at most one "record" twist, each goal's questions use different interests, and one car number a set is compared, in turn, counted across both tries. Tests: 263 passed.

### 2026-11-10 (repeats by theme; v4.1, decided)

- An internal review and two outside reviews of v3.30–v4.1 found the repeats are mostly one theme across different ideas, which the 0.91 label check can't catch by design. The causes: formats and a twist that lean towards size and speed, the prompt's one example label, goals and interests falling into step, and three identity bugs (math labels lose their operators, the repeat check pools goals, a reworded review doesn't advance). The outside reviews also found a stale goal suggestion can overwrite newer notes, a restore can revive signed-out sessions, and a broken points file breaks Games; no High findings.
- The admin's calls: fix these without embeddings first (v4.2 race fixes, v4.3 data fixes), then Version 4 (v4.4–v4.5); theme clustering dropped; a learned idea leaves races but stays open for recall; Versions 5 and 6 gated on probe data and bank size, Version 7 its own release after a written safety plan, and minimal CI moved before Version 5 ([v4.1](../plans/v4.1-repeats-by-theme.md)). Version 4 keeps the ✗'d question's record (not only a hash) and the day's sample for 7 days (rule 6).

### 2026-11-10 (Version 4 planned; v4.0)

- The admin's direction: the educator is a continuous improvement partner and auditor, not a gatekeeper. Version 4 ([plan](../plans/v4.0-educator-chat.md)) samples up to 3 race questions a day for ✓ or ✗ (from different goals, the least checked first, and weighted toward ones the student missed), takes broad feedback through Tell Lerni as guidance notes that steer every question after, and turns answer keys into checked questions; races mix in up to 1 a race. Two PRs: v4.1 and v4.2. The sample stays in memory; rule 6 is unchanged. Version 8 now also holds minimal CI (a few key integration tests).

### 2026-11-10 (fewer goal suggestions; v3.45 built)

- The first morning plan made far more goal suggestions than the admin's "up to 5": "running out" (12 ideas in 30 days) fit most goals. v3.45 ([plan](../plans/v3.45-fewer-goal-suggestions.md)): a goal may be widened only at the top level with 12 or more ideas, the most outgrown first (ideas asked again after they were right), and at most one goal suggestion waits; the first morning call after the deploy tidies the rest. The admin moved away from home to Version 8, after Version 7, aiming to build Versions 4–7 this week.

### 2026-11-10 (the morning plan; v3.44 built)

- v3.44 ([plan](../plans/v3.44-morning-plan.md)): each morning at 5:00, and at start-up once a day, one small-model call for each supervised student suggests up to 5 connections to try (an interest, a goal, and the hook between them), a goal suggestion for a goal running out of things to ask, and goal steps for narrow goals. The educator ticks them under the renamed Tell Lerni box: Use ticked steers races and Chat (never a bridge by itself) or widens a goal's notes; Not these sets them aside; and the Tell Lerni box's agent can note what the educator thinks of them for the next morning. The admin consolidated the former v3.46 idea lists into it. Kept as labels in `suggestions/` (rule 6 updated).
- The eval passed 3 of 3 in one 10 s call on a made-up map. On a throwaway server, ticking a connection and a goal suggestion put the connection in use and changed the goal's notes under the educator's name; the browser couldn't shrink to phone width, so the admin confirms on the phone.
- A fresh review found four important gaps, fixed with a regression test: steps over 40 characters never counted as tried (now capped and compared at a race label's length), sets written ahead all got the same first steps (held ones now count), a used goal suggestion came back the next morning (now it waits 14 days), and unticked suggestions never expired, even after their interest was set aside (now tidied each morning, and gone after 14 days). Smaller fixes: the notes change before a suggestion is marked used, a stale tick says so, the list redraws only when notes changed, and a failed morning never skips the races written next.

### 2026-11-10 (every interest, new bridges; v3.43 built)

- v3.43 ([plan](../plans/v3.43-every-interest.md)): the server deals each question a goal and an interest to set it in: every interest group takes turns (a general interest and its kinds count as one), the least used in the last 30 days first, preferring one not yet bridged to that goal (a bridge counts as 3 uses, so every interest still gets turns); Claude may use a second choice when the first would be forced. Each goal's line lists the interests already bridged to it. The setting a question used goes in the results log, the concept ledger, and `lerni stats` (interest names only). The old 40-label list is gone.
- A real write on made-up data: 15 written, 10 kept, set in all 6 interests, and the interest already bridged to a goal never framed that goal's questions; 63 s.
- Docs drift since v3.41 fixed (the morning write-ahead, one box back, each goal's ideas lately); the admin moved proposals from races ahead of away from home.
- A fresh review found two important gaps, fixed with a regression test: sets written ahead all started from the same "least used" counts (held questions now count), and goals with ideas due were dealt last (now first). Smaller fixes: a set-aside never recorded as a setting, a second choice within a single group, "bridged from" explained to Claude, and the eval compares counts, not positions.

### 2026-11-10 (fresher races; v3.42 built)

- The admin kept hearing the same few questions. The results log, read on the home server and never copied, showed why: one near miss sent a strong goal back to "due tomorrow", so the same goals led every set; Claude was told only the last 40 ideas, about 2 to 3 days' worth; car comparisons were asked of every number goal; and the prompt never changed. Temperature can't be raised: current models reject it.
- v3.42 ([plan](../plans/v3.42-fresher-races.md)): one miss moves a goal back one box; each goal remembers its own ideas for 30 days; the server rolls a format (8 kinds) and a twist for each question; at most one car comparison a set; Claude writes 15 and the 10 most different race; and, the admin's addition, a few races are written ahead at start-up and each morning at 5:00, in memory only, so the student doesn't wait. Sameness numbers go to the server log and a Variety line in `lerni stats`.
- Real checks on made-up data: 15 questions took 72 s to write (main's prompt: 6 in 25 s), so the writer's limit went from 60 s to 150 s; end to end, a write took 87 s and kept 10 in 7 formats. The meaning model embeds 230 labels in about 5 s. The "would you rather" twist read awkwardly and was dropped.
- Two bugs found while building, each with a regression test: one miss sent a strong goal back to daily, and a race tapped during the write-ahead waited for all of it. A fresh review found three more, fixed with tests: the pick could leave out the goal with the longest history (each goal now gets a turn first), a race gave up at 90 s on a write taking about 87 s (now 180 s, and unpicked good questions stand in for any the blind check doubts), and one error stopped the 5:00 thread for good. Smaller findings are on the to-do list.

### 2026-11-09 (a failed Claude call says why; v3.41 built)

- After v3.40 shipped, races said "The track needs a minute" and the log was empty. The cause was Claude Code's sign-in on the home server, which had expired, so every Claude feature failed silently. The admin signed in again, and a real question write then made 10 questions.
- v3.41 ([plan](../plans/v3.41-claude-signin.md)): a failed Claude call logs its kind ("sign-in expired", or the error's kind such as "TimeoutError"), never its text, and after an expired sign-in educators see "Claude needs the admin to sign in again" until a call works. Students' messages are unchanged.
- A fresh review: "log in" matched ordinary words (dropped; Claude's own 401 now counts too), a timeout logged as CancelledError (now its own kind), and one upload failure wasn't logged. All fixed.

### 2026-11-09 (race checks by meaning; v3.40 built)

- v3.40 ([plan](../plans/v3.40-embeddings.md)): race questions that reword a recent idea (0.91) or touch a set-aside topic in other words (0.55, and closer than their own goal) are dropped while they're written, through `llama-embedding` and Qwen3-Embedding-0.6B. A set-aside interest close to a goal or an area with goals no longer blocks that goal's questions; Chat still steers away from it. Without the embedder, everything is word-only as before.
- Checked with the real model on throwaway data: a rewording and a rifle question (guns set aside) were dropped, a math question raced (Math has goals), Claude was told only "guns", and the write took 3.0 s for two calls.
- A fresh review: goals win also let a probe on a set-aside topic race and then open Chat on it (now probes and the finish's topics use the map itself); a vector of the wrong length crashed a write instead of falling back; a failed skip check kept an old skip; one drop could count twice in the log. All fixed.

### 2026-11-09 (local embeddings designed; v3.39)

- v3.39 ([plan](../plans/v3.39-spec10.md), [spec 10](../plans/specs/10-local-embeddings.md)): a bake-off of six local models on about 100 made-up labelled pairs (mostly English, some Spanish). The two larger models (EmbeddingGemma, Qwen3) led; between them the gap was within noise. multilingual-e5's file wouldn't load in llama.cpp.
- The admin's decisions: v3.40 builds set-aside by meaning and repeats by meaning; the model is Qwen3-Embedding-0.6B; and goals win: a set-aside name close to a goal or an area is skipped by race checks.
- A private check on real labels (printed only, never saved) changed the design: the made-up pairs' cut-offs would have dropped most of one area's race questions, because a set-aside interest named a subject that has goals, and would have called many new angles repeats. So goals win, a set-aside match must also be closer than its own goal, and the repeat cut-off (0.91) comes from real labels.
- A fresh review: due ideas weren't protected from a drop by meaning, "one call per set" couldn't be built as written (the word re-checks run under the race lock, and a write can take two tries), and goals-win didn't reach the later word re-checks. Spec 10 now runs the meaning checks only in the question write (at most three calls), passes due ideas and the skipped names through, and says repeats by meaning catch close rewordings, not full paraphrases. The bootstrap is now in the script.
- v3.38 deployed: production shows v3.38, and `lerni stats` made the copy in production's data folder.

### 2026-11-03 (data you can query; v3.38 built)

- v3.38 ([plan](../plans/v3.38-stats.md)): `lerni stats` rebuilds `stats.sqlite`, a read-only copy of labels and numbers, then prints every student, one student's report, or any query's rows (`--sql`, refused if it writes). Percentages show their count and a Wilson 95% range; probes and bonus answers stay out of them. The nightly backup rebuilds the copy and leaves it out of its copies.
- Checked on a throwaway copy of last night's data: the line counts matched the results file exactly (answers, bonus answers, and finishes add up to every line), and the right answers matched a separate count of the file.
- A fresh review: the admin reference's sample query counted bonus answers as wrong (fixed); hand-edited values could crash a rebuild (now skipped and counted); a query never showed the skipped count (now on stderr). Privacy, source files, the numbers, and read-only queries came back clean. Kept: a killed rebuild leaves a private temporary file that backups skip.

### 2026-11-03 (areas set automatically; v3.37 built)

- v3.37 ([plan](../plans/v3.37-auto-areas.md)): Lerni sorts any goal with no area into one by itself, after every map save and once at start: one small-model call, the map's own areas first, a new short one only when none fits, saved as one `lerni` change that `lerni map undo` reverses. An open goal's Area and Move put it in another. Reverses v3.28's "an area is set only by a person's tap"; goals stay rule 5.
- Eval: 3 of 3 (school subjects into the starters, two related goals sharing one new area, a map's own area reused).
- Checked on a throwaway server at phone size: the start-up sweep sorted five goals; Move put one in a new typed area; a goal added on My MentalMap was under Math 2 s after the save. Found on the way: an open item's Name field (and the new Area field) was drawn disabled, so Rename did nothing, in production too; both are now marked editable.
- A fresh review: an undone sort was sorted again on the next save, and a typed "Other" made a second Other heading (now Other is a choice Lerni leaves, one heading); one failed or resting call kept goals unsorted until a restart (now asked again after 10 minutes); a sort counted as a person's edit and dropped a tagger update in flight; one unreadable map could stop the start-up sweep. Kept: saves wait for the sort (about 2 s).

### 2026-11-03 (probes; v3.36 built)

- The admin's decisions: areas should be set automatically, with a person able to undo or reassign (v3.37), and the data should be queryable (v3.38); embeddings move to v3.39–v3.40. The student's older goals, added before areas, were sorted into areas as one journaled admin change.
- v3.36 ([plan](../plans/v3.36-probes.md)): about once a race, question 2 or 3 tries a nearby idea not on the map (beside a loved interest, or a goal explained lately); it counts for the place, never for a goal's level, review, or boxes. At the finish, up to two topics under "Want to find out more?" open Chat with a fixed opener, no Claude call. The results log keeps `probe` and `probe_tap` as labels for Version 5. Question 4 stays the bonus's, so the spec's "2, 3, or 4" became "2 or 3".
- Checked on a throwaway server at phone size: question 3 probed earthquakes beside volcanoes; the finish offered 🔭 earthquakes, and a tap opened Chat with the opener; the answer earned ⭐ +3 (the tagger judged it right) but didn't add earthquakes to the map (answering one question isn't saying they love it); the next race offered only its own probe, since earthquakes was tapped; Race again hid the topics at once. The labels were made bigger after the first look. No question text on disk outside the logs.
- Question writes, timed on the test map: 24 and 28 s on v3.35, 28 and 33 s with probes (the limit is 60 s). One earlier write timed out, which made a race wait about 100 s; not caused by probes. `eval_race`: both probe cases passed; two older checks counted probes as goal questions (fixed in the eval), and one level-1 set kept 3 (10 of 10 when run again).
- A fresh review: a map with nothing nearby still raced probes Claude sent (now dropped); probes held between races could pile up (now at most 2 a set and 2 held); a rejected probe could race as a plain question (now dropped); one topic could be held twice; a tap while Chat was answering was logged as chosen but showed nothing (now kept only when Chat takes the opener). Declined: a set of mostly probes can need a second write; the cap keeps that rare. Tests: 226 passed.

### 2026-11-01 (the new order; v3.35)

- The admin's decisions (2026-10-30, [plan](../plans/v3.35-new-order.md)): probes, embeddings, remembering, and suggested goals matter most. Probes come next (v3.36), then local embeddings (v3.37–v3.38). Versions are renumbered to follow shipping order: 4 the educator's Chat, 5 suggested goals, 6 remembering, 7 without an educator present. The fact-card library is dropped: the educator gives goals and right answers through Chat and marks Claude's race questions right or wrong, like a labeler, and what's checked is the checked bank, the one exception to rule 6 (questions and answers an educator approved or wrote; never a student's words). One Chat is split: goal proposals and notes about any student go to Version 4 and 5, feedback and an independent student's own proposals in Chat to Later. Docs only.

### 2026-10-30 (backups you can restore; v3.34 built)

- v3.34 ([plan](../plans/v3.34-restore.md)): the nightly copies leave out `secret.key` and `https-key.pem`; the server and the backup commands make the data folder and the copies private (folders 0700, files 0600); each map is copied with its journal under the map's lock; undo refuses a change when the map was replaced since; `lerni backup restore` lists the copies, or puts a whole one back (the admin's choice: the whole folder, never one student), stopping and restarting its server, keeping today's keys and the replaced folder. `lerni backup run` takes `--data`.
- Rehearsed on development's data: 90 map changes while `lerni backup run` copied in another process; the copy caught change 70, with its map and journal agreeing. Restoring it restarted development, kept `secret.key`, and the map and journal still agreed.
- Review fixes: a copy `--to` a drive made the whole drive private (now only Lerni's copies); a restore whose server wouldn't start again said it had failed, hiding the kept folder (now it says it restored and names it); a server that won't stop or start says so and what to run; a mistyped `--data` is refused instead of making a new folder. Tests: 223 passed.

### 2026-10-29 (stable ids; v3.33 built)

- From the v3.7–v3.29 reviews: a race question now finds its goal once, when it's written, and keeps its id, so a goal renamed before the answer keeps its results, level, and boxes; the concept ledger keys each idea by goal id and label, so the same label under two goals is two ideas (old entries are adopted the next time they're asked); questions written ahead are dropped when their goal's notes change; a broken concepts file is moved aside (`<username>.broken-<time>.json`) instead of being overwritten; each results line records the goal's level and the idea's attempt, and names the goal as it's called today. Checked on a throwaway server: two races with a rename between them kept one goal id in every line, with `level` and `attempt`; the ledger moved to schema 4 and the level up on that id. The check found results lines still naming the goal as written, so the educator's week would show an old name; fixed with a test. A fresh review: an old review under a goal later merged or renamed was never adopted and came back every race (now old entries take their goal's id from its name or alias first); the question the bonus replaces was counted as asked, so it came back as attempt 2 (now it isn't counted); a broken file read by two at once, or one that can't be read, no longer stops a race. Tests: 218 passed.

### 2026-10-29 (a friendlier race; v3.32 built)

- From the admin watching the student race: each question is now read by itself when it appears, with sound on (a tap reads it again); one 🔊 / 🔇 switch in the top bar covers race sounds, reading, and Chat's spoken answers; an honest bonus try earns 5 ⭐ instead of 2, the grader is told to be generous (a key idea said loosely or half right counts, and the higher tier when unsure), and each answer's sound comes from the server, so a bonus never sputters (zoom for nailed, a roar for partly, a short soft roar for a try); a wrong answer opens with one of six phrases, never the same twice in a race, the same on screen and aloud. `eval_bonus`: 8 of 8 passed, with two new cases (a loose answer is partly, an honest try at least tried); the old prompt graded those two the same, so the points and the sound are what change for the student. Checked on a throwaway server at phone size: questions 1–4 (the bonus too) read themselves, after Next as well; two misses opened "Nice guess!" and "Not quite!"; a wrong answer sputtered, a right one roared, a bonus try played the soft roar with ⭐ +5; Sound off in the top bar read nothing and showed 🔇, on the race and Chat screens alike. A fresh review: a question read by itself no longer plays while the student holds to talk, and turning Sound on (from any screen) never starts an old reading; checked again on the throwaway server. Tests: 212 passed.

### 2026-10-28 (safe and separate; v3.31 built)

- From two outside reviews of v3.7–v3.29: a bonus answer that couldn't be graded now goes to the logs for the admin, and a `care` grade counts however it's marked; each grade checks its own student's set-asides (one shared map is gone); set-asides catch every English plural (wolves, puppies, knives, children); one fence keeps student text inside its tags for the grader, the tagger, and Upload; Chat pays ⭐ only after Lerni asked something; the race's buttons recover from any error. The admin's decisions: the bonus comes by a 1-in-4 draw only, never for being last; a question the blind check doubts never races (too few after two tries: not ready, not counted); Delete for good says the change history and nightly copies still have it. Docs: logs kept a year, the Suggest box in place of the MentalMaps chat, a race flow in the architecture. A fresh review: a worrying or unread answer is now logged before anything else can fail; caves and cafe stay apart; the fence catches tags with anything inside, and the tagger's two fences can't fake each other. Tests: 210 passed.

### 2026-10-27 (a focused race; v3.30 built)

- On the race screen, the garage under the track pulled attention away, and the right answer after a wrong one was small and easy to miss. Now the race keeps the screen: the track takes at most a third of its height, and My cars and the Showroom come back only after the finish. The question is bigger (22 px), the right answer and why 20 px. With sound on, a wrong answer's right answer is said by itself ("Not this time. It's 5. …"), on the last question too, and Next waits until it's said (20 seconds at most). The 🔊 button and the Read aloud switch are gone: a tap on the card reads it, and one "🔊 Sound: on/off" switch turns off every sound. Checked on a throwaway server at phone size: the garage hid within 0.3 s of Race again and came back at the finish; a wrong answer's why came back in about 1.5 s, Next was held while it played (about 4 s) and freed when it ended; with Sound off, nothing was said and Next wasn't held; a wrong last answer's why was said once, and a tap on the end note said it again. The iPad's own playback rules are the admin's check. Tests: 206 passed.
- Two outside reviews of v3.7–v3.29. Confirmed and planned as v3.31–v3.33: a bonus answer lost when grading fails, one map shared by every grade, plurals like wolves past set-asides, a breakable answer fence, goals tracked by name, questions ahead of a notes change, a broken file overwritten, backups that copy `secret.key` and can't be restored; already fixed in v3.30: a reading after Sound off. A student's race results came out of the public docs. Decisions (the admin): the fixes come before one Chat; a doubted set races only its agreed questions; the bonus comes by chance, never for being last; Delete for good says what it keeps.

### 2026-10-26 (read-aloud questions; v3.29 built)

- A race question can now be heard: 🔊 beside it reads the question and its three choices with the server's voice (`say`, about 3 seconds the first time, then from memory), and "📖 Read aloud: on/off" beside 🔇, remembered on the device, reads each new question by itself; a tap that moves on stops a reading. No Claude calls, and nothing is saved. Checked on a throwaway server at phone size: a clip reached the player, a second tap came from memory in 0.15 s, the switch read the question showing, the next question read itself after an answer and Next, and after a restart the switch came back on and read question 1. The iPad's own playback rules are the admin's check. Tests: 204 passed.

### 2026-10-24 (goal spacing and subject areas; v3.28 built)

- Claude chose which goals each set of race questions covered and favoured a few (one goal got 15 questions in a week while 5 got none). Now each goal has a box (1, 3, 7, or 14 days, by how its last race went; never raced is due now), and each set goes to about 5 goals, due first, mixed across subject areas. Each goal has one area, which Lerni proposes and a person's tick sets; "sort the goals into areas" proposes one for every goal. The card became "Goal progress this week", grouped by area, and goals list under area headings. On the real map (read only), the next set would go to the four goals never raced, then one raced once. In the screen check Lerni sorted 9 goals but proposed only 8, reading its cap of 8 as covering areas; the rule now says areas don't count, and the educator eval gained that case and a new goal's area (6 of 6). Tests: 203 passed.

### 2026-10-24 (the race starts fast; v3.27 built)

- The student waited over a minute after tapping Race!, with "processing" on every garage car. Measured on the real map: one set of questions takes 60 seconds to write (the blind check 3 more); held questions lived in memory and were dropped at midnight, so the first race after a restart or on a new day waited. Now unused questions last past midnight (checked against the map at the start), the next race's are written at sign-in and at server start, and the wait says why. Gradio 6 still showed "processing" on HTML and Markdown with `show_progress="hidden"` on a chained step; pointing it at the hidden Race button (`show_progress_on`) shows none. The student's box now reads "Suggest or change a goal". The admin's decisions: goal spacing and areas become v3.28, read-aloud questions v3.29 (a 🔊 button and an auto switch), One Chat v3.30, probes v3.31. Checked on a throwaway server right after a restart: the note showed with nothing processing, the race waited for the startup write instead of starting a second, and the next race started in 0.1 s. Tests: 199 passed.

### 2026-10-24 (the student's page, tidied; v3.26 built)

- The admin found the top of the student's page distracting (a dense line of ⭐, every car, and each goal's score this week). Now, top to bottom: Suggest a new goal (the box and Lerni's latest reply with its suggestions), Racing this week (a bar per goal, then ⭐ and the car they drive as chips), Goals and Interests folded, and the picture last. The conversation and the hand-add form left this page: every goal starts as free text in the box, and planning by conversation moves to the regular Chat in v3.27 (the admin's decision); probes move to v3.28. Checked at phone size, light and dark, on a throwaway server right after a restart: a suggestion added in one tap, a picture tap opened its item, and My MentalMap kept its add form. Tests: 198 passed.

### 2026-10-23 (the educator's page; v3.25 built)

- An educator with one supervised student sees them by name in the menu and opens on their page at sign-in; the picker is hidden. The page leads with a Suggest a goal box; Lerni's additions arrive ticked under one "Add N to the map" button; the map follows, the lists are folded (and stay as left), and the conversation sits at the bottom. Students and My account became one Settings section.
- In the screen check a short idea ("Spanish numbers 11 to 20") got a question back instead of a goal, so the educator agent now proposes a named goal at once and states any choice it made in the notes; the educator eval gains that case (4 of 4). Checked at phone size on a throwaway server right after a restart: sign-in opened the student's page, a suggestion came ticked and was added in one tap, the lists folded, Settings showed Students, and My MentalMap drew alongside. Tests: 198 passed.

### 2026-10-23 (the educator's page; the plan)

- Suggesting one goal took picking the student, scrolling past the picture and about 37 list rows to the chat at the bottom, typing while the iPhone keyboard moved the page, and ticking each suggestion. The admin's decisions: a Suggest a goal box at the top of the student's page, suggestions ticked already, and one Settings section for Students and My account, with the screens shaped around the one supervised student; as v3.25, before probes (now v3.26).

### 2026-10-23 (the bonus round; v3.24 built)

- Each set of questions brings up to 2 explain-it bonus questions with 2 or 3 key ideas; question 4 becomes one when the student is last after question 3, or by a 1-in-4 draw at the start. The student types or uses Hold to talk; one small call grades it against the key ideas: nailed 15 ⭐ (moves like a right answer and slows both rivals again; marks the goal explained), partly 7 (moves like a right answer; the idea comes back for review), a real try 2, and none 0 (blank or emojis, no call, never called wrong). Worry comes first (Chat's caring words), a failed call counts as a try, and the answer stays in memory only. Started before the 2026-11-03 check (the admin's call); bonus answers never move levels.
- A bug caught while building: Skip and the speech preview were wired with lambdas, which Gradio can't hand the signed-in request to. Checked at phone size on a throwaway server: a bonus came up, a typed answer was graded nailed ("Great job! … ⭐ +15"), the race finished, and the answer was in no file. Grading eval 5 of 5; the race eval gains a bonus case.
- Review fixes: a wrong third answer's why now shows before the bonus (it jumped straight to it); a worrying answer gets Chat's caring words and no points, goes to the conversation log like a Chat message, and flags `care` in the results; a grade that lands after the race ended no longer counts; the answer is fenced off in the grading prompt (an answer asking to be graded nailed got none); a spoken answer is checked for who's signed in first; the preview clears; Enter sends; a second tap while grading changes nothing. Tests: 196 passed.

### 2026-10-22 (Chat's goals take turns; v3.23 built)

- Chat still shows Claude the 8 least-covered goals, but goals tied on coverage now take turns by day (a fingerprint of the date and the goal: the same all day, reshuffled daily). Over 30 simulated days each of 15 tied goals was in view 13 to 20 days. On the supervised student's map (read-only), every zero-coverage goal gets 6 to 9 Chat days in 14, and five of the goals added on 2026-10-22 are in view today. Tests: 193 passed.

### 2026-10-22 (Chat's goals; the plan)

- With 20 goals on the supervised student's map, Chat showed Claude only 8 (the least covered), and 15 goals tied at zero coverage, so the 8 oldest won every time and 7 of the 8 goals just added never reached Chat. The admin's decision: rotate tied goals day by day, as v3.23; the bonus round moves to v3.24 (it waits for the 2026-11-03 check anyway) and probes to v3.25.

### 2026-10-22 (missed ideas come back; v3.22 built)

- A missed idea is due again the next day, then after 3 and 7 days with each right answer, and retired after three right in a row (labels and dates in the concept file). Up to 4 due ideas a set go to Claude, exempt from the 14-day idea rule but not the near-same-words rule; a question labelled close to a due idea takes its label, so its answer moves the schedule. The Practice line counts "Thirds" and "thirds" as one.
- The eval found a v3.14 bug: a right key written as a mixed number ("3 and a half", "3 1/2", "3½") was read as 3, so the server dropped correct questions like half of 7 laps, and that kind of idea could never come back. Fixed; anything it can't read for sure skips the sum check (the blind check still runs). After it: "7 laps, half is how many?" (3 and a half) came back in new words.
- Review fixes: a review moves only once its date has come (two questions on one idea in a day no longer step it twice), a due idea already held isn't asked again, a question takes a due idea's label only when just the plurals differ ("dividing by 3" never moves "dividing by 2"), one question per idea; odd stored dates or steps read as none; "3 ½" reads as 3.5. Tests: 192 passed.

### 2026-10-22 (Next after a wrong answer; v3.21 built)

- After a wrong answer mid-race, the card keeps that question with the right answer and its why, and the choices wait for **Next**; right answers move straight on, and a wrong last answer shows the finish. Checked at phone size on a throwaway server (a race through wrong and right answers to the finish). Tests: 190 passed.
- Rule 5 reworded (the admin's call): people decide goals; agents may propose them (Upload, the MentalMaps chat, later suggestions), and a proposal stays a proposal until a person accepts it. ARCHITECTURE's boundary says the same. Nothing about who may accept changed.

### 2026-10-22 (the order of what's next)

- The admin's reordering: Next after a wrong answer comes first (v3.21, small and seen every race), then missed ideas (v3.22, which Version 4's recall builds on), the bonus round (v3.23, after the 2026-11-03 check of right answers per goal), and probes (v3.24); then Version 4's plan (v4.1), with local embeddings after it (v4.2–v4.3), since nothing in the race needs them and the journal makes them safe whenever they come.

### 2026-10-21 (a map journal and nightly backups; v3.20 built)

- Every map change is journaled in `maps/<user>.events.jsonl` (who made it: the tagger, a person, Upload, the MentalMaps chat, or the admin; the items before and after; a baseline first), so `lerni map undo USER N` reverses one change (a bad merge comes back with its history; a later change to the same items makes it refuse) and `lerni map rebuild` checks or rewinds a map. A per-map lock lets the commands run while the server does.
- `lerni backup` copies the data folder nightly at 03:00 (a LaunchAgent), keeping 30; copies made by hand are never touched. Tried on a throwaway folder: log, undo of a merge, a refused second undo, an exact rebuild, and a copy.
- Review fixes: undo keeps what only grew since (so a merge can be undone days later) and refuses a result that breaks the map's rules; maps are saved as a load would tidy them, so the journal never drifts; a change made outside the journal starts a new baseline; rewinds never reuse an id; order lists only when the order moved; the newest line is read from the end; backups go per data folder (`backups/student/`). An older bug fixed: a name a person split off with Not the same was dropped when its near-name was removed. Delete for good still leaves history in the journal (the admin's call; a to-do before other families). Tests: 188 passed.

### 2026-10-20 (race questions from the garage; v3.19 built)

- About 1 race question in 5 compares two of the student's cars by a listed number (0–60, horsepower, price) to practice a goal; only cars they own or can afford reach Claude, at most 4, so a locked car's facts stay hidden.
- The eval caught a first rule that let Claude add facts (a V8's "left side" cylinders, keyed wrong) and not compare at all; the rule now says to compare two cars by a listed number and add nothing. After it: "Does the M4 (523 hp) have more than half the P1's power (903 hp)?" and "about what fraction of the M4's 0–60 is the P1's?" Race eval 13 of 13 before the change; the garage case rerun alone after it. Tests: 185 passed.

### 2026-10-20 (pitched right; v3.18 built)

- Each goal has a level from 1 to 5 (from 3, never shown), kept in the concept file by goal id: after every 5 answers on a goal, 4 or 5 right is one harder and 2 or fewer one easier, aiming for 50–75% right. Claude hears each goal's level and what the levels mean; questions written ahead keep their old level.
- The race eval passed 10 of 10, with a new case: the same goal at level 1 (one step: "2 equal pieces, each is what fraction?") and at level 5 (working back, fractions of fractions, near-miss choices).
- A race test that could fail now and then (its fake check's fixed letter sometimes matched a shuffled answer) no longer can. Tests: 184 passed.
- The McLaren P1 joins the private garage (460 ⭐, cut out of the admin's picture), loaded at this deploy.
- The admin's idea, taken as soon as possible: race questions comparing the garage cars' specs, as bridges to science and engineering, become v3.19; the map journal and backups move to v3.20 (still before embeddings).

### 2026-10-20 (practice on the map; v3.17 built)

- A goal's details on both MentalMap screens show a Practice line (last raced, this week's right out of asked, up to 3 ideas missed in 14 days and not answered right since), read from the results log each time, never stored.
- Links keep every day they came up (old links count their one day), so related items and bridges show a strength, and a bridge says how it held ("held 4 days · bounced once"); a group lists its kinds' bridges. A race test that could fail under load (the write-ahead's second call) no longer can.
- Checked at phone size as an educator on MentalMaps right after a restart, on a throwaway server. Tests: 183 passed.
- The admin's decision: a map journal and nightly backups come next, as v3.18, ahead of difficulty, so a wrong merge or clustering can be undone and rebuilt from the source before embeddings arrive; the later versions move up one number.
- Later the same day, the admin swapped the two: pitched right is v3.18, and the map journal and backups v3.19 (still before embeddings).

### 2026-10-20 (the race looks and sounds better; v3.16 built)

- Rivals are real cars: the next Showroom car and an owned slower one (or Zippy and Bolt), paced from the student's own car, so 4 or 5 right wins and 3 is 2nd at every boost; "slowed down" names only a rival ahead, or "Both". The track uses the full width with small name labels, and every car has a thin edge, so the white car shows.
- Sounds: the admin's Pixabay clips in the data folder (never committed), served only when signed in; the Race! tap unlocks them, and 🔇 is remembered per device. The MentalMap picture's names follow the theme, so they read in dark mode.
- Checked at phone size on a throwaway server: a race to 1st with 4 right, the sputter, roar, and finish in order and nothing while muted, no console errors; the map in dark mode; both MentalMap lists right after a restart. Tests: 182 passed.

### 2026-10-20 (spec 09 part 2: harder races, practice on the map, and probes; v3.15)

- [Spec 09b](../plans/specs/09b-harder-races.md) designs v3.16–v3.21: garage rivals and sounds, a Practice line and link days on the map, a level per goal, a review schedule, the bonus round, and probes.
- The admin's decisions: rivals are paced from the student's own car, so a win always takes 4 or 5 right (checked at every boost from ×1.0 to ×1.4); a good bonus explanation moves the car, as a way back from last. Race sounds are the admin's Pixabay clips, kept on the home server, not in the repo (Pixabay's licence doesn't allow sharing the files).

### 2026-10-20 (right answers and a results log; v3.14 built)

- A race question never teaches a wrong answer: the server works out Claude's sums itself (an `ast` walk, never `eval`) and drops a question whose keyed number differs, and a blind second call answers each set without the key, dropping any disagreement (one more small call per set; a failed check lets the set race). Each answer and finish is logged for good as labels and numbers (`results/`), and MentalMaps shows this week per goal. A review found the check could refuse races by itself (it numbered choices from 0), a loosely written sum dropped good questions, and two calls in a row could outlast the race's wait; now the choices are lettered, the check writes a few words of working first (Haiku then answered the planted wrong keys right 3 times of 3, about 3 s each), a check disagreeing with most of a set is ignored, and the check has its own 20-second limit. Race eval: 8 of 8. Tests: 181 passed.

### 2026-10-20 (voice that fails says so; v3.13 built)

- A transcript that ends mid-letter no longer crashes the clip (whisper's output read leniently; seen in production 2026-10-13); `say` writing silence is refused, so the sentence shows as text, and startup checks `say` once and prints why voice is off; letting go before the microphone is granted releases it; a clip sends itself at 29.5 seconds instead of losing the end; a microphone that fails switches to Type with "No microphone: type here" (checked in a phone-size browser with a refused and a slow microphone). Whisper runs as fast under the LaunchAgent as in Terminal (about 0.75 s for a 6-second clip), so `ProcessType` stays as it is. A review caught a transcript of only unreadable letters reaching Claude, a second press during the microphone prompt leaving one on, every startup failure blamed on SSH, and one silent sentence muting the rest of an answer; all fixed (the browser ones checked with simulated microphones). Voice eval: 3 of 3. Tests: 178 passed.

### 2026-10-20 (one item with many names; v3.12 built)

- A map item keeps every name the student used for it: spellings differing only in case, plurals, spaces, or punctuation join on their own ("race cars", "racecars"), and the tagger's new `same_as` joins the very same thing (T-Rex, Tyrannosaurus), merging two items' days, mentions, and links (a goal is kept over an interest; two goals never merge). Each item's details show Also called, with Not the same to split a name off for good; setting an item aside covers all its names. Checked at phone size on both MentalMap lists. Tagger eval: 9 of 9, including T-Rex joining Tyrannosaurus and lava staying apart from volcano. A review caught a set-aside bypass ("racecars" set aside let "race car" back), a split name returning through a merge, and a goal landing in groups after a merge; all fixed with a test. The startup line says Chat. Tests: 175 passed.

### 2026-10-20 (services that say when they fail; v3.11 built)

- `lerni service install` passes every `LERNI_*` setting (the voice, the models) to the server but never the shell's data folder; it refuses either server on the other's data (through symlinks and letter case) or port, and warns if `claude` or `whisper-cli` can't be found or production's checkout isn't on `main`. Install says which settings it saved or dropped and keeps the last log; install and restart wait up to 75 seconds for an answer and show the log's end if none comes; a failing start retries every 30 seconds; logs rotate at 5 MB; stop, status, and restart after stop say plainly what happened (checked on development). Next: v3.12, one item with many names. Tests: 172 passed.

### 2026-10-19 (map fixes and long-term memory; v3.10 built)

- Map fixes: an old set-aside beside a near-name interest stays (the interest goes); a race rechecks the map after Claude writes its questions and refuses before it's counted; plurals are real ("es" only after s, x, z, ch, sh; "news" isn't a plural); the map block leaves out whole lines. A review caught the plural rule dropping volcano/volcanoes and kiwi/kiwis, and a new interest resting again in the same exchange; both fixed with tests.
- Long-term memory (the admin's decision): logs are kept a year while the family hosts Lerni; a full map rests its least-seen interest with its days instead of deleting it, and it comes back when it comes up again ("Older interests" on both MentalMap lists; the newest 200 are kept); every race idea is kept for good with times asked and right. Tests: 170 passed.

### 2026-10-19 (no repeated questions; v3.9 built)

- Race questions stop repeating: each carries a concept label; a player's recent concepts (labels only, 14 days) are kept in `concepts/` and sent to Claude, and the server drops a question on a recent idea or with nearly the same words; good questions from both tries count. If Claude can only repeat, the race goes on with repeats rather than not at all. The eval's second set, told what was asked, reused none of the ideas. Tests: 164 passed.

### 2026-10-19 (the plan after an ML review)

- Two outside reviews of v3.4–v3.6 and of where ML fits. Confirmed and planned: a set-aside lifted on load beside a near-name interest, questions not rechecked after a race start writes them, "es" plurals merging unrelated words, the map block cut mid-line, services that don't say when they fail or pass settings on, and unchecked answer keys.
- Decisions (the admin): car facts stay hidden until a car is affordable; local embeddings come in Version 3, flagging and shortlisting only; a numbers-only results log ships with the answer-key checks; fact cards open Version 4. Declined: hosted embedders, a vector database, and retrieval over conversations (rule 6).
- Production so far: the races were too easy and questions repeated. Decisions (the admin): no repeated questions first, then garage rivals and sounds, difficulty for 50–75% right, missed ideas back on a schedule (labels only), and an explain-it bonus round with partial credit; practice shown on goals and link strength (v3.16), and race probes of nearby ideas that feed Version 5's suggested goals (v3.20).

### 2026-10-19 (points in Chat; v3.7 built)

- v3.7: a real answer to Lerni's question in the conversation earns ⭐ (3 for right, 1 for a real try in their own words), judged by the tagger, once per exchange, at most 30 a day, never for a skipped topic, a stopped answer, or after New conversation. Ask is now Chat (the supervised screen's menu item too). Tapping ⭐ in the header explains the two ways to earn, and the total shows "+3" a few seconds after a good answer. Lerni may invite answers for ⭐ but never counts them. Checked on a throwaway server: a right answer showed "⭐ 183 +3"; "🤷😂" earned nothing. Only players earn (supervised students and educators), and only the supervised voice mentions ⭐. Tagger evals: 7 of 7 (two new: a right answer, and emojis). Tests: 162 passed.

### 2026-10-19 (production keeps running on its own; v3.6 built)

- v3.6: `lerni service` runs the student app as macOS LaunchAgents, after production went down on 2026-10-18 with a Claude app restart (it ran in the app's Terminal panel). Each server starts at login, restarts within 10 seconds of a crash, and runs from its own checkout with the same settings as before; output goes to `~/Library/Logs/lerni/`. Checked first that `say` works from a LaunchAgent; then development moved over: Claude and voice on, back by itself after a forced crash, answering 2 seconds after a restart. Production moves after the merge. Tests: 160 passed.

### 2026-10-14 (the garage up front; v3.5 built)

- v3.5: the garage up front, after the admin found it too hidden and its numbers too complicated. Games opens on the car they drive, big, with the next car to save for and how many races away; My cars and the Showroom sit open below as tiles. Speed is ⚡ to ⚡⚡⚡⚡⚡ (no decimals on screen); a price reads in dollars and family cars; a car out of reach shows only its picture, name, and price; the technical facts sit under Car facts. A fast car now reaches the finish only on the fifth answer, and a race keeps the car it started in. Checked at phone and iPad size, light and dark, on a throwaway server. Tests: 157 passed.

### 2026-10-14 (map and race fixes; v3.4 built)

- v3.4: fixes from two outside reviews, before the garage redesign. One name rule for the whole map (a set-aside "guns" also blocks "gun"); race questions match set-aside names as whole words, check the "why" too, and are checked again when a race starts. Put back and an interest made a goal keep the group rules, and a map with a link to a missing item loads without it. Race starts run one at a time per person, Games taps no longer wait behind another player, no questions are written once the day's races are used, and an odd error brings Race! back. Delete for good's second tap stays with its student; a huge number in the garage file skips that car; prices round to tens of ⭐. Six more real cars are in the private garage (11 in all, 40 to 1,840 ⭐; production restarted on v3.3 to load them). Tests: 154 passed.

### 2026-10-13 (docs, real cars in the garage; v3.2–v3.3)

- v3.3: real cars in the garage. The admin's picture of five sports cars was cut out on the home server with Apple's Vision (`scripts/lift_car.swift`) and saved, with each car's stats, in a private garage file that never goes in the repo. Prices are $2,500 a ⭐, and a car's 0–60 sets its gas boost (up to ×1.4): a fast car turns 3 right answers into a win, but 1 right still finishes 3rd. Only the cartoon starter is still sold; cartoon cars already bought stay. Pictures are served only to someone signed in, and only for a garage id. Checked at phone size on a throwaway server. Tests: 141 passed.

- v3.2: docs brought up to date with v2.19–v3.1 (README, CLAUDE.md, ARCHITECTURE, progress, to-do, spec 09, the educator PRD's picture, the code manifest). Points in Chat moves to v3.3.

### 2026-10-12 (safety fixes, MentalMap fixes and picture, "kind of" groups, a new Version 3, the race; v2.18–v3.1)

- v3.1: the race, points, and the garage ([plan](../plans/v3.1-race.md)). Games is a race against Zippy and Bolt: 5 questions with three choices, written by Haiku 10 at a time from the student's goals and interests and checked by the server (the page never gets an answer); a right pick boosts your car and slows the bots, and the finish depends only on how many were right. Points (15/10/5 by place plus one per right answer) go to a per-person file, each award once; they buy cartoon cars in a garage; 10 races a day. Educators race too and see a student's points on MentalMaps. Checked at phone size on a throwaway server; the check found a quick Race tap asking Claude twice, and every Fractions question dropped because Claude copied the goal's notes into its name, both fixed with regression tests. A review of the whole branch then found four more (an unseen answer from two quick taps, extra Race taps using up races, a dead card after a restart, the car glide), fixed with tests. Tests: 137 passed; race evals 3 of 3, plus a fourth case added.

- v3.0: Version 3 designed ([spec 09](../plans/specs/09-play-and-points.md), [v3.1 plan](../plans/v3.1-race.md)). The race: 5 tap questions against two bots, written by Haiku 10 at a time from the student's goals and checked by the server; the finish depends only on how many were right. Points: 15/10/5 by place plus 1 per right answer, 3 or 1 for answers in Chat (up to 30 a day), 10 races a day; eight cartoon cars from free to 400.

- v2.21: Version 3 becomes Play and points (docs only). The admin saw the student answer Lerni's goal questions with random emojis and chose an incentive: a MathGas-style car race in Games answered by multiple choice, plus points for real answers in the conversation (judged by the tagger), all spent on cars in a garage. It replaces the student PRD's "No scores, no failing" (points are never taken away for a wrong answer, never compared between students, and kept apart from the map). Remembering, suggested goals, and without an educator move to Versions 4–6; Pit stop and a private real-car pack wait in the to-do.

- v2.20: "kind of" groups ([spec 08](../plans/specs/08-kind-of.md)). On the student's real map, *cars* sat beside seven specific cars and *sharks* beside five specific sharks, each counted alone. Now a link says a Great White is a kind of sharks, and a group's strength counts the days any of its kinds came up, each day once, so a kind never outgrows its group (it changes spec 04's "no hierarchies" decision; two outside design reviews shaped it). The tagger groups names already on the map (its links count at once; a person's "Not under X" is remembered); new group names come only from a person, in the list or by ticking a MentalMaps chat proposal; "car" finds "cars". The picture keeps each family close on short dark lines, and a tap on a group lights up all of it. Tried on the student's real map, read only, with sample groups in memory: since every car came up on one day, *cars* stays faint until another day, by design. Tests: 121 passed; tagger evals 5 of 5.

- v2.19: MentalMap fixes and a picture you can tap. Production showed "A block with id … has already been rendered" on MentalMaps: the two lists (My MentalMap and MentalMaps) drew at once, and Gradio's block ids aren't safe across parallel draws; they now take turns. Edits only reach the map they were drawn for; Delete for good takes the name out of what Claude sees, and only removals with their history are set aside; Put back keeps the item's id and its links (both ends removed) in date order; a person adding to a full map is told so instead of pushing an interest out; two subject changes in a day both count; curly apostrophes work; Delete for good asks once more; MentalMaps redraws its list when opened. The Claude Code CLI shows the model the account's email on its own, and Lerni once began to use the name; a fixed rule now says it's not the student's. The new picture draws every item, linked ones clustered and goals in the middle, from a seeded layout (the same map always draws the same way), sized by the list's strength; a tap lights up an item's links and opens it in the list; pinch zooms. Tried first on the student's real map, read only. Checked at phone size on a throwaway server as an educator with both lists right after a restart. Tests: 115 passed; evals 7 of 7.

- v2.18: safety fixes. Lerni no longer accepts a file path sent by the browser: mounted inside the server, Gradio skipped its own check, so Upload and the 📎 could have read other files on the home server or stalled it. When a student says they're hurt or unsafe, Lerni says it's glad they told it and to tell their educator or another person they trust right now, without changing the subject (before, it offered something fun). An odd usage report from Claude is skipped instead of failing the answer, and paid extra usage rests Lerni only until the full limit resets. A test that would have failed on its own at 6 pm today now uses the clock. Evals: 6 of 6 supervised cases pass, including the two new ones.

### 2026-10-11 (version numbers; voice shipped; v2.9–v2.17)

- v2.17: MentalMaps ([spec 07](../plans/specs/07-mentalmap-list.md)). The map is a MentalMap on screen, and My MentalMap and MentalMaps show it as an editable list: add a goal or an interest, tap one for its strength, facts, notes, Rename, and its bridges, and 🗑 to Removed, where Put back restores it with its days and links, or Delete for good erases them. Lerni never brings up a removed interest and turns away if the student does. Found and fixed: the first steer-away wording sat inside the map, which Lerni treats as information, so the eval failed; the rule moved to Lerni's fixed rules (eval 4 of 4). Put back first lost an item's days and links; it keeps them now. Checked at phone size on both screens. Tests: 105 passed.
- v2.16: Claude usage. Every call reports how much of the account's 5-hour and weekly limits is used; educators see a warning at 75% of the week or 80% of the 5-hour window, and Lerni rests at 95% or on any paid extra usage, until the reset, without calling Claude. Measured on 2026-10-11: the weekly limit was at 88%, shared with the admin's own Claude Code use.
- v2.15: a Games section in the supervised student's ☰ menu, a placeholder that says games are coming soon. Checked at phone size: the menu now lists Lerni and Games, and switching back keeps the conversation.
- v2.14: on Maps, one chat with an educator agent replaces the four panels (designed in [spec 06](../plans/specs/06-educator-chat.md)). It proposes goals, interests, new notes, removals, and feedback for the admin as a tick list; only ticked items change the map or reach the admin. Checked at phone size: a goal and a feedback item proposed from one message, the goal ticked and added, the feedback unticked and not saved. Found and fixed: the agent first saw only Lerni's map block, which leaves out interests not talked about yet. Evals: 3 of 3 pass. Tests: 93 passed.

- v2.13: a menu replaces the tab bar, which overflowed on a phone for an educator (five tabs). The header is ☰ and the open section's name; the menu holds who's signed in, their sections (the open one highlighted), and Sign out. Chosen by the admin from three options (a bottom bar, the menu, an icon bar). A supervised student's menu holds only their name and Sign out.

- v2.12: the conversation screen, redesigned after the student asked to type too and the admin found the button thin and the text small. The chat fills the screen (sized to fit exactly, keyboard up or down), its text is 19px, a big round Hold to talk button sits in the thumb zone, and a Talk/Type toggle swaps in the question box, remembered on each device; answers are spoken in both modes. Checked at phone size in a browser; tests: 85 passed.

- v2.11: with voice on, Lerni's instructions say it hears through speech-to-text and answers aloud; before, asked "can you hear me?", it said it could only read and write. Eval: it now says yes (3 of 3 voice evals pass).

- v2.10: production was still silent after v2.9 on the iPhone and the iPad, while development spoke. Same code; the difference was where each ran. Production ran inside `tmux`, which is cut off from the Mac's desktop session, and there `say` made empty audio (0.005 s instead of 2 s), so answers came as text only. Production now runs in a Terminal window like development, and both speak. The admin reference says never to start it in `tmux` or over SSH.

- v2.9: production and development compared on v2.8: same commit, same speech settings, and `say` works inside production's tmux. The difference was Safari reusing an old copy of production's page (with the script from before the iPad fix), so pages are now sent with `Cache-Control: no-store`.

- PRs #24 (voice) and #26 (spoken answers on the iPad) merged, and production updated; voice works in development on the iPad, while production showed answers without sound.
- Versions replace releases and steps: each PR is the next `vX.Y`, set in `pyproject.toml`, tagged on `main`, and shown on the sign-in page ([roadmap](roadmap.md#versions)). Version 2 so far is PRs #19–#24 and #26, so `5b4fb73` is tagged v2.7; this change is v2.8 (it also carries PR #25's docs, closed).

### 2026-10-10 (HTTPS shipped; Release 2 step 2 built: voice)

- PRs #20 and #21 (HTTPS; the version footer and `--label`) merged; production runs from its own checkout over HTTPS, and the iPad and the admin's phone trust its certificate.
- The iPad check (a throwaway page, tried on the admin's phone) passed: a held button records, the clip reaches the server through a Gradio event, and the answer plays with no extra tap.
- Built on `feat/voice`: Hold to talk on both conversation screens. The button turns red while held and shows what's heard so far; what was heard becomes the student's message; the answer is spoken a sentence at a time with the Mac's own voice (`say`), and Stop silences it. Speech to text is whisper.cpp's `whisper-cli` (about 0.6 s a clip on the home server). Evals: a spoken sentence came back word for word; a spoken question got a short supervised answer. Tests: 80 passed.

### 2026-10-10 (PR #18 merged; voice designed; Release 2 step 1 built: HTTPS)

- PR #18 (step 10) merged: Release 1's code is complete. PR #19 (the voice design, [spec 05](../plans/specs/05-voice.md)) merged: hold to talk, local Whisper and Kokoro, audio carried as text through Gradio events with a small browser script, HTTPS with mkcert, everyone gets voice when the helpers run; audio may stay on the home server up to 7 days; Gradio's cached files reachable by anyone signed in, accepted for the household.
- Built on `feat/https`: `lerni serve --cert --key` serves HTTPS (both files needed, checked before starting); the sign-in cookie is `Secure` over HTTPS; the admin reference has the mkcert setup. Checked with a throwaway certificate: HTTPS answers, plain HTTP doesn't on that port. Tests: 73 passed.

### 2026-10-09 (PRs #16 and #17 merged; step 10 built: the old activity path removed)

- PR #16 (docs: voice becomes Release 2, remembering Release 3) and PR #17 (step 9, the supervised conversation) merged.
- Built on `chore/remove-activities`: the activity format, catalog, engine, canonical, learning plans, the plan import and its Claude drafter, the packaged lesson and example plans, the old educator tabs and guide, the lesson index script, and their tests are gone; spec 02 and the chain-1 runbook stay in git history. Two guard tests hold before and after: an account saved before this step (with the retired `explore_freely` key) still loads, and the installed package carries the persona files byte for byte. The two long-standing expected failures went with the content they tested. Tests: 71 passed.
- Release 1's code is complete; what remains is sessions (the admin and educator using it, then the supervised student with the educator beside them).

### 2026-10-09 (PR #15 merged; voice moved to Release 2; step 9 built: the supervised conversation)

- PR #15 (step 8, Upload and feedback) merged. PR #16 (docs) opened: voice becomes Release 2 with local speech services, remembering Release 3.
- Built on `feat/supervised-conversation`: earlier turns go to Claude as JSON data, so a student can't fake an earlier answer; Stop and New conversation now cancel the Claude call, not just the screen; a supervised student always gets the supervised voice, with the exclusion list (violence, weapons, sexual content, self-harm, drugs) and the kind redirect in code; their whole screen is the conversation (chat, box, Send/Stop), replacing the waiting screen; their map grows on Maps.
- Decided: the sign-in-flood fix waits until before anyone outside the family uses the app (one household, an adult nearby).

### 2026-10-09 (PR #14 merged; step 8 built: Upload and feedback)

- PR #14 (step 7, the interest map) merged.
- Built on `feat/upload-and-feedback`: `upload.py` (pasted notes and .txt/.md/.docx/.pdf files, Claude's proposals checked, only ticked ones added; a clash is skipped and named), `feedback.py` (saved to `feedback.jsonl`, summarized by Claude with instructions never to carry it out), `ClaudeCodeUploader` (a turn for its JSON from the start), Upload on My map and Maps, Feedback on Maps, and `lerni feedback` (list, `--summary`, `done N`). An uploaded file is deleted at once, even when the request is refused.
- Found in the phone-size check: the file drop area was tall enough to push the ideas out of view; it's now short.
- A fresh review of the branch found two issues, each fixed with a regression test: ideas proposed for one student could be added to another's map after switching students; uploads had no size limit (Gradio's own limit doesn't apply when it's mounted inside our server, so the server checks it), and files picked but never sent now expire within two hours. Upload evals: 2/2 pass.

### 2026-10-09 (step 7 built: the interest map)

- Built on `feat/interest-map`: `interests.py` (the map, people's edits, the tagger's observations checked on the server, the map block for the prompt), `tagging.py` (the tagger runs in the background after each answer; a result is thrown away if a person edited the map or New conversation came meanwhile), `logs.py` and `lerni logs` (7-day conversation logs), `ClaudeCodeTagger` (a small model, JSON only), My map and Maps (inline SVG picture and the same in words; Add goal, Rename, Remove), Ask without topics, and personas with bridging habits and no ages. Learn, Guide, Learning plans, Sessions, and the plan import left the screens; a supervised student sees a waiting screen until step 9.
- Found in the phone-size check and fixed: maps now redraw when their tab opens; cleared form fields each get their own update (a shared one left a reset password in the Students tab's box).
- A fresh review of the branch found four issues, each fixed with a regression test: an interest name matched inside another word ("ant" in "want"); a bounce could land on the wrong goal when two bridges happened the same day; Maps' 30-second redraw cleared the Rename pick; a broken map file locked the student out of Ask.
- The tagger evals' first run found that a structured answer needs a second turn (every tag had failed silently) and that the tagger named "love cars" instead of "cars"; both fixed, and all three evals pass.
- Tests: 79 passed, 2 expected failures. Tagger evals: `scripts/eval_tagger.py`.

### 2026-10-09 (PR #12 merged: the interest map design; review follow-ups)

- PR #12 (the interest map design and the docs reframed) merged after two outside reviews. The admin's calls: interests sized by the days they come up and goals by the days the student explained them back (Lerni's guess), not time; every student's conversation kept for 7 days in logs the admin reads (`lerni logs`), so the map can be checked against what was said; no app-enforced co-presence or automatic reply check in Release 1 (a household rule keeps an adult nearby); no API key planned; Remove means gone for good; a wrong "explained" is corrected through Feedback; the docs describe no student by age.
- Review follow-ups: account writes now take a lock file shared by the server and `lerni student`, so a terminal reset can't be undone by an edit in the app; sign-in makes its cookie from the record whose password it checked, so a reset during sign-in still wins; the commit check reads a last line with no newline; new tests for the Students handlers' roster and for archived accounts and educator access.

### 2026-10-09 (direction change: the interest map; PR #11 merged)

- PR #11 (no fine print in Ask; progress for #9 and #10) merged.
- The admin replaced activity cards, learning plans, approvals, Explore freely, and the plan import with an **interest map**: one conversation per student grows **interests** (green, sized by time) and an educator (or the independent student) sets **goals** (coral); the agent bridges from interests to goals. Upload proposes both. Only educators see a supervised student's map. Educators leave free-text feedback that the agent summarizes for the admin and never acts on. Learning concepts add five small cues: explain it back, fade and revisit, a second bridge, the student's own words, and backing off.
- A supervised student talks with Lerni by text in Release 1, through the admin's Claude account, with an educator beside them in every session; no API key is planned. The admin chose this knowing the consumer terms are for people 18 and over.
- Docs reframed to match: [interest map spec](../plans/specs/04-interest-map.md), CLAUDE.md rules 5 and 6, README, ARCHITECTURE, roadmap, the three PRDs, learning concepts, the Release 1 plan, and the to-do list. Steps 7–10 are now the interest map, upload and feedback, the supervised conversation, and removing the old activity path.

### 2026-10-09 (PRs #10 and #9 merged: accounts hardening, Ask Lerni)

- Two outside reviews of PRs #8 and #9 were checked against the code; the verified findings were fixed, a few declined with reasons, and the rest deferred to the to-do list.
- PR #10 (accounts hardening) merged first: a refused Students action no longer returns the account list; account edits are serialized so a rename can't undo an archive; an educator can't archive their own account; the private-words check matches two-word entries.
- PR #9 (step 6, Ask Lerni) merged with a merge commit. After the reviews and the admin's tries on an iPhone: one Send button that becomes Stop, New conversation instead of Clear, one ongoing conversation per student (in memory), topics checked on the server, plan text framed as information before the safety rules, no lost drafts or partial answers, up to 4 answers at once, and a phone-first layout (the chat and the question box grow with content; 16px fields so Safari doesn't zoom).
- Decisions: a supervised student's AI conversation is Release 3 (one hold-to-talk button, a companion steering back to the plan, on an API key, visible to the educator); for Ask, the notice plus Send is consent; narrowing follow-up questions are the direction to keep.

### 2026-10-09 (PR #8 merged; Release 1 step 6: Ask Lerni)

- PR #8 (step 5: accounts and one sign-in) merged into `main` with a merge commit, after the admin created the household's accounts (one supervised, two independent educators) and checked them.
- Step 6, Ask Lerni: independent students (educators included) get an Ask tab, a text conversation with Claude through the admin's account; answers stream in, an optional plan adds only its ideas, nothing about who is asking is sent, and conversations live only in memory. Both Claude adapters now run with no saved transcripts. Supervised students get it later with reply checks.
- Tried on the home server: the first real Claude answer streamed in. Two fixes followed. The Ask tab now fits one screen with a one-line box (Enter sends), because the page kept scrolling to the box on a phone or iPad. Answers were too long, so Lerni now starts from a persona file for each kind of student (`personas/independent.md`, `personas/supervised.md`: 2–4 or 1–3 short sentences), with fixed safety rules kept in code; educators can try the young-learner voice. Lerni learning each student's preferences over time is a Release 2 task.
- Rules sharpened in both CLAUDE.md files: tests and evals stay minimal even when a skill or plan says otherwise, and all code gets short inline comments.

### 2026-10-09 (Release 1 step 5: accounts and one sign-in)

- PR #7 (docs: two kinds of student, revised after review) merged into `main` with a merge commit.
- Built from [the step 5 plan](../plans/release-1-step-5-accounts.md): `students.py` (accounts, scrypt password hashes, username rules, archive in place), `signin.py` (signed cookie re-checked on every request, wrong-password waits), `jsonfiles.py` (shared atomic writes), the sign-in page, and one Gradio app at `/app/` with tabs by role, the Students tab, My account, and "Signed in as" with Sign out. Every educator handler re-checks the role on the server; plan lists load per request.
- Bug found in a local browser check and fixed with a regression test: the hidden Learn tab stayed selected, so the educator first saw an empty page.
- Local browser check (throwaway server and test accounts): sign-in redirect, each role's tabs, the plan list and a plan handler for the educator, a refused password change with the wrong current password, Sign out, and staying signed in across a server restart all worked.
- A fresh review of the whole branch found no Critical issues and six Important ones, all fixed with regression tests: Sign out opened a new tab; wrong-password waits could be raced by parallel attempts; an empty `secret.key` would have made cookies forgeable; unknown usernames could be told apart from real ones; the educator cookie carried a passcode hash; and a leftover temp file could break the Students and plan lists.
- Tried on the home server, which changed two things: the in-app Guide and import tips were cut to a few lines (screens stay short, CLAUDE.md rule 9), and the educator became a permission on a person's independent account instead of a shared `educator` sign-in, so the educator passcode is gone. The admin adds the first educator with `lerni student add … --educator`; Ctrl-C now stops the server within 3 seconds.
- The commit check now refuses private words listed in a gitignored `.private-words` file, and any `secret.key`.
- Tests: 51 passed, 2 expected failures.

### 2026-10-09 (Design revised after two reviews of PR #7)

- Two outside reviews of PR #7, checked against the installed Gradio and Claude CLI. Confirmed: Gradio's login is checked only at sign-in (an archive or reset wouldn't reach a device already signed in), its Log out signs out every device, its login page isn't a form browsers save, and the Claude CLI keeps transcripts by default.
- Decisions: our own sign-in page with a signed cookie, re-checked on every request through `auth_dependency`; privacy from the educator is by default, not a protection (the educator is trusted with account recovery); a supervised student's iPad is signed in only as that student; the supervised student's first activity is a library card (the cars example's car card), so packaged activities aren't played or approved in the app in Release 1; imports keep using the admin's Claude account, recorded as a known exception to Anthropic's consumer terms, with transcripts off.
- Spec, ARCHITECTURE, the three PRDs, the Release 1 plan, and the to-do list updated: who-can-do-what, a playable-activity type with provenance and a viewer check, complete-card rules, server-set plan fields, username and password rules, wrong-password delays instead of a lockout, no per-user data in the page layout, and the limits of the import evals.

### 2026-10-09 (Two kinds of student: spec approved)

- The admin approved [specs/03-student-accounts.md](../plans/specs/03-student-accounts.md). Decisions:
  - A student is supervised or independent, set by supervision, not age; one student PRD covers both.
  - One app at `/` with Gradio's login and tabs by role; the educator signs in as `educator` with the passcode. Independent students get Guide, Learn, Learning plans (their own), and My account; the educator never sees their plans.
  - Explore freely: an independent student's own switch; Claude writes full cards that play unchecked, labeled.
  - No plan assignment yet: supervised students see every educator-approved library activity.
  - "Nothing needs a keyboard" becomes a goal: designed for touch first.
  - One PR per unit: docs, then steps 5–8.
  - Step 6 adds an on-demand eval set for the Claude import (never in `pytest`). An agent with tools waits for the Release 3 plan.
- Reframed the docs for two kinds of student: README, the three PRDs (with dated decisions), ARCHITECTURE (sign-in, scoping, when an activity may play, boundaries renumbered), CLAUDE.md rules 1 and 5, the roadmap, the Release 1 plan (steps 5–8), and the plans index.

### 2026-10-08 (PR #6 merged; two kinds of student designed)

- PR #6 (Release 1 steps 1–4: skeleton, listing, planning, Claude import) merged into `main` with a merge commit.
- Designed supervised and independent students, one sign-in with tabs by role, and Explore freely: [specs/03-student-accounts.md](../plans/specs/03-student-accounts.md). Awaiting the admin's review before the docs reframe and steps 5–8.

### 2026-10-08 (Code manifest; minimal test suite)

- `docs/code-manifest.md` describes every code and test file; a test fails if one is missing. Short inline comments added across the student-app code.
- The test suite was cut from 194 to 29 tests (plus 2 expected failures): one happy path per module and a test for each safety guarantee. New tests come with bug fixes. The unused admin fixtures in `tests/conftest.py` were removed.

### 2026-10-08 (Release 1 step 4: import a rough plan with Claude)

- The educator pastes or uploads rough notes (.txt, .md, .docx, .pdf); Claude proposes a structured plan; the educator saves or discards it. A consent box is required for every import; uploads are deleted after reading.
- Prototype call path: the Claude Agent SDK through the Claude Code CLI on the home server (the logged-in Claude account, no API key), with no tools, no settings or CLAUDE.md, an empty working folder, and read access to an uploaded PDF only.
- Tests (fakes, no network): an import becomes an unsaved plan, and nothing is sent without consent. 191 passed, 2 expected failures. A real call has not been made yet.

### 2026-10-08 (Planning moves into the educator view; CSV authoring retired)

- Release 1 step 2: the catalog lists approved activities and drafts, with an educator-only `DraftPreview` type and a preview picture check.
- Release 1 step 3: learning plans and activity cards in the educator view, saved as JSON on the home server, with cars and sharks examples to edit, and a Guide tab with the educator's instructions. The educator never uses the repo.
- Retired: the CSV plan sheet and card, the six authoring tables, their schema, examples, checker, and tests (git history keeps them; the spec moved to `plans/later/`).

### 2026-10-08 (Walking skeleton built)

- `lerni serve` runs the student app: the student screen at `/` (no login) and the educator view at `/educator/` behind a passcode from `LERNI_EDUCATOR_PASSCODE`. Gradio 6.30 is an optional `[student]` extra; the screens live in `src/lerni/student/web/`.
- Verified on this Mac: the student screen returns 200; educator routes return 401 without the passcode; a wrong passcode is refused; API schema pages return 404; no outbound connections while serving; the admin database untouched. Tests: 211 passed, 2 expected failures.
- Verified on the real devices the same day: the iPad on the home Wi-Fi shows the waiting screen, and the educator view works with the passcode. The iPad must be on the same network as the home server.

### 2026-10-08 (PR #4 merged)

- The docs reset, PR #4, merged into `main` as `c930ed3` after two rounds of outside review.
- Next: the educator's plan sheet and car-activity review, and the admin's walking skeleton, in parallel ([to-do list](todo.md)).

### 2026-10-08 (Architecture, home server, and PR #4 review)

- `ARCHITECTURE.md` rewritten from repo and online research, then three adversarial reviews and an outside review: context, how an activity runs, data ownership, boundaries, and a target architecture.
- The student app runs on a home server first; the educator view runs on the educator's own device with a passcode. The MVP plan now has a session contract and a network boundary.
- `study` restored as a deprecated alias of `lerni`. Todo reorganized by role; roadmap, todo, and progress given separate scopes; history merged into this file.
- Tests: 197 passed, 2 expected failures. Links: 0 broken.

### 2026-10-08 (Docs reset and renames, PR #4)

- Docs cut to a small set: README, three PRDs (student, educator, admin tool), learning concepts, architecture, roadmap, todo, progress.
- Roles are only student, educator, and admin; `lerni.explore` became `lerni.student` and the `study` command became `lerni`.
- Product direction recorded: releases 1–5 from a seeded activity to free conversation; allowlist then exclusion list; educator settings.
- Example paths redrafted around cars, sharks, and soccer. Tests: 196 passed, 2 expected failures.

### 2026-10-07 (Documentation decisions)

- PRDs are split by who acts: student, educator, and admin tool.
- No requirement IDs for now; releases and stories are referred to by name.
- The unit of learning is an "activity", not a "lesson" (the code still calls it a lesson).

### 2026-09-25 (M1 — Educator Path Authoring and Product-Document Adoption)

**Baseline:** local checkout `54acca4d5fab1098059e972faec3029dd27aa26c` on
`explore/curation-templates` — the head of GitHub PR #2, whose base is `main` at
`7f7fc0b`. Clean working tree before this work. Baseline full suite:
`148 passed, 2 xfailed`. No remote was fetched for this entry.

That branch already held two earlier commits with no log entry of their own:
`76ee190` (2026-09-06) added the legacy v1 curation templates and the Chain-1
draft example bundle, and `54acca4` (2026-09-07) corrected two stale CLAUDE.md
claims. This entry's work was committed as `f0af295` and pushed to update PR #2.

**Committed to `explore/curation-templates` and pushed to update GitHub PR #2. Not merged into `main`.**

#### Decisions

- Adopted the revised product direction: educator curation runs alongside
  development; a genuinely reviewed educator-led walkthrough comes before any app
  session; the first app slice is authored text/choices/visuals/hints with parent
  Start/Stop/Reset and no AI, speech, accounts, or persistence.
- New authoring contract `educator-paths-v1` (six tables: nodes, relationships,
  connections, paths, path steps, sources) is separate from, and not
  import-compatible with, the legacy v1 delivery schema or the runtime lesson
  TOML. The adapter is later work (M5).
- Kept the legacy `curation/templates/v1/` headers intact; corrected their
  instructions instead of rewriting their schema.

#### Done

- `educator-paths-v1` contract: `curation/schemas/educator-paths-v1.json` (column
  inventory the checker reads) and `plans/specs/08c-educator-path-authoring.md`
  (field meanings, relationship semantics, path continuity, status/readiness,
  serialization, privacy separation).
- Blank header-only templates, `LISTS.csv`, and an educator how-to in
  `curation/templates/educator-paths-v1/`; single entry point `curation/README.md`.
- Draft example bundle `curation/examples/educator-paths-v1-draft/`: 30 nodes,
  35 relationships, 26 connections, 6 paths, 24 path steps, 10 sources, extracted
  (author-entered columns only) from the supplied educator workbook with a
  standard-library XLSX reader. All 121 curriculum records are `draft` with blank
  review fields. Demonstrates two routes from `n-music`, shared `c-012` across
  music and cooking, the building revisit of `n-length`, multiple incoming
  connections, and off-path branches. First steps have fuller activities; later
  steps are deliberate outlines.
- Offline drafting checker `scripts/validate_curation_templates.py` (standard
  library, read-only; exit 0/1/2; plain text and `--json`) with 49 tests in
  `tests/test_curation_templates.py`.
- Legacy corrections: `curation/templates/v1/README.md`, `README.csv`, and
  `EDUCATOR_TODO.csv` no longer promise a clean import, name the six missing
  delivery tables, point the four Chain-1 sign-offs at the TOML
  `review.attestations` procedure, and route learner observations to a private
  log. The Chain-1 example INTERESTS note now says not to fill its observation
  fields. Task verdicts, dates, and both `REVIEWS.csv` files remain blank.
- Adopted `docs/PRD.md` and `docs/roadmap.md` from the revised drafts, with links
  rewritten to repository paths; preserved Study detail (roadmap Appendix A) and
  explicit safety limitations. Added the current-state table above.
- Reconciled `plans/README.md`, the master plan (revision section, educator track,
  readiness table, next developer unit, dependency graph), `plans/human-track.md`
  (immediate educator steps and a non-personal walkthrough section),
  `plans/prs/09-curation-csv.md` (drafting checker vs. future strict importer,
  new mapping prerequisite), status notes in spec 08 and the data-priming
  runbook, and the directly conflicting lines in `README.md`, `CLAUDE.md`,
  `docs/spec.md`, and `docs/todo.md`.
- Not touched: `src/`, the packaged lesson TOML and its review state, the asset,
  Study, and the supplied planning originals (hashes match their manifest).

#### Testing

```
$ .venv/bin/python scripts/validate_curation_templates.py --templates curation/templates/educator-paths-v1
Result: structurally valid - 0 error(s), 0 warning(s), 0 drafting note(s).   (exit 0)
$ .venv/bin/python scripts/validate_curation_templates.py --bundle curation/examples/educator-paths-v1-draft
Result: structurally valid - 0 error(s), 9 warning(s), 54 drafting note(s).  (exit 0)
$ .venv/bin/python -m pytest tests/test_curation_templates.py -q
49 passed in 0.24s
$ .venv/bin/python -m ruff check scripts/validate_curation_templates.py tests/test_curation_templates.py
All checks passed!
$ .venv/bin/python -m pytest -q
197 passed, 2 xfailed in 11.98s
$ git diff --check
(clean)
```

The 9 warnings are records with no sources yet (three off-path connections and
all six paths). The 54 drafting notes are unfinished activity fields on the 18
outline steps. A relative-link check over the 20 changed or new Markdown files
found 183 links and 0 broken.

**Not performed:** no spreadsheet application was opened — CSVs were checked by
parsing and Markdown by reading, not by rendering in a spreadsheet or browser. No
human review, no walkthrough, and no student session occurred; none is implied.

#### Status

Structural validity only. No curriculum record is reviewed, the Chain-1 lesson
is still draft with zero attestations, there is no app, and no student has used
anything.

#### Next

- **Educator and parent (M2):** choose a fitting interest and goal, sketch three
  to five activities, prepare and genuinely review the first, optionally run a
  short walkthrough, keep observations private, revise one thing.
- **Developer (M3):** reconcile the PR-03/PR-06/PR-08 specifications for the
  reduced authored slice and write its acceptance checks, then build it.
- **User:** review and merge GitHub PR #2.

*(Done: PR #2 merged into `main` as `4dd3e45` on 2026-09-25, after a documentation-only follow-up commit, `7555a41`.)*

### 2026-09-06 (Explore PR-02 — Lesson Core)

#### Done

- Implemented the Explore lesson domain: immutable lesson, source, fact, step,
  check, and review types with constructor invariants that fail closed on an
  invalid enum, ID, version, index, hash, or review scope.
- Implemented the strict canonical-JSON encoder that gives a lesson payload its
  identity. The payload hash changes for a runtime, grounding, or asset change and
  does not change for review-only metadata.
- Implemented catalog loading over `importlib.resources`: exact schema rejection,
  index and asset hash verification, size limits enforced before an unbounded
  decode or render, and child-catalog filtering that excludes draft content.
- Implemented the deterministic state engine — intro, teach, check, progressive
  hint, correct completion, and revealed completion. No random branch exists.
  Public snapshots omit answer keys and internal review or source detail.
  Tutor-like text produces no engine event.
- Added draft Chain-1 acceleration content and a project-authored accessible SVG,
  packaged as resources. The content teaches that a 0–60 result is elapsed time
  and that average acceleration is velocity change over time; it avoids
  instantaneous acceleration and mutable ranking claims.
- Verified both distributions: wheel and source distribution carry the exact
  indexed bytes in clean installs.
- Rewrote `plans/human-track.md` and `plans/runbooks/chain-1-source-review.md` for
  the people who actually have to use them — educators and parents, not developers.
- Study is untouched: no change to its models, database, SM-2, or commands.

#### Files Created

- `src/lerni/explore/__init__.py`, `domain.py`, `canonical.py`, `catalog.py`,
  `engine.py`
- `src/lerni/explore/lessons/__init__.py`, `lesson_index.toml`,
  `chain_1_acceleration.toml`, `assets/chain_1_acceleration.svg`
- `tests/explore/` — `conftest.py`, `test_domain.py`, `test_canonical.py`,
  `test_catalog.py`, `test_chain_1_content.py`, `test_engine.py`,
  `test_distribution.py`

#### Testing

```
$ .venv/bin/python -m pytest -q
148 passed, 2 xfailed in 12.10s
```

#### Status

**The Chain-1 lesson is `status = "draft"` and carries zero attestations.** The
child catalog refuses to load it. Leaving draft requires four real human reviews —
`science`, `child_content`, `visual_accessibility`, `parent_approval` — each
recorded with a role and date and pinning the same recomputed payload hash. No
agent may write one (Standing Rule 3). Nothing here has been reviewed, and no
child-facing session is possible before the PR-08 pilot gate.

The draft status blocks child-facing content. It does not block PR-03, which uses
synthetic fixtures only, so the human review gate and the next code unit can
proceed in parallel.

#### Next

- [PR-03 — Runtime profile and capability process boundary](../plans/later/prs/03-runtime-boundary.md):
  strict provider-neutral profile parsing, private path derivation and process
  lock, `env:VAR` credential references, bounded helper-subprocess IPC, and
  readiness primitives.
- In parallel, the human review gate: educator checks the science against the
  NASA source, parents make the age-fit, picture, and permission calls.
- PR-03's manual prerequisites are the operator's: an absolute private runtime
  root outside the repository, a qualified helper Python, and a fallback-only
  versus plugin decision. No account or credential is needed.

*(Superseded 2026-09-25: sequence now follows roadmap milestones M1–M6. PR-03
work is scoped to the subset the M3 authored app slice needs.)*

### 2026-08-23 (Explore Pivot — Documentation Alignment)

#### Decisions

- **Pivot to Explore-first.** Development focus moves from Study to Explore: a
  parent-supervised, localhost experience taking a child from an existing interest
  (fast cars) down to a fundamental idea (average acceleration).
- **Study is maintenance-only.** Phase 1 stays feature-complete and compatible.
  Phases 2–5 are parked, not deleted. Study's `study` entry point and database
  schema are unchanged by this work.
- **First-slice boundary selected.** The first slice is deterministic and
  account-free: reviewed lesson content, an application-owned state machine, local
  policy and grounding, local telemetry with parent controls, and a localhost UI.
  FastAPI, NetworkX, shared Study database state, token streaming, hosting, and the
  garage concept are all deferred — none contributes to the first learning signal.
- **Provider- and model-neutral capability architecture.** No model, provider, SDK,
  or hosted service is required or named. Tutor, speech-to-text, and harm-gate
  capabilities are replaceable adapters selected by explicit runtime qualification,
  loaded out-of-process, configured with `env:` credential references. With none
  configured, the lesson completes on authored content.
- **Read-aloud first, push-to-talk second.** Browser read-aloud is cheap and
  optional, so it lands with the first usable build. Audio *input* is a separate
  concern and follows immediately behind, through an isolated speech-to-text
  adapter — it does not block the lesson core.
- **Local telemetry, separate database.** Sanitized turns, structured events, and
  parent observations go to their own Explore SQLite file under an operator-owned
  private root. No child name, no raw blocked text, no audio, no credentials. Parent
  controls retention, export, and deletion. Explicitly not described as anonymous.

#### Correction

The draft framing "that 0–60 number has a name: acceleration" is **scientifically
wrong** and has been corrected throughout. A 0–60 figure is *elapsed time*.
Acceleration is change in velocity over time. The lesson now teaches the
distinction rather than collapsing it, and the fact sheet avoids mutable
leaderboard claims.

#### Lesson sequence vs. concept graph

These are now explicitly separate. A `ConceptEdge` states a domain relationship
("this concept requires that prerequisite"). A lesson step states pedagogy ("teach
this next"). Treating one graph edge as one tutor turn would corrupt both models,
so the first slice uses an explicit authored lesson sequence and defers graph
integration entirely. Hop count is recorded as an authoring heuristic, not a
difficulty measure.

#### Done

- Restored the `.claude/` hooks and `settings.json` lost to a working-tree reset,
  and repaired the pre-commit quality gate, which had never passed: it called bare
  `ruff` and `pytest` (present only in `.venv/bin`) and linted all of `src/`, which
  carries 99 pre-existing style violations. Lint is now scoped to staged Python
  files; pytest still runs the full suite.
- Imported the 29-file Explore implementation bundle into `plans/` under version
  control, so plan revisions become reviewable history. Reorganized it into
  `prs/` (execution units), `specs/` (technical contracts), and `runbooks/`
  (manual procedures), renamed the master plan from its hash to
  `cursor_master_plan.plan.md`, dropped the repeated `explore_safe_slice_` prefix,
  and added a `plans/README.md` index carrying the spec-to-PR mapping — the two
  numbering schemes do not line up and that was undocumented.
- Aligned all eight product documents on the two-mode model: `docs/mission.md` and
  `docs/PRD.md` rewritten, `docs/roadmap.md` merged into Study Track / Explore
  Track, `docs/todo.md` reordered Explore-first with Study work parked,
  `docs/spec.md` extended with the Explore contracts, `README.md` and `CLAUDE.md`
  updated.
- Corrected `CLAUDE.md`, which documented `src/lerni/agents/` and `src/lerni/skills/`
  modules that do not exist on disk. The tree now reflects reality.

#### Status

**Documentation only. No Explore code exists.** This entry records a design
decision and a documentation change, not an implementation. `src/lerni/explore/`
has not been created.

*(Superseded by the 2026-09-06 entry below: `src/lerni/explore/` now exists.)*

Commits were made on branch `explore/pr-01-documentation` at the user's explicit
request. The implementation plans otherwise assume no commits are made without
that authorization.

#### Next

- Lesson domain, canonical serialization, and the strict TOML catalog
- Reviewed Chain-1 acceleration content, with real source retrieval dates and
  human review attestations — not fabricated to make checks pass
- Deterministic state engine

---

### 2025-01-31 (Schema Restructure)

#### Done
Major schema restructure based on data model discussion:

1. **New entity: Concept** - Knowledge graph nodes with typed relationships (DAG)
   - Supports multiple parents (e.g., Decorators → Python AND Design Patterns)
   - Relationship types: parent, prerequisite, related
   - Aliases for fuzzy matching

2. **Renamed entities:**
   - Topic → Question (the study card, prompt shown during review)
   - TopicVersion → Answer (versioned Feynman content)

3. **Removed:**
   - TopicMetadata (replaced by Concept relationships)
   - Title field (merged into question prompt)

#### Schema Changes (v2 → v3)

**New tables:**
- `concepts` (id, name, aliases, description)
- `concept_edges` (from_concept_id, to_concept_id, relationship)

**Renamed tables:**
- `topics` → `questions`
- `topic_versions` → `answers`

**Migration:**
- Existing topics migrated to questions
- Existing topic_versions migrated to answers
- Questions initially uncategorized (concept_id = NULL)

#### Files Modified/Created
- `models.py` - New Concept, ConceptEdge, renamed Question/Answer
- `db.py` - Schema v3, migration, new repositories (ConceptRepository, ConceptEdgeRepository, QuestionRepository, AnswerRepository)
- `commands/question.py` - New file (replaces topic.py)
- `commands/review.py` - Updated for Question/Answer terminology
- `commands/organize.py` - Added concept management commands
- `commands/notify.py` - Updated for QuestionRepository
- `cli.py` - New command routing with concept subgroup

#### New CLI Commands

```bash
# Question commands
study new                    # Create question with Feynman workflow
study show <id>              # Show question and answer
study assign <id> <concept>  # Assign question to concept

# Concept commands
study concept new "Name"     # Create concept
study concept list           # Show concept tree
study concept show "Name"    # Show concept details
study concept link A B --type parent|prerequisite|related
study concept unlink A B
study concept delete "Name"
```

#### Testing
- CLI help verified
- Migration v2→v3 successful
- Concept tree display working (shows DAG with multiple parents)
- Concept relationships (parent, prerequisite) working
- Question filtering by concept working

#### Next
- Manual testing of `study new` and `study review` in terminal
- Add database tests for new schema

---

### 2025-01-31 (Review Flow Redesign)

#### Done
- Redesigned review workflow based on user feedback:
  - Topics now structured as **questions** (not just titles)
  - Review shows question + metadata but **hides previous answer**
  - User attempts explanation from scratch via editor
  - If can't recall, THEN show previous answer and identify gaps
  - Track `attempted_explanation` and `recalled_from_memory` per review

#### Schema Changes (v1 → v2)
- Added `question` column to `topics` table
- Added `attempted_explanation` and `recalled_from_memory` to `reviews` table
- Migration auto-populates existing topics with "Explain: {title}"

#### Files Modified
- `models.py` - Added `question` to Topic, `attempted_explanation`/`recalled_from_memory` to Review
- `db.py` - Schema v2, migration logic, updated repositories
- `commands/topic.py` - `study new` now requires question prompt, `study show` displays question
- `commands/review.py` - Complete rewrite with 2-stage recall flow

#### New Review Flow
1. **Stage 1**: Show question + metadata (hide answer)
   - User writes explanation from scratch in editor
   - If recalled: grade 3-5
2. **Stage 2** (only if couldn't recall): Show previous answer
   - User identifies gaps
   - Grade 0-2

#### Testing
- Database migration verified working
- Existing topics migrated with default question
- Interactive review flow ready for manual testing

#### Next
- Manual testing of `study new` and `study review` in terminal

---

### 2025-01-31 (continued)

#### Done
- Created pyproject.toml with dependencies (typer, rich, pytest, mypy, ruff)
- Set up src/lerni/ directory structure with commands/ subpackage
- Implemented all Phase 1 modules:
  - `models.py` - Topic, TopicVersion, Review, ScheduleState, TopicMetadata dataclasses
  - `sm2.py` - SM-2 algorithm with 35 passing tests
  - `db.py` - SQLite schema, connection management, repositories
  - `config.py` - TOML config loading
  - `editor.py` - External editor integration
  - `cli.py` - Main typer app with command routing
  - `commands/topic.py` - new, edit, snapshot, show, history, delete
  - `commands/review.py` - review, skip, today
  - `commands/organize.py` - list, search, meta, link, unlink
  - `commands/notify.py` - macOS notifications via osascript
- Created Python 3.11 virtual environment (.venv)
- All 35 SM-2 tests passing
- CLI verified working: `study --help`, `study list`, `study today`

#### Files Created
```
src/lerni/
├── __init__.py
├── __main__.py
├── cli.py
├── commands/
│   ├── __init__.py
│   ├── topic.py
│   ├── review.py
│   ├── organize.py
│   └── notify.py
├── models.py
├── db.py
├── sm2.py
├── config.py
└── editor.py

tests/
├── __init__.py
├── conftest.py
└── test_sm2.py

pyproject.toml
```

#### Next
- Test full Feynman workflow (`study new "Topic"`)
- Add more integration tests for CLI commands
- Consider adding database tests

---

### 2025-01-31

#### Done
- Reviewed existing documentation (spec.md, roadmap.md, PRD.md, agent prompts)
- Created implementation plan for Phase 1 MVP
- Established progress tracking workflow

#### Decisions
- Using stdlib dataclasses over Pydantic (no external deps for Phase 1)
- Raw SQL with Repository pattern (simple, swappable later)
- UUID4 for IDs (offline-safe)
- Metadata stored as JSON columns (flexible schema)
- tomllib for config (Python 3.11+ stdlib)

#### Implementation Order
1. pyproject.toml + directory structure
2. models.py (Topic, TopicVersion, Review)
3. sm2.py (algorithm)
4. db.py (schema, repositories)
5. config.py, editor.py
6. CLI commands (topic → review → organize → notify)

#### Blockers
- None

---
