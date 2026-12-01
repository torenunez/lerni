# Architecture

How Lerni works: what runs where, how a conversation grows a student's interest map, who owns which data, and which boundaries must hold. What to build is in the [PRDs](prd/); the design is the [interest map spec](../plans/specs/04-interest-map.md); what's done is in [progress](progress.md). Parts that don't exist yet are marked *planned*.

## Bird's-eye view

**Built (Versions 1–2, and Version 3 so far):** everyone signs in at `/signin` to one app at `/app/`.

- **Independent students** (educators included) have **Chat**, one ongoing text conversation with Claude. After each exchange, a small background call (the tagger) updates their **interest map**: interests (sized by the days they come up), links, and bridges (each link keeps its days, so it has a strength too). They see it on **My MentalMap**, a picture and an editable list of goals and interests (removing an interest steers Lerni away from it), and can **Upload** notes that Claude turns into proposed interests and goals to tick. Each exchange is kept in logs the admin reads (`lerni logs`).
- **Educators** also have the student's page (named after the student when there's one, MentalMaps otherwise; it opens at sign-in), where a Suggest or change a goal box comes first and they edit the student's list and plan by chatting with an educator agent (it proposes, already ticked; only what they Add changes the map or reaches the admin as **feedback**, `lerni feedback`), and **Settings**, which holds Students.
- **Supervised students** see Chat, full screen, and **Games**: a race against two rival cars (from their garage and the Showroom, paced from their own car) answered by multiple choice, now and then with a bonus question explained in their own words (typed or spoken, graded by the small model), for points they spend on cars; real answers to Lerni's questions in Chat earn points too, judged by the tagger, once per exchange (educators can race too, and see a student's points on MentalMaps). They talk in the supervised voice, with an adult nearby (a household rule). Some race questions are typed: a spelling word Lerni says, or blocks to count, graded by code. Their map grows on the educator's MentalMaps.


It assumes one household, a few students, one map per student. Students use an iPad or any browser on the home network or the family's tailnet. The admin tool (`lerni` in a terminal) is separate: the admin's own learning tool with its own data, plus `lerni student`, `lerni logs`, and `lerni feedback`.

## Context

```mermaid
flowchart LR
    student([Supervised student]) -- "types" --> ipad["iPad<br/>the conversation"]
    indep([Independent student]) -- "types, goals" --> idev["Own device<br/>Chat, My MentalMap, Settings"]
    educator([Educator]) -- "accounts, goals, feedback" --> edev["Phone or laptop<br/>Chat, the student's page, Settings"]
    subgraph home[Home network or tailnet only]
        ipad -- "HTTP, sign-in" --> server["Home server<br/>always-on Mac"]
        idev -- "HTTP, sign-in" --> server
        edev -- "HTTP, sign-in" --> server
        admin([Admin]) -- "lerni serve, lerni feedback" --> server
    end
    server -. "adapter: the admin's Claude account" .-> ai[Claude]
```

