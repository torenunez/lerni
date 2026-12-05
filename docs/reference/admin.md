# Admin tool reference

The admin tool (the `lerni` command) runs in the terminal. Its current features test two learning mechanics: explaining an idea to find gaps, and returning to it later. It is available and maintained while the student app is built. This reference describes the checked implementation; it does not promise the parked AI, analytics, export, or native-app features.

## Daily use

After the [repository setup](../../README.md#setup), run:

```bash
lerni new                  # prompts for the question and explanation
lerni new --quick          # question and raw notes only
lerni today
lerni review               # due questions
lerni review <id>           # one question
lerni skip <id>             # tomorrow; SM-2 state unchanged
```

The full authoring flow collects raw notes, a simple explanation, gaps/questions, a refined explanation, and analogies. Add `--editor` to new, edit, snapshot, or review to use an external editor instead of inline input.

A review hides the previous answer while you explain from memory. If you report recall, choose grade 3–5. Otherwise, read the previous explanation, identify gaps, and choose 0–2. The grade is your assessment; the program does not judge correctness.

| Task | Command |
|---|---|
| Revise current answer in place | `lerni edit <id>` |
| Preserve an earlier version | `lerni snapshot <id>` |
| Inspect content or versions | `lerni show <id>`, `lerni history <id>` |
| Remove a question | `lerni delete <id>` |
| Browse or search | `lerni list`, `lerni list --due`, `lerni list --concept "Name"`, `lerni search "text"` |
| Organize | `lerni assign <id> "Concept"`, `lerni meta <id> --difficulty 3 --source "citation"` |
| Manage concepts | `lerni concept new "Name"`, `list`, `show <id>`, `delete <id>` |
| Link concepts | `lerni concept link "A" "B" --type prerequisite` |
| Remove links | `lerni concept unlink "A" "B"` |
| macOS notification | `lerni notify`, `lerni notify --setup` |

Concept subcommands share the `lerni concept` prefix. `notify --setup` prints scheduling instructions; it does not install a schedule. Use a command's `--help` for its options.

## Records and storage

The SQLite database is `~/.lerni/lerni.db`; optional settings are in `~/.lerni/config.toml`. The admin tool has no implemented AI runtime or cloud synchronization. These are the admin tool's records, separate from the student app's curriculum and learner observations.

- **Concept:** unique name, aliases, description, identifier, creation time.
- **ConceptEdge:** source concept, destination concept, relationship. `parent` points from a narrower concept to a broader one; `prerequisite` points from concept to prerequisite; `related` is interpreted bidirectionally.
- **Question:** prompt, optional concept, current answer, next review, schedule state, difficulty, references, timestamps.
- **Answer:** question, the five explanation fields, identifier, creation time. A snapshot adds a version; `edit` mutates the existing answer, so history is not strictly immutable.
- **Review:** question/answer references, scheduled/completed times, status, grade, attempted explanation, recall flag, gaps, notes. Status is pending, completed, or skipped. The AI-session field is unused.

The graph is intended to be acyclic; the current link command does not enforce cycle rejection. These links do not control the student app's activity order.

## Scheduling

SM-2 starts with easiness factor `EF = 2.5`, interval `0`, and repetitions `0`. New questions are due immediately. For grade `g` from 0 to 5:

```text
new_EF = max(1.3, EF + 0.1 - (5-g) * (0.08 + (5-g) * 0.02))
```

Grades below 3 reset repetitions to zero and schedule one day later. Successful reviews use intervals of one day, then six days, then `round(previous_interval * new_EF)`. Repetitions increase after success. The next review is calculated from the actual review time.

Grades mean blackout (0), recognition after seeing the answer (1), apparent ease after seeing it (2), difficult recall (3), hesitant recall (4), and perfect recall (5).

## Running the student app

`lerni serve` runs the student app on the home server (Version 1: sign-in; Chat, My MentalMap, and Settings for independent students; the student's page (named after them when there's one) and Games for educators, with Students inside Settings; Chat, full screen, and Games for a supervised student).