The app is reached on the home network or privately over Tailscale Serve ([away from home](reference/admin.md#away-from-home-tailscale)) and is never public, as macOS LaunchAgents (`lerni service`) that start at login and restart after a crash. It serves plain HTTP, or HTTPS when `lerni serve` gets `--cert` and `--key` (a certificate made with mkcert and installed once on each device; Version 2), and voice needs HTTPS on the same server, because browsers allow the microphone only over HTTPS ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)). Speech-to-text (whisper.cpp's `whisper-cli`) and text-to-speech (macOS `say`) run on the home server behind one adapter (`Speech`); what was heard enters the conversation like typing, as text to Claude.

## How a conversation grows the map

```mermaid
flowchart LR
    screen["Chat / conversation"] -- "1 question" --> convo["Conversations<br/>memory only"]
    maps[("Interest maps")] -- "2 map as information" --> convo
    convo -- "3 prompt" --> claude["Claude: answer<br/>(streamed)"]
    claude -- "4 answer" --> screen
    convo -. "5 the exchange" .-> tagger["Claude: tagger<br/>(small, background)"]
    tagger -. "6 interests, links, bridge" .-> check["Server checks"] --> maps
    edev["Tell Lerni box"] -- "ticked proposals" --> maps
```

1. The student sends a question.
2. The prompt is the persona for their kind, then their map as information (top interests with a few of their kinds, goals with notes, recent bridges), then the safety rules, always last.
3. Claude answers, streamed. It follows their curiosity and, every few exchanges, bridges toward one goal.
4. The answer is shown; the conversation stays in memory.
5. In the background, a small call gets this exchange, Lerni's previous message, and the map's entries (never the username).
6. It returns which entries the exchange was about, new interests, links, and whether a bridge happened. The server applies only the observations the [spec](../plans/specs/04-interest-map.md#the-agent) lists (people control goals), under one lock per map, and throws away a result that started before a person's edit. The exchange and what the tagger did go to the log. A failure is ignored.

## How a race works

1. **Pick:** up to 5 goals that are due (by their spacing boxes and subject areas), plus ideas due for review.
2. **Write and check:** the small model writes 15 questions at each goal's level, each with a goal, an interest to set it in (least used first, preferring one not yet bridged to that goal), a format, and a twist that the server dealt, with each goal's ideas from the last month and the cars in reach. The server drops repeats, set-asides, off-map goals, and a second car comparison, keeps the 10 most different, and a blind second call answers each one. Only questions it agrees with race; with too few after two tries, the race isn't ready and isn't counted.
3. **Hold:** checked questions wait in memory and on disk until their day ends (`ahead/`, since v4.6.1, so a restart keeps them): the day's races' worth, written by the night job at 09:00 (after the home internet's nightly outage; tried again every half hour until 12:00 if a call fails; a few races' worth at start-up), then topped up only when they run out.
4. **Answer:** each tap moves the cars; about 1 race in 4, question 4 is a bonus explained in the student's own words, graded by the small model.
5. **Record:** points, results (labels and numbers), the concept ledger with its review dates, and each goal's level. Question text never reaches disk; a worrying or unread bonus answer goes to the conversation log for the admin.

## Trust boundaries

- **The home network and the family's tailnet are the outer boundary:** no port forwarding, no Tailscale Funnel, never Gradio's public share links.
- **Everyone signs in** on our own sign-in page, and Gradio's `auth_dependency` re-checks the account on every request, so after an archive or password reset every device is refused at its next request (an answer already streaming finishes).
- **Every handler resolves the signed-in account on the server** and checks every id the page sends against it. Hiding a tab, a component, or an event (`api_visibility="private"`) is not protection. Nothing per-user is built into the page layout, because Gradio sends every signed-in browser the same config. Passwords travel over HTTPS when the server is started with `--cert` and `--key` ([admin reference](reference/admin.md#https-for-voice)).
- **Who can do what:**

  | Who | Can |
  |---|---|
  | Admin | Everything an educator can, plus run the server, read every file on it, add or recover accounts, and read feedback in the terminal |
  | Educator (an independent account with educator access) | Everything an independent student can, plus manage every account, set goals on and watch supervised students' maps, and leave feedback |
  | Independent student | Talk with Lerni; see their own map and set its goals; change their own account |
  | Supervised student | Talk with Lerni (a household rule keeps an adult nearby) |

  No educator screen shows an independent student's map. That is privacy by default, not a protection: the educator can reset a password and sign in as that student, and the admin can read every file.
- **Devices are a household rule:** a supervised student's iPad is signed in only as that student.
- **Outbound:** all calls go to Claude (Anthropic) through the admin's Claude account, behind an adapter: the answers, the tagger, the upload, the educator agent, race questions with their blind answer check, bonus grading, and the feedback themes (`lerni feedback --summary`). Race questions are written ahead, at server start, each morning, and sign-in, not only on a tap; each morning one more call suggests connections to try, goal suggestions, and goal steps (v3.44). A failed call logs its kind, never its text; an expired sign-in is shown to educators. No account details are added, and Claude Code keeps no transcript on the server (Anthropic's retention still applies). A supervised student's conversation through this consumer account is a choice the admin made for the household; an API key is not planned, revisit before anyone outside the family uses the app ([spec](../plans/specs/04-interest-map.md#supervised-students)). Version 1 has no automatic reply check; the adult nearby and the logs are the check.
- **Files:** uploads are read and deleted at once; maps, feedback, and logs are written only by the server. Gradio serves cached files to anyone signed in, so nothing private is ever served as a file: the map picture is inline.

## Who owns each kind of data

| Data | What it is | Owner | Where |
|---|---|---|---|
| Student accounts | Username, display name, kind, password hash, session version, educator flag, archived flag | Educator manages; an independent student changes their own name and password | `~/.lerni/student/students/` (built) |
| Interest map | Entries (name, other names it was called, interest or goal, notes, days, mentions, explained and bounce dates) and links (related, bridge, or kind of; a group's strength counts its kinds' days, worked out on read), plus removed items' history, resting items, and name pairs a person split | Educators for a supervised student; an independent student for their own | `~/.lerni/student/maps/<username>.json` (built) |
| Map journal | Every map change: who made it (the tagger, a person, Upload, the Tell Lerni box, the admin) and the items before and after, so any change can be undone and a map rebuilt | The server, at each map change; the admin reads and undoes with `lerni map` | `~/.lerni/student/maps/<username>.events.jsonl` |
| Conversation | The last 20 messages, one ongoing conversation per student | That student | Memory only; gone on New conversation or a server restart (built) |
| Conversation logs | Each exchange and what the tagger did with it | The admin reads them (`lerni logs`) | `~/.lerni/student/logs/<username>/<date>.jsonl`, kept for good (built) |
| Feedback | Date, who, which map, the note the educator ticked | The admin processes it | `~/.lerni/student/feedback.jsonl` (built) |
| Points | Balance, cars, today's races, recent award ids, and covered cars wanted and delivered (ids, numbers, and days) | The player; an educator reads a supervised student's | `~/.lerni/student/points/<username>.json` |
| Spelling words | The class list and Lerni's picks, their sentences, counts, mistake labels, and a level 1-6 (never what was typed) | The educator sets the list and removes words; the server, at each answer | `~/.lerni/student/spelling/<username>.json` |
| Pictures | Each player's picture tracks (blocks, money, ruler): level 1-6 and last few answers (numbers only) | The server, at each picture answer | `~/.lerni/student/pictures/<username>.json` |
| Audit | Each student's current audit batch: its id, day, and each row's number, question id, stratum, and chance (v4.24) | `lerni audit draw` | `~/.lerni/student/audit/<username>.json` |
| Duel | Each player's stat duel level 1-5 and answers since it last moved (numbers only; v4.23) | The server, at each duel answer | `~/.lerni/student/duel/<username>.json` |
| Reading | The educator's sources; each student's reading level, next kind, titles read, and describing-word counts (numbers); one passage written ahead | `lerni reading import`; the server, at each reading race | `~/.lerni/student/reading/` (`sources.json`, `<username>.json`, `ahead/<username>.json` until its day ends) |
| Writing | Each student's two writing prompts for today (deleted when the day ends), the next kind, and each paragraph's checklist as ✓ or not (numbers); the paragraph only in the conversation log | The server, at each reading and writing race | `~/.lerni/student/writing/<username>.json` |
| Race results | Each answer and finish, kept for good: day, goal id and name, concept, a question hash, level, attempt, right or wrong, seconds, place (never question text) | The server, at each answer; the educator sees this week per goal | `~/.lerni/student/results/<username>.jsonl` |
| Morning suggestions | Connections to try and goal suggestions with their state (waiting, in use, used, or not wanted), goal steps by goal id, the educator's last 5 notes on them, and each connection's shortlist rank and similarity, kept as numbers after it closes (labels and numbers; never a student's words) | The night job; a person's tick | `~/.lerni/student/suggestions/<username>.json` |
| Race concepts | Every idea race questions tested, kept for good: short labels under their goal's id, first and last dates, times asked and right, review due dates for missed ideas, and each goal's level by goal id (never question text) | The server, at each race start and answer | `~/.lerni/student/concepts/<username>.json` |
| Garage | Real cars: names, prices, stats, and cut-out pictures | The admin, by hand; players see them in Games (pictures only when signed in) | `~/.lerni/student/garage.json` and `cars/` (private: never in the repo) |
| Claude usage | Each Claude call's feature, model, tokens, seconds, whether it failed, and the plan's window shares after it (numbers only) | The adapter, at each call; the admin reads it in `lerni stats` | `~/.lerni/student/usage/<day>.jsonl`, kept for good |
| Nightly backups | A copy of the whole data folder but its keys and stats copy each night at 03:00, the newest 30 kept (same disk: covers bad changes and deploys, not a broken disk); `lerni backup restore` puts one back | `lerni backup` (a LaunchAgent) | `~/.lerni/backups/student/nightly-YYYY-MM-DD/` |
| Question ledger | Each race question's life as events: the writer's call (model, version, prompt, whole reply), written, dropped, shown, answered (the pick or the typing) (v4.17.3), each stat duel answer (`kind="duel"`, v4.23), and each audit pick and mark (`sampled`, `checked`, v4.24) | The race desk and the reading desk; `stats.sqlite` folds it | `~/.lerni/student/ledger/<username>/<date>.jsonl`, kept for good |
| Stats copy | The accounts, maps, results, concepts, and question ledger, in SQLite (`questions`: one row per race question); rebuilt whole by `lerni stats` and each night, never the source of truth, never backed up | The admin, read-only | `~/.lerni/student/stats.sqlite` |
| Race sounds | The roar, sputter, finish, and zoom clips (Pixabay; its licence forbids sharing the files) | The admin, by hand; played in races (served only when signed in) | `~/.lerni/student/sounds/` (private: never in the repo) |
| Sign-in | The signing secret; wrong-password delays | The app | `~/.lerni/student/secret.key`; delays in memory (built) |
| Admin data | The admin's own questions, concepts, and reviews | Admin | SQLite at `~/.lerni/lerni.db` (built) |

## Boundaries that must hold

If a change would break one of these, stop and ask.

1. **People decide goals; agents may propose them.** A goal and its notes are saved only from a person's tap, through the server: a signed-in educator for a supervised student, or an independent student for their own map. Claude's proposals (Upload, the Tell Lerni box, later the educator's Chat and suggestions) stay proposals until a person accepts them. The tagger can add interests, time, and links, never goals. Feedback is summarized, never acted on.
2. **Everything is kept on the home server** while only the family uses it (since v4.17.2), to learn from the data; never in the repo. Privacy is designed back in before Lerni leaves the home server. Saved: accounts; maps (short names drawn from the conversation, plus dates and links; a full map rests its least-seen interest, history and all, until it comes up again); feedback (an educator's own words and a summary); from Version 4, the checked bank.
3. **The safety rules come last** in every prompt, after the persona and the map, and live in code, not in the editable persona files. That's how the prompt is built, not a guarantee of what Claude says; the evals check it.
4. **Home network or tailnet only, never public.** See [trust boundaries](#trust-boundaries).
5. **Every request resolves the signed-in account on the server** by re-reading its record. A student never reaches another student's map or conversation, or an educator action.
6. **Outside services go behind an adapter**, with credentials as `env:VAR` references. Tests use fakes.
7. **The core never imports Gradio.** The core (`students`, `signin`, `jsonfiles`, `conversation`, `interests`, `tagging`, `logs`) uses only the standard library. Provider SDKs live only in `adapters/`; screens (`web/`) may import Gradio, an optional install. The student package never opens the admin tool's database.

## Codemap

Every code file, one line each: [code manifest](code-manifest.md).

- `src/lerni/student/`: `students.py` (accounts and passwords), `signin.py` (the signed cookie, who's signed in), `jsonfiles.py` (atomic JSON writes, reads that keep a broken file, and private folders), `conversation.py` (the prompt, in-memory conversations), `personas/` (one starting persona per kind of student), `interests.py` (the map, its rules, and its store), `tagging.py` (the tagger and the map keeper), `logs.py` (conversation logs, kept), `educator_agent.py` (the educator agent), `upload.py` (reading notes, checking and adding proposals), `points.py` (points and cars, each award once), `garage.py` (cartoon cars and the private garage file), `race.py` (race questions, rules, and the race desk), `concepts.py` (every idea asked and how it went, so questions don't repeat), `bank.py` (the checked bank), `batch.py` (a batch of questions to rate), `results.py` (each race answer and finish, as labels and numbers), `meaning.py` (race checks by meaning), `feedback.py` (educator feedback, summarized, never acted on), `service.py` (the LaunchAgents), `adapters/claude_code.py` (Claude through the Claude Code CLI, including the tagger; prototype), `adapters/llama_embed.py` (local embeddings for race checks by meaning).
- `src/lerni/student/web/`: the Gradio screens: `signin_page.py`, `main.py` (a ☰ menu of sections by role), `ask.py`, `maps.py` (My MentalMap), `educator.py` (MentalMaps), `mapdraw.py` (the inline SVG picture: general interests and goals, sized by days; linked items cluster, goals in the middle), `mapview.js` (tap an item to light its links and open it in the list; pinch to zoom), `mentallist.py` (the MentalMap list), `games.py` and `race.js` (Games: the race and the garage), `spelling.py` (Spelling), `accounts.py`.
- `src/lerni/cli.py`, `commands/`, `db.py`, `sm2.py`: the admin tool, plus `commands/student.py`, `commands/logs.py`, `commands/feedback.py`, and `commands/race.py` for the student app.
- `tests/`: pytest, fakes only. `plans/`: build plans and specs.

## Later versions

| Piece | Version | Seam to leave room for now |
|---|---|---|
| Local embeddings | 3 (built, v3.40) | `llama-embedding` run like `whisper-cli`, behind an adapter (`adapters/llama_embed.py`, [spec 10](../plans/specs/10-local-embeddings.md)); it drops race questions that reword an idea or touch a set-aside topic, keeps nothing, and never changes the map. Later uses build on it. |
| The checked bank | 4 | Questions and right answers per goal, saved as text only once an educator marks them ✓, rates them, or uploads them (boundary 2); never a student's words. They steer the question writer; races mix them in. |
| Suggested goals | 5 | Suggestions are shown for the educator to accept; they never become goals on their own (boundary 1). |
| Remembering preferences, recall | 6 | The map is the memory; recall questions come only from the checked bank, with recall attempts kept apart from discussion. |
| Without an educator present | 7 | Needs a safety review first: checked replies for supervised students and consent for sensitive subjects. |