```bash
pip install -e ".[student]"                # once: installs Gradio
lerni serve                                 # binds 0.0.0.0:7860
```

- Every device opens `http://<home-server>:7860/` and signs in at `/signin`; the app itself is at `/app/`.
- **First start:** add the first educator on the home server, then that educator adds everyone else in **Settings → Students** (☰ menu):

  ```bash
  lerni student add USERNAME --name NAME --kind independent --educator   # asks for the password
  ```

  `lerni student list`, `lerni student reset-password USERNAME`, and `lerni student educator USERNAME [--off]` cover recovery.
- A supervised student's iPad is signed in only as that student. Try the app as yourself on your own device or in a private tab.
- Data lives in `~/.lerni/student/` (or `$LERNI_STUDENT_DATA`): `students/` (accounts, password hashes only), `secret.key` (signs the sign-in cookie; keep it private; deleting it signs everyone out), `maps/` (interest maps, with resting items), `logs/` (each exchange and race question, kept), `concepts/` (every race idea and how it went), `bank/` (rated questions and answer keys), `guidance/` (the educator's notes for questions), `ahead/` (today's questions written ahead, so a restart keeps them), and `feedback.jsonl`.
- `--port` changes the default port; `--host 127.0.0.1` keeps it on this computer only; `--label Development` marks a development server on every page. Startup prints the running version (number, branch, commit, date), and the sign-in page shows it at the bottom: check it there after updating.
- Run it with `lerni service` ("Running on its own" below), or in a Terminal window on the home server's own desktop; never inside `tmux` or over SSH: there macOS `say` makes empty audio, so answers show as text but are never spoken.
- It never touches the admin tool's database.
- **Claude** (Chat, the map's tagger, Upload, and the Tell Lerni box) turns on when the `claude` CLI is installed and logged in on this computer; it uses that Claude account, so there's no API key. `LERNI_CLAUDE_MODEL` picks the answering and upload model (default `claude-sonnet-5-5`), `LERNI_SUPERVISED_CHAT_MODEL` a supervised student's Chat (default `claude-sonnet-5-5`), `LERNI_TAGGER_MODEL` the tagger's (default `claude-haiku-5-5`). Startup prints whether it's on.
- **Claude usage:** Lerni shares the account's limits with the admin's own Claude use. Educators see a warning at 75% of the weekly limit or 80% of the 5-hour one, with the reset time; at 95%, or if a call ever uses paid extra usage, Lerni rests until the reset. Turn off extra usage on the Claude account too, so Lerni can never spend credits.
- **Points and Games:** each player's points, cars, today's races, and covered cars wanted and delivered are in `~/.lerni/student/points/<username>.json` (ids, numbers, and days). To give or take points, stop the server, edit `balance`, and start it again. A race writes and checks its questions with the small model, about ten short calls a day per player; 10 races a day. With voice on, each question reads itself, and a wrong answer's right answer is said, with `say` (no Claude call; memory only). Every idea a question tested, and how often it was right, is kept in `concepts/` (labels and counts only), so new questions ask about others; a broken one is renamed `<username>.broken-<time>.json` and a new one started (restore from it or a nightly copy). Each answer and finish is in `results/<username>.jsonl` (labels and numbers, kept for good). A blind second call checks each set's answers, and the server works out sums itself, so a question with a wrong key never races. **The bonus round:** now and then question 4 asks the student to explain an idea in their own words (typed or spoken); one more small call grades it (nailed 15 ⭐, partly 7, a real try 5), and the answer itself is never saved, except one that says the student is hurt or unsafe (that shows Chat's caring words) or one Lerni couldn't read: those go to the conversation logs (`lerni logs`), tagged `care` or `ungraded`. **Probes:** about once a race, question 2 or 3 tries a nearby idea not on the map; it never counts toward a goal, its results line has `probe`, and a tap on its topic after the race adds a `probe_tap` line and opens Chat with a fixed opener (no Claude call). A topic isn't probed again for 30 days.
- **Race sounds:** `roar.mp3`, `sputter.mp3`, `finish.mp3`, and `zoom.mp3` (a nailed bonus; the roar plays until it's there) in `~/.lerni/student/sounds/` (and `student-dev/`), served only to someone signed in; the race plays the first 1.5 s (the finish and zoom 2.5 s) of each. To swap one, copy any mp3 over it with the same name; the next race plays it. A missing clip is silent. Never commit them: they're Pixabay clips, and its licence forbids sharing the files.
- **Adding a real car:** cut it out of a side-on picture facing right with `swift scripts/lift_car.swift picture.png car.png [x y width height]` (the crop from the top-left), save it as WebP about 600 px wide in `~/.lerni/student/cars/`, and add it to `~/.lerni/student/garage.json`: `{"cars": [{"id", "name", "usd", "zero_to_60", "engine", "power_hp", "drive", "note", "picture", "top_speed_mph", "weight_lb", "year", "country"}]}`, with `usd` the US price when new; the last four (v4.19, the spec card) are optional, and one missing or not a number shows as "—". `"coming": true` covers a car until a delivery brings it: one arrives each Friday (`ARRIVAL_WEEKDAY` in `schedule.py`), the cheapest the student hearts ❤️, else the cheapest (v4.17); keys Lerni doesn't read, like a photo's `credit`, are kept but ignored. Its price is dollars ÷ 2,500, rounded to tens of ⭐, and its gas boost comes from the 0–60. Restart to load it, and copy both into `~/.lerni/student-dev/` so development matches. Keep these files out of the repo.
- `lerni logs [USERNAME]` shows the last 7 days of conversations and what the tagger did (including `same_as`, a name it joined to an item) (`--days N` for more; everything is kept); `lerni feedback` lists educators' feedback (`--summary` groups it, `done N` closes one).
- The question ledger (`~/.lerni/student/ledger/<username>/<date>.jsonl`, v4.17.3) keeps every race question's life: each writer call with its model, version, prompt, and whole reply; each question written (checked or doubted), dropped, shown, and answered, with the pick or what was typed. `lerni stats` folds it into `questions` (one row per question, with its `outcome`), `writes`, and `question_events`. `lerni ledger backfill` copies v4.17.2's race lines from the logs, once. Stat duel answers (v4.20) are `answered` events with `kind="duel"`; each player's duel level is in `duel/<username>.json`.
- The question audit (v4.24), weekly, in a Claude session (CLAUDE.md rule 5): `lerni audit draw <student>` prints about 10 numbered rows from the week's raced and doubted questions (up to 5 likely wrong, 3 more at random, 2 the blind check doubted; shuffled, so a row's group stays hidden), each pick's chance logged to the ledger. Reply by number, then `lerni audit mark <student> 3=bad:"why" 7=fix:"why" --rest ok`: ok goes into the checked bank as Good, bad and fix never race again. A batch counts once every row is marked (`mark` lists what's left; `--rest` never undoes an earlier mark). `lerni audit report` estimates the share of bad raced questions with a 95% range, how much more often the likely-wrong rows are bad, and how often the blind check's doubts were right. `--data` points any of them at another data folder.
- Evals (real Claude calls, run by hand when instructions or models change): `scripts/eval_tagger.py`, `scripts/eval_upload.py`, `scripts/eval_supervised.py`, `scripts/eval_voice.py`, `scripts/eval_educator.py`.

### Two environments

- **Production:** the home server, on `main`, port 7860, the real data folder (`~/.lerni/student/`). The family uses it; on the student's iPad, open it in Safari and use Share → Add to Home Screen.
- **Development:** the computer where changes are built, on a branch, port 7861, its own data folder and made-up test accounts, run with `lerni service install dev` ("Running on its own" below), so its address stays `https://` too (add accounts the same way: `LERNI_STUDENT_DATA=~/.lerni/student-dev lerni student add tester …`). Bookmark it on the admin's phone; it has its own sign-in, so both bookmarks stay signed in.
- Never point development at `~/.lerni/student/`, or test conversations land in the real maps and logs. Both use the admin's Claude account, so heavy testing uses the same plan.

### Updating the home server

The family uses whatever is on `main` while new features are built on branches. Production runs from its own checkout, so building never changes it, even on the same computer (once: `git worktree add -b production ~/lerni-prod origin/main`, then its own `.venv`). To put a merged change on the home server:

1. In the production checkout: `git pull`.
2. `.venv/bin/pip install -e ".[student]"` (only needed when a PR says dependencies or package files changed, but always safe).
3. `.venv/bin/lerni service restart prod` (install it once first: "Running on its own" below).

Caveats:

- A restart clears open conversations (they live in memory); accounts, maps, logs, feedback, and today's questions written ahead stay. Restart between sessions, not during one.
- Never run a branch as production; test branches as development ("Two environments" above).
- Each PR's Deploying section says whether it's safe to use yet and anything extra to do; if it says not yet, leave the server on the previous `main` (the merge can wait, or `git checkout <the previous merge>` on the server).

### Running on its own

Both servers run as macOS LaunchAgents: they start when the admin logs in (after a reboot too, once someone logs in) and restart within 30 seconds of a crash, whatever happens to a Terminal window. Install once, from each checkout, after stopping any copy running in a Terminal window (otherwise its port is taken):

- Production, in the production checkout: `.venv/bin/lerni service install prod --cert ~/.lerni/student/https.pem --key ~/.lerni/student/https-key.pem`.
- Development, in the development checkout: `.venv/bin/lerni service install dev` with the same `--cert` and `--key` (its data folder is `~/.lerni/student-dev`; it refuses production's).
- Install from a Terminal on this Mac, not over SSH: it saves this shell's PATH and its `LERNI_*` settings (the voice, the models; the data folder only from `--data`) for the server, says which it saved or dropped, and warns if `claude` or `whisper-cli` can't be found, or if production's checkout holds code that isn't on `main`. It refuses either server on the other's data folder or port. To change a setting, install again with the same `--cert` and `--key`; the last log is kept as `<name>.log.1`.
- Then `lerni service status` (running and answering?), `restart prod|dev` (after an update or a branch change; also starts a stopped one), `stop`, or `uninstall`. `install` and `restart` wait up to 75 seconds for the server to answer, and if it doesn't, show the end of its log. Output goes to `~/Library/Logs/lerni/<name>.log`; on restart a log over 5 MB moves to `<name>.log.1`.

### Job times

All in the home server's local time, set in `src/lerni/student/schedule.py`: change a time there and restart (the copy: also `lerni backup install` again).

| Job | When |
|---|---|
| Yesterday's held items deleted | 00:00 |
| The night job: bridges shortlisted by meaning, the morning plan, the day's races and first passage | 09:00, after the home internet's nightly outage; again every half hour until 12:00 if a call fails |
| The nightly copy, then the stats copy rebuilt | 03:00 |
| A few races' worth | At each start |

### Backups and undo

- **Nightly copies:** `lerni backup install` (once, in the production checkout) copies `~/.lerni/student` to `~/.lerni/backups/student/nightly-<date>/` every night at 03:00 and keeps the newest 30; `lerni backup run` copies now (`--to /Volumes/Drive/lerni` also copies to a drive: use an encrypted one, since the copy holds the logs and accounts); `lerni service status` shows the newest copy. They're on the same disk: they cover a bad change or deploy, not a broken disk. The copies leave out `secret.key`, `https-key.pem`, and the stats copy, and every data file is readable by the admin's account only.
- **Restore:** `lerni backup restore` lists the copies; `lerni backup restore nightly-<date>` (`--data` for development's) asks, stops the server using the folder, puts the copy back with today's keys and each account's current password and sign-ins (a reset or sign-out since the copy stays in effect; to change a password, use `lerni student reset-password`), keeps the replaced folder as `student.before-restore-<time>` (delete it when sure), and starts the server again. From a drive with no folder to replace, the first start makes a new `secret.key` (everyone signs in again); make the certificate again (HTTPS below).
- **Undo one map change:** `lerni map log USER` lists each change (number, when, who: the tagger, a person, Upload, the Tell Lerni box (shown as `educator chat`), Lerni sorting goals into areas (`lerni`), or the admin, and which items); `lerni map undo USER N` reverses one, as a new change, keeping what only grew since (new days, mentions, other names), and refuses when a later change renamed, removed, or regrouped the same items, when the map was replaced since (a rollback or a hand edit), or when the result would break the map's rules; then `lerni map rebuild USER --upto N` returns the whole map to just after change N. `lerni map rebuild USER` alone checks the journal still matches the map. All three are safe while the server runs. Undoing Lerni's sort leaves the goal with no area, so Lerni sorts it again on the next save; to keep a goal unsorted, Move it to Other.

### Numbers and queries

`lerni stats` rebuilds a read-only copy of the student data, then prints; it reads production's data unless `--data` says otherwise.

- `lerni stats`: one line per active student, over the last 4 weeks (`--weeks N`, or `--all`), then Claude use by feature for today and the last 7 days: calls, tokens, seconds, failures, and how far the 5-hour and weekly windows moved on each feature's calls (the usage meter, v4.12: `usage/<day>.jsonl`, numbers only, kept).
- `lerni stats USER`: right answers by area and week, the hardest goals (5+ answers), the ideas missed most, a Variety line (questions, distinct ideas, ideas asked before, and the formats and settings used), then probes, bonus answers, and typed questions (spelling, pictures) on their own lines. Weeks are whole, Monday first. The 95% range says how far to trust a percentage: with few answers it's wide. Those aren't in the percentages.
- `lerni stats --sql "SELECT goal, SUM(right), COUNT(*) FROM answers WHERE right IS NOT NULL AND probe IS NULL GROUP BY goal"`: any one query, tab-separated; a write is refused.
- The copy is `~/.lerni/student/stats.sqlite`, also rebuilt each night, so `sqlite3 -readonly` on it is at most a day old. Never edit it, and don't back it up: it's replaced whole.

| Table | One row per | Columns |
|---|---|---|
| `students` | account | `username`, `kind`, `educator`, `archived` |
| `entries` | goal or interest | `username`, `entry_id`, `kind`, `name`, `area`, `mentions`, `days`, `explained_days`, `state` (`active`, `resting`) |
| `answers` | answered question | `username`, `day`, `week`, `race`, `goal_id`, `goal`, `area`, `concept`, `question_hash`, `level`, `attempt`, `right`, `seconds`, `probe`, `bonus_tier` |
| `races` | finish | `username`, `day`, `week`, `race`, `place`, `points` |
| `probe_taps` | tap on a probe topic | `username`, `day`, `topic` |
| `concepts` | idea in the ledger | `username`, `goal_id`, `goal`, `concept`, `first`, `last`, `asked`, `right` |
| `goal_levels` | goal | `username`, `goal_id`, `level`, `box`, `due` |

`week` is that week's Monday. In `answers`, `goal` and `area` are today's, so a renamed goal keeps its rows; a goal no longer on the map keeps its old name under `Other`. A bonus answer has `bonus_tier` and no `right`. Older lines have no `level` or `attempt`. Conversations, feedback, goal notes, display names, and passwords are never in the copy.

### HTTPS (for voice)

iPad Safari allows the microphone only over HTTPS. Lerni uses its own certificate, made once with [mkcert](https://github.com/FiloSottile/mkcert) on the home server:

1. `brew install mkcert`. Its first run creates a small private certificate authority on this Mac; skip `mkcert -install`, which only makes this Mac trust it.
2. Make the server's certificate, naming every way devices reach it: `mkcert -cert-file ~/.lerni/student/https.pem -key-file ~/.lerni/student/https-key.pem <home-server>.local <its-IP> localhost`. The key stays on the home server; never copy it into the repo.
3. On each device (iPad, phones): send it the authority's certificate, `"$(mkcert -CAROOT)/rootCA.pem"` (AirDrop works), open it to install the profile (Settings → Profile Downloaded, or General → VPN & Device Management → Install), then turn on full trust (Settings → General → About → Certificate Trust Settings).
4. Install the service with `--cert ~/.lerni/student/https.pem --key ~/.lerni/student/https-key.pem` ("Running on its own" above) and open `https://<home-server>.local:7860/`.

Safari's saved password is for the old `http://` address; sign in once more and let it save again. Replace any bookmark or home-screen icon with the `https://` address (the old one stops working). If the server's IP changes, make the certificate again (step 2); a fixed address for the server in the router avoids that.

Once a device has signed in over HTTPS, keep serving HTTPS: if the server goes back to plain HTTP (started without `--cert`, or rolled back to a `main` from before HTTPS), that device may fail to sign in until its website data for the server is cleared (Safari: Settings → Apps → Safari → Advanced → Website Data).

### Away from home (Tailscale)

The family reaches Lerni from anywhere over [Tailscale Serve](https://tailscale.com/kb/1312/serve): private to the family's tailnet, never public. Never use Funnel or open a port on the router.

**Once, on the home server:**

1. Install the Tailscale app and sign in with the admin's account.
2. In the admin console's DNS page, turn on MagicDNS and HTTPS certificates.
3. Serve both environments (they stay on after a restart):

   ```bash
   tailscale serve --bg --https=443 https+insecure://localhost:7860    # production
   tailscale serve --bg --https=8443 https+insecure://localhost:7861   # development
   ```

   Tailscale holds a trusted certificate for the `.ts.net` name and forwards to Lerni's own HTTPS (`insecure`: it doesn't check the mkcert certificate, which is fine on the same computer).
4. Tag the home server `tag:server` (Machines → the server → Edit ACL tags).

**The access rules** (Access controls; [grants](https://tailscale.com/kb/1324/grants) deny anything not listed). Everyone in the tailnet (the admin, the educator) reaches both environments; the student's iPad only production:

```json
{
  "tagOwners": {"tag:server": ["autogroup:admin"], "tag:ipad": ["autogroup:admin"]},
  "grants": [
    {"src": ["autogroup:member"], "dst": ["tag:server"], "ip": ["tcp:443", "tcp:8443"]},
    {"src": ["tag:ipad"], "dst": ["tag:server"], "ip": ["tcp:443"]}
  ]
}
```

**Each device:** install Tailscale and sign in; invite the educator with their own login. Turn on VPN On Demand in the iOS app, so it connects by itself.

- **The student's iPad:** sign in with the admin's account, then tag it `tag:ipad` (as above), so it reaches only production.
- **Bookmarks:** production at `https://<home-server>.<tailnet>.ts.net/`, development at `…ts.net:8443/`; no certificate profile is needed. Replace the home-screen icon with the new address. Safari saves the password and sign-in again for the new address.
- **Check:** `tailscale status` lists each device and its tags; `tailscale serve status` shows both environments.
- The home Wi-Fi addresses (`.local`, above) keep working.

### Voice

Hold to talk needs HTTPS and two tools on the home server, run as commands (nothing else to keep running):

1. `brew install whisper.cpp` (speech to text), then its model, about 0.5 GB: `mkdir -p ~/.lerni/models && curl -L -o ~/.lerni/models/ggml-small.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin`. Another place: set `LERNI_WHISPER_MODEL`.
2. Lerni speaks with the Mac's own voice (`say`). To pick one, list them with `say -v '?'`, try one with `say -v NAME "Sharks are amazing swimmers!"`, and set `LERNI_SAY_VOICE=NAME`, then install the service again with its `--cert` and `--key` ("Running on its own"). Nicer voices download in System Settings → Accessibility → Spoken Content → System Voice.
3. Its log prints `Voice (hold to talk): on`, or `off` with the reason (the tools are missing, `say` makes no sound, or `say` failed, often a misspelled `LERNI_SAY_VOICE`). Check it with `.venv/bin/python scripts/eval_voice.py`.
4. On each device, so Safari stops asking for the microphone: on the Lerni page, the page menu in the address bar → Website Settings → Microphone → Allow.

If answers show but are never spoken, on every device: the server was started inside `tmux` or over SSH, where `say` makes no sound; startup then says voice is off. Run it with `lerni service` instead. (Whisper runs as fast under the service as in Terminal: about 0.75 s for a 6-second clip.)

Audio stays on the home server: each clip's temp file is deleted once it's heard, and spoken sentences are never saved.

### Race checks by meaning

Race questions that reword a recent idea, or touch a set-aside topic in other words, are dropped while they're written ([spec 10](../../plans/specs/10-local-embeddings.md)). A set-aside interest close to a goal or an area with goals (math beside Math) doesn't block those questions, though Chat still steers away from it. Nothing leaves the home server, and nothing is kept.

1. `brew install llama.cpp`, then the model, about 0.6 GB: `curl -L -o ~/.lerni/models/Qwen3-Embedding-0.6B-Q8_0.gguf https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/resolve/main/Qwen3-Embedding-0.6B-Q8_0.gguf`. `LERNI_EMBED_MODEL` names another file.
2. The log's start says `Race checks by meaning: on`, or `off` with the reason. Each question write logs `Race set: 15 written, 10 kept; dropped N repeats (N by meaning), N set aside, N car; N formats, N settings` (counts only). Each morning, and at start-up once a day, it logs `Morning plan: N connections, N goal suggestions, N goal's steps` per supervised student, or `Morning plan skipped` with the kind of error. Healthy sets show several formats and settings and few repeats; if `lerni stats` shows one setting leading by far, or many ideas asked before, tell Claude Code. To turn it off, rename the model file and restart.
3. To compare models again: `.venv/bin/python scripts/bakeoff_embeddings.py`.

### Spelling and blocks

Spelling and blocks are typed questions inside races (v4.11): every race has at least one of each kind available, and the spare questions go to the kind missed most lately or with the most due. A spelling word comes only with the voice: Lerni says it slowly with a sentence, the student types it, and code grades it. Pictures come for a player with a goal in the Math area, from three tracks, the one missed most first: blocks (a grid of an emoji matched to an interest, or squares) money (coins at their real sizes from the Mint's public-domain images in `web/coins/`, drawn bills, and making change; amounts typed like 1.35), and rulers (two-sided: centimeters on top, inches below; lengths typed like 1.5 or 1 1/2). Code grades the typed number; `pictures/<username>.json` holds each track's level 1-6 and last few answers (a v4.11 `blocks/` file is read once). A typed answer moves the cars like a choice, and the race pays as always. The educator types the class list on the student's page (Spelling, one word per line); it comes first, a new list replaces the old one, and earlier words stay in practice until learned. Lerni adds its own picks from the student's interests with one small-model call when fewer than 10 are left, and the educator can remove any word for good. Missed words come back the next day; a word right 4 times in a row (1, 3, 7, 14 days apart) is learned. Each player's words are in `spelling/<username>.json`: the words, their sentences, counts, mistake labels, and a level 1-6 for Lerni's picks; never what was typed. Eval: `scripts/eval_spelling.py`.

### Reading races

A day's 2nd race is a reading race, then every 3rd, when a passage is ready (written in the background after the 1st race; not again within an hour of a failed write). The passage sits above the track; its five questions are the kind of text (a tap), why (said or typed), a choice, sentences put in order (taps), and an open answer said or typed, graded by the small model, with one nudge for a bare noun. The level (1-6) moves after each reading race, checked by the Flesch–Kincaid grade in code. Sources come from the shortlist Sheet: save it as CSV and run `lerni reading import FILE.csv` on the home server (the ticked rows replace the list; `.gov` links are fetched when writing, so their facts come from the page). Until then, a built-in example (two fables, and pieces about the student's interests). The educator sees the level and last week's counts in the Reading and writing fold on the student's page; `lerni stats --user U` ends with the same lines. Eval: `scripts/eval_reading.py`.

### Writing races

The race right after the day's first reading race is a writing race: one paragraph, typed, to a prompt written with that passage (a response to it, or a creative one; they take turns; after a restart, the creative one). A 5-item checklist shows first; Check marks each ✓ or "not yet" (capitals and the sentence count by code, the rest by the small model), with one thing done well and one to try. The student may revise once (Check again) or tap Done; each ✓ moves the car like a right answer. Misspelled words appear in the student's Spelling fold as suggestions to tick and add. The paragraph goes only to the conversation logs (`lerni logs`). The educator sees the checklists in the Reading and writing fold; `lerni stats --user U` too. Eval: `scripts/eval_writing.py`.

### Rating questions in bulk

Ask Claude Code to "write a batch for rating" for a student. It runs `lerni race batch --user U --out FILE` (about 8 checked questions per goal, written on a copy of the data so nothing is recorded; it says the number of Claude calls first), makes a Google Sheet from the file in your account, and deletes the file. Rate each row Good, Needs a fix, or Bad (the dropdown beside Goal), with notes on what's wrong. Then ask Claude Code to read it back: it infers each row's problem from your notes (wrong answer, confusing, format doesn't fit, too easy, too hard, off the goal, unrealistic, or same as another), runs `lerni race labels FILE --user U` (good ones become examples for their goal; wrong ones are avoided and never race), deletes the file, and offers to delete the sheet. The file is a list of rows (`{"rows": [...]}`) with the sheet's headers as keys (Goal, Rating, Notes, Question, A, B, C, Right answer, Why, Interest, Format, id; plus the inferred Problem). `--goal NAME` (repeatable) writes for one goal only; `--data ~/.lerni/student-dev` works on development's data. Takes effect at the next question write; no restart.

### Checks on GitHub and secret scanning

Each pull request runs `.github/workflows/check.yml`: ruff on the Python files it changes, the tests marked `ci` (fakes only), and a gitleaks scan of its commits; each merge to `main` runs the tests and the scan again (the README's badge); every Monday (or by hand from the Actions tab) the scan covers the whole history. The commit gate still runs the full suite. To scan here: `gitleaks git --redact .`; a false positive goes in `.gitleaksignore` by its fingerprint. To block secrets before each commit too (optional, not set up): add `gitleaks git --pre-commit --redact --staged` to `.claude/hooks/quality-gate.sh`.

### If Claude stops working

Races say "The track needs a minute" and Chat says "Claude didn't answer". The log says why: `Claude call failed (chat): sign-in expired`, or the error's kind. Educators also see "Claude needs the admin to sign in again". For an expired sign-in, run `claude` in Terminal on the home server, then `/login`. The next call clears the line, with no restart.

## Maintenance

Open work is tracked in [todo.md](../todo.md#admin-tool-maintenance). Existing scheduling tests do not establish complete application coverage.

Implementation detail: [models](../../src/lerni/models.py), [database](../../src/lerni/db.py), [scheduler](../../src/lerni/sm2.py), [commands](../../src/lerni/commands).
