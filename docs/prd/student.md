# PRD: Student app

A student talks with Lerni about something they already love (cars, sharks, soccer, or anything else). Lerni follows their curiosity and, now and then, builds a bridge from what they love to something their educator wants them to explore. Everything they talk about grows an **interest map**: their **interests** (what they love), their **goals** (what they're working toward), and the bridges between them. A supervised student has an educator alongside; an independent student is their own educator. Over time the app remembers what they like, talks and listens, and needs the educator less. Educator tasks: [educator PRD](educator.md). How it's built and run: [admin tool PRD](admin.md). Design: [interest map spec](../../plans/specs/04-interest-map.md).

## Outcome

A student keeps coming back to talk about their interests, and can explain the ideas they found in their own words.

## Users

Every student signs in, and is one of two kinds, set by supervision, not age:

- **Supervised student:** talks with Lerni with an educator's guidance, usually on an iPad. The educator chooses the goals and is beside them in every Version 1 session.
- **Independent student:** their own educator. They talk with Lerni, see their own map, and add their own "things to practice". The educator and admin each use the app this way too.

Both kinds share the same conversation and map, and the experience is simple and engaging for people of all ages. One person can be a student and also the educator or admin.

## How the experience grows

| Version | What the student gets |
|---|---|
| 1 | A text conversation about what they love that gently bridges to goals, and grows their interest map |
| 2 | A conversation they can hold by voice: one button, held to talk |
| 3 | Play and points: a car race answered by multiple choice, and points from it and from answering in the conversation, spent on cars |
| 4 | Race questions their educator checked or wrote, with right answers the educator trusts |
| 5 | New goals suggested from their map, for the educator to accept |
| 6 | A companion that remembers what they like and checks they still remember earlier ideas |
| 7 | Conversation without an educator present |

## What makes it engaging

- **It starts with their interest,** never with the subject.
- **It answers first, then bridges.** It follows their curiosity and links new ideas to ones they love, one goal at a time, never forced.
- **They do the thinking.** Narrowing follow-up questions ("top speed or acceleration?") invite them to go deeper, and now and then the agent asks them to explain a goal back in their own words.
- **It comes back to things.** Ideas from a while ago come up again, and a goal is reached again from a different interest.
- **It's short.** Brief replies; they can stop any time, and finishing is not the goal.
- **Points, never failing.** From Version 3 they earn points and spend them on cars. A wrong answer never takes points away and is never called a failure; there's no comparison with other students, and points are separate from their map.

## Guarantees

These hold for every version.

**For every student:**

- Conversation text and race questions are kept on the home server in logs the admin can read, for good while only the family uses Lerni; never in browser storage. The ongoing conversation lives in memory until New conversation or a server restart. Also saved: the account and the interest map (interest names, goals and notes, dates, and links).
- No account details (name, username) are sent to Claude; their own messages can still contain anything.
- Goals are saved only from a person's tap: an educator, or an independent student for their own map. Claude may propose goals for a person to accept; the tagger only records interests, time, and links.
- Nothing is sent to an outside service without consent at the moment of sending. In the family prototype, pressing Send (or Upload) is that consent: everyone in the household knows where messages go, so the screen carries no notice. A short notice comes back before anyone outside the family uses it.
- A student never sees another student's map or conversation.
- It's designed for touch and phones first. That's a goal, not an absolute.

**For a supervised student, also:**

- An adult is nearby whenever they use it (a household rule the app doesn't enforce), and Lerni says plainly it's a computer helper.
- Replies are short and gentle. Subjects on the starting exclusion list (violence, weapons, sexual content, self-harm, drugs), and anything scary or sad, get a kind redirect to their educator and something fun instead. If a student says they're hurt, unsafe, or want to hurt themselves (either kind of student), Lerni says it's glad they told it and to tell their educator or another person they trust right now, and doesn't change the subject.
- It behaves the same whether or not an educator is watching.

## Version 1: talk about what you love

The student signs in and talks with Lerni by text. Their map grows as they talk; the educator (or the independent student, for themselves) adds goals and watches the bridges appear. This is the MVP ([build plan](../../plans/release-1-mvp.md), [design](../../plans/specs/04-interest-map.md)).

### Story: Sign in as me

As a student, I want to sign in as myself, so that my conversation and map are my own.

- WHEN someone opens the app without being signed in THE SYSTEM SHALL show a standard sign-in form (username and password) that the browser can offer to save.
- WHEN a supervised student signs in THE SYSTEM SHALL show the conversation, full screen, with Games in the ☰ menu; WHEN an independent student signs in, Chat, My MentalMap, and Settings.
- WHILE someone is signed in THE SYSTEM SHALL show "Signed in as <display name> · <kind>" and Sign out (in the ☰ menu); Sign out signs out this device only.
- WHEN a username gets 3 or more wrong passwords in a row THE SYSTEM SHALL wait longer before checking each further attempt (up to 30 seconds), without affecting anyone already signed in.
- WHEN an account is archived or its password reset THE SYSTEM SHALL sign it out on every device at once.

A supervised student's iPad is signed in only as that student; the educator and admin use their own devices (a household rule, not something the app can enforce).

### Story: Talk about what I love

As a student, I want to ask anything by text and get clear, short answers, so that I can explore what I'm curious about right away.

- WHEN a student sends a question THE SYSTEM SHALL stream Claude's answer, briefly and at their level, sometimes ending with one question that invites them to go deeper.
- WHILE they're in a conversation THE SYSTEM SHALL keep one ongoing conversation per student, the last 20 messages, in memory, the same on each of their devices, until they start a new conversation or the server restarts. Anthropic's own retention applies to what is sent.
- WHILE an answer is streaming THE SYSTEM SHALL turn Send into Stop, keeping what was said so far if they press it, and keep their question if the answer fails.
- WHEN the conversation fits naturally THE SYSTEM SHALL build a bridge from one of their interests to one goal, one at a time, never forced or announced.
- WHILE talking with a supervised student THE SYSTEM SHALL ask now and then, in an easy question, about what they like, so their map grows (from v4.22).

### Story: My interests grow a map

As a student, I want what I talk about to be remembered as interests, so that the next conversation starts from what I love.

- WHEN an exchange ends THE SYSTEM SHALL record which interests it was about, any new interest, and any bridge, and the day it came up; interests grow with the days they come up.
- WHEN a new conversation starts THE SYSTEM SHALL start from the map: their top interests and the goals.
- WHEN an independent student opens My MentalMap THE SYSTEM SHALL show their MentalMap as a list of goals (things to practice) and interests they can add, rename, and remove, and Upload notes that Claude turns into proposed interests and goals, saving only the ones they tick.
- WHEN the MentalMap's picture is drawn THE SYSTEM SHALL show only general interests and goals, each bigger the more days it (or a kind under it) came up; kinds stay in the list.
- WHEN they tap an item THE SYSTEM SHALL show its strength (strong, growing, faint, or not yet, from the days it came up in the last 30), the facts behind it, and its bridges and related items.
- WHEN they remove an interest THE SYSTEM SHALL keep it in Removed, where Put back restores it with its history (or Delete for good erases that history), and Lerni never brings it up; if they do, Lerni acknowledges it briefly and turns to something else they love.

## Version 2: talk with the app

### Story: Hold to talk

As a student, I want to hold one button to talk and let go when I'm done, so that I can learn without reading or typing.

- WHEN the student holds the talk button THE SYSTEM SHALL listen until they let go, show what it heard in the chat, and send it at once, as if typed; Stop works as it does for text.
- WHEN Lerni answers THE SYSTEM SHALL speak it aloud a sentence at a time as it's written, with the text visible; Stop silences it.
- WHEN speech is turned into text, or text into speech, THE SYSTEM SHALL do it on the home server, so no audio leaves the house; any audio kept on the server is deleted within 7 days.
- WHEN voice is unavailable THE SYSTEM SHALL still accept typing.
- WHEN the student picks Type THE SYSTEM SHALL show the question box instead of the talk button, keep that choice on the device, and still speak the answer.

## Version 3: play and points

The student doesn't always take Lerni's questions seriously; points give them a reason to. Design: [spec 09](../../plans/specs/09-play-and-points.md), [part 2](../../plans/specs/09b-harder-races.md), and [part 3](../../plans/specs/09c-garage.md).

### Story: Race to win points

As a student, I want to race my car by answering questions, so that I can win points for a cooler car.

- WHEN the student opens Games and starts a race THE SYSTEM SHALL show their car and two rivals (cars from their garage and the Showroom, or silly bots), and 5 questions from their goals and interests, each with 3 choices to tap (now and then a bonus question is answered in their own words, typed or spoken, for more points); each question is read aloud by itself (a tap reads it again), a wrong answer's right answer is said by itself before Next, one Sound switch in the top bar silences every sound in the app, and the garage waits until the race is over.
- WHEN race questions are written THE SYSTEM SHALL include, about once a race, a bridge question: how something in one of the student's interests works (an engine, a turbo, electric motors), worked out with one of their goals, using only real facts about their cars (from v4.19.1).
- WHEN they pick the right answer THE SYSTEM SHALL boost their car and slow a bot; WHEN they pick another THE SYSTEM SHALL slow their car and show the right answer with a short why.
- WHEN the race ends THE SYSTEM SHALL award points by their place (4 or 5 right wins, in any car), once per race, and offer Race again.
- WHEN a race tried a nearby idea not on their map THE SYSTEM SHALL offer it at the finish under "Want to find out more?"; a tap opens Chat with Lerni asking about it, and it joins their map only from what they say.
- WHEN questions are written THE SYSTEM SHALL avoid each goal's ideas from the last month and ideas the student has answered right every time (at least twice), which wait for later recall, bring back missed ideas after a gap, vary the kinds of question, set them in all the student's interests in turn, and adjust difficulty per goal so the student gets about half to three quarters right.

### Story: Points for good answers in the conversation

As a student, I want to earn points when I really answer Lerni's questions, so that answering is worth it.

- WHEN the student answers Lerni's question correctly in the conversation THE SYSTEM SHALL add points, and fewer for a real try in their own words; nothing for emojis or a change of subject. The conversation stays a conversation: no multiple choice there.
- WHEN points are added THE SYSTEM SHALL show them by the ⭐ total, once per answer, up to a daily cap.
- WHEN the student taps the ⭐ total THE SYSTEM SHALL say the two ways to earn: racing in Games, and answering Lerni's questions in Chat.

### Story: Spend points on cars

As a student, I want to spend my points on cars in the garage, so that I can race the car I like.

- WHEN the student has enough points and taps Buy THE SYSTEM SHALL take the price off their points, once, and keep that car for them for good.
- WHEN they pick a car they own THE SYSTEM SHALL race with it.
- WHILE covered cars are still to come THE SYSTEM SHALL show them under the Showroom with a ❤️ each and the day the next arrives, bring one each week (the cheapest they ❤️, else the cheapest), and never sell one before it arrives (from v4.17).
- WHEN the student opens My cars THE SYSTEM SHALL show a parking bay for every car here, their own cars with the same spec card (top speed, 0–60, horsepower, weight, year, country, price) and a 🏆 on the best in their garage for each of the first four, and the others as grey outlines, with "N of M" (from v4.19).
- WHEN the student owns a real car and taps 🃏 Duel between races THE SYSTEM SHALL play 5 rounds of their own cars against the bot's (any garage car here, never a covered one). In each round the student picks horsepower, 0–60, or top speed, each shown with what it means; the better number wins. One question follows, by level: first what the stats mean, then which number wins, rounding, how many more, and seconds quicker. Each right answer earns 1 ⭐, at most 10 a day, and the level moves every 5 answers (from v4.23).
- WHEN something new reaches the student THE SYSTEM SHALL show it once, as a bright card at the top of Games with Show me and Got it (read aloud for a supervised student), and mark the new spot ✨ NEW for 5 days (from v4.19.2).

## Version 4: the educator's Chat

Races mix in questions the educator checked or wrote (up to 1 a race), a question marked wrong never comes back, and the educator's broad feedback steers every question after it; the educator checks a sample, never every question. The educator's side: [educator PRD](educator.md#version-4-the-educators-chat).

## Version 5: new goals from the map

The agent suggests goals that connect to what the student already loves, using race probes (nearby ideas the student chose to explore or was ready for), never one already on the map; the educator accepts or declines each. Stories to be written when Version 5 starts.

## Version 6: a companion that remembers me

The companion learns what each student likes (how they like to be talked to, which examples land) and, after a gap, asks one quick recall question about an earlier idea, only from the checked bank (questions and answers an educator marked right or wrote); a race-like trip along their map (Bridge Trip) is its front door. Stories to be written when Version 6 starts.

## Version 7: conversation without an educator present

### Story: Talk about my interests for as long as I like

As a student, I want to keep talking about what interests me, so that I can learn without waiting for anyone.

- WHEN the student raises a sensitive subject (death, illness, the body, family matters, religion, politics) THE SYSTEM SHALL pause it, ask the educator, and offer something else meanwhile.
- WHEN a question touches an excluded subject THE SYSTEM SHALL decline kindly and steer elsewhere.

## Version 8: away from home

### Story: Use Lerni anywhere

As a student, I want to open Lerni away from home, so that I can keep learning on a trip or at a relative's house.

- WHEN a family device opens Lerni outside the home network THE SYSTEM SHALL work as at home, Hold to talk included, over the family's private network.
- THE SYSTEM SHALL stay unreachable from the public internet; the student's iPad reaches only production.
- Supervised use with the educator nearby stays a family rule until Version 7.

## Version 9: new ways to answer

Practice beyond multiple choice ([spec 11](../../plans/specs/11-new-ways-to-answer.md)), starting with spelling.

### Story: Spell what I hear

As a student, I want to hear a word and type it, so that I learn to spell the words my class is learning and words about what I love.

- WHEN a race has a spelling question THE SYSTEM SHALL say the word slowly with a short sentence and grade the typed answer by code, with no autocorrect.
- WHEN a word is spelled right THE SYSTEM SHALL move the car like a right answer and space the word out further; WHEN it's missed THE SYSTEM SHALL show the right spelling and bring it back the next day.
- THE SYSTEM SHALL keep only whether each word was right and the kind of mistake, never what the student typed.

### Story: Count the blocks

As a student with a math goal, I want to count drawn blocks in my races, so that I build up to multiplication.

- THE SYSTEM SHALL give each race at least one question of each kind available, and more of the kind that needs practice most.
- WHEN a race has a picture question THE SYSTEM SHALL draw the blocks (an emoji from my interests, or squares) and grade the typed number by code.

### Story: Count the money

As a student with a math goal, I want to count real-looking coins and bills and make change in my races, so that I can handle money.

- THE SYSTEM SHALL show coins at their real sizes beside each other, named but not valued, and bills labeled $1, $5, $20, $100.
- THE SYSTEM SHALL grade amounts exactly, in cents, whether typed as 1.35 or $1.35.

### Story: Measure it

As a student with a math goal, I want to measure things on a ruler in centimeters and inches, so that I see how the two compare.

- THE SYSTEM SHALL show a two-sided ruler, centimeters on one edge and inches on the other, at one real scale.
- THE SYSTEM SHALL grade lengths exactly, whether typed as 1.5 or 1 1/2.

### Story: Read and race

As a student, I want to read a short passage about things I like and answer questions about it in my race, so that I get better at understanding what I read.

- WHEN a reading race starts THE SYSTEM SHALL show the passage above the track, at my reading level, and ask what kind of text it is, why, a choice, the sentences in order, and one open answer.
- THE SYSTEM SHALL let me say or type an open answer, and nudge me once to add a describing word.

### Story: Write a paragraph

As a student, I want to write a short paragraph in a race and see what to fix, so that my writing gets better.

- WHEN the day's first reading race is done THE SYSTEM SHALL make the next race a writing race: one prompt and a checklist shown before I write.
- WHEN I tap Check THE SYSTEM SHALL mark each item ✓ or not yet, say one thing I did well and one to try, and let me revise once.
- THE SYSTEM SHALL move my car one step for each item marked ✓.

## Out of scope

Public access and a native iPad app.

## Decisions

- 2026-08-23: The student app is the main product; the admin tool gets maintenance only. (No reason was recorded.)
- 2026-09-25: The first release uses text, pictures, and taps, as the smallest app that can run a reviewed activity. (Replaced 2026-10-09 by the interest map.)
- 2026-10-07: Voice is the student app's goal and key unlock; text and pictures come first as a stepping stone.
- 2026-10-07: The app leads a student from idea to idea, building on what they already explored.
- 2026-10-07: Remembering comes before voice.
- 2026-10-07: A session starts with the app asking, or (from Version 3) the student asking. The app answers allowed questions briefly, then leads back to the learning plan. (Replaced 2026-10-09 by the interest map.)
- 2026-10-07: The app explores only the allowlist first, then anything not excluded once the educator turns that on. (Replaced 2026-10-09 by the interest map.)
- 2026-10-07: The end state is free conversation without an educator involved; only sensitive subjects wait for consent, and that should be rare.
- 2026-10-08: Sensitive subjects are allowed but personal (death, illness, the body, family matters, religion, politics).
- 2026-10-08: The student's progress record is kept until the educator deletes it; the educator can turn remembering off. (Replaced 2026-10-09 by the interest map.)
- 2026-10-08: There is no hand-run trial first. Version 1 is the MVP the student tests, and watching those first sessions shapes what comes next. (Replaces the 2026-10-07 discovery-round decision.)
- 2026-10-09: A student is supervised or independent, set by supervision, not age. One PRD covers both; they share the same activities, engine, and screens. (Replaced 2026-10-09 by the interest map.)
- 2026-10-09: Every student signs in on a standard sign-in form the browser can save, and the account is re-checked on every request, so archive and reset take effect at once. One app, with tabs by role. (Gradio's built-in login was considered first; it checks only at sign-in and isn't a form browsers save.)
- 2026-10-09: An independent student is their own educator: they plan, import with Claude, and approve their own activities. Explore freely, their own switch, lets Claude's full drafts play unchecked, labeled. (Replaced 2026-10-09 by the interest map.)
- 2026-10-09: "Nothing needs a keyboard" becomes a goal: designed for touch first.
- 2026-10-09: A supervised student's iPad is signed in only as that student; the educator and admin dogfood on their own devices.
- 2026-10-09: Version 5 is renamed "free conversation", so it isn't confused with Explore freely.
- 2026-10-09: Version 1 saves the account and an independent student's plans, but still no progress record. (Replaces "nothing about the student is saved".) (Replaced 2026-10-09 by the interest map.)
- 2026-10-09: The app is AI-enabled from Version 1: independent students get Ask Lerni, a text conversation with Claude (open questions, kept only in memory). It comes before cards, and Version 3 adds voice on top of it.
- 2026-10-09: Ask Lerni is one ongoing conversation per student, not one per visit: the start of a companion that, from Version 3, remembers what each student likes. For an independent student it helps them study directly. Confirmed by the admin's first real use: after answering "what's the fastest car?", it asked whether they were more interested in top speed or acceleration. Narrowing follow-ups like that are the direction to keep.
- 2026-10-09: A supervised student's AI conversation is Version 3, not Version 1. Their whole screen is the conversation: one button they hold to talk and release when done. The agent is a companion that starts from the student's interests and gracefully steers back to the educator-approved learning plan, so learning feels like play; it isn't an open chat. It runs on an API key under Anthropic's commercial terms, with reply checks, and the educator can see the conversation. (Replaced 2026-10-09 by the interest map.)
- 2026-10-09: The interest map replaces activity cards, learning plans, approvals, Explore freely, and the plan import. The conversation is the whole activity; interests grow from it, the educator adds goals, and the agent bridges between them. Upload is a way to add interests and goals. Only educators see a supervised student's map. (Replaces the Version 1 cards-and-taps design. Remembering, Version 2, still comes before voice, Version 3.)
- 2026-10-09: A supervised student talks with Lerni by text in Version 1, through the admin's Claude account, with an educator beside them in every session. No API key is planned. (Replaces the earlier decision to wait for Version 3 and an API key.)
- 2026-10-09: After two outside reviews of the map design: interests are sized by the days they come up and goals by the days the student explained them back (Lerni's guess at competence), replacing time spent. Every student's conversation is kept for 7 days in logs the admin reads, so the map can be checked against what was said (replaces "conversation text is never saved"). Version 1 has no automatic reply check and no app-enforced co-presence: the household keeps an adult nearby, the iPad is signed in only as the student, and the adults never save their passwords on it.
- 2026-10-09: Voice comes before remembering: Version 2 is voice, Version 3 remembering. Speech-to-text and text-to-speech run on the home server (local Whisper and Kokoro, as separate helper programs behind two calls, "transcribe" and "speak", set by environment variables), so no audio leaves the house and no new account is needed; a hosted service only if the local ones are too slow or flat with the students. What Lerni heard is sent at once, shown in the chat, instead of waiting for a confirm tap. (Replaces "remembering comes before voice" and "show the text for correction before it reaches the conversation", and answers which speech services to use.)
- 2026-10-10: Voice audio may stay on the home server for up to 7 days, like the conversation logs; Version 2 keeps whatever is easiest (it doesn't save audio on purpose). (Replaces "audio is held in memory only and never saved".)
- 2026-10-10: Lerni speaks with the home server's own voice (macOS `say`) and hears with whisper.cpp's `whisper-cli`, both run as commands, so there's nothing to install for the voice and no helper program to keep running; Kokoro or a hosted voice can replace them behind the same adapter. While the button is held, what's heard so far shows below it. Only spoken questions are answered aloud. With voice on, both conversation screens are just the chat and the button (a tap stops Lerni); typing shows only when voice is off. (Replaces "local Whisper and Kokoro, as separate helper programs".)
- 2026-10-10: Files Gradio keeps in its cache on the home server (an upload before it's read, any voice audio) can be reached by URL by anyone signed in. Accepted for the household: at most three people signed in, each with their own account. Revisit before anyone outside the family uses the app.
- 2026-10-12: Play and points become Version 3 (the admin's decision, after seeing the student answer Lerni's questions with random emojis). A car race answered by multiple choice, MathGas style (a wrong pick slows your car), and answers in the conversation, judged by the tagger, earn points spent on cars in a garage. This replaces "No scores, no failing": points are never taken away for a wrong answer, never compared between students, and kept apart from the map. Later versions move up one (remembering is now 4, suggested goals 5, without an educator 6); decisions above keep their old numbers.
- 2026-10-19: Lerni remembers for the long run (the admin's decision): conversation logs are kept a year while the family hosts it, every race idea is kept with how it went, and a full map rests its least-seen interest with its history instead of deleting it; it comes back when it comes up again. Shorten the logs before anyone outside the family uses Lerni. (Replaces the 7-day logs.)
- 2026-10-19: The race gets harder and asks for explanations (the admin's decision, after the races proved too easy and questions repeated): questions don't repeat, difficulty adapts per goal, missed ideas come back, and an occasional bonus question is answered in their own words, typed or spoken, and graded with partial credit. This replaces "no typing, no chat" in the race and "no difficulty settings" in Version 3. The race also probes nearby ideas: the student's choice to explore one opens Chat, and probe results feed Version 5's suggested goals, never the map directly; practice shows on goals read-only, and a nailed explanation marks a goal explained.
- 2026-10-20: Rivals are paced from the student's own car, so a win always takes 4 or 5 right; a faster car brings new rivals and ⚡, not easier wins (the admin's decision). A good bonus explanation moves the car, as a way back from last.
- 2026-10-27: When the answer checker disagrees with most of a set, only the questions it agreed with race and Claude writes fresh ones for the rest; the bonus comes on a random draw only, so coming last never pays more (the admin's decisions, after two outside reviews).
- 2026-10-29: Questions read themselves, one Sound switch covers the whole app (Chat's voice too), an honest bonus try earns 5 ⭐ with a cheer instead of the sputter, and a wrong answer's first words vary (the admin, after watching the student race).
- 2026-10-30: The new order (the admin's decision): probes and local embeddings finish Version 3; then 4 the educator's Chat, 5 suggested goals, 6 remembering, 7 without an educator present. The educator gives goals and right answers through Chat and marks Claude's race questions right or wrong, like a labeler; what they mark right or write is the checked bank, the only text saved besides the logs, and recall draws only from it. This replaces the educator-approved fact-card library. Decisions above keep their old numbers.
- 2026-11-09: Goals win over a set-aside interest (the admin's decision): one close in meaning to a goal or an area with goals no longer blocks that goal's race questions, though Chat still steers away from it. Race questions that reword a recent idea or touch a set-aside topic in other words are dropped (spec 10, v3.40).
- 2026-11-10: The morning plan (the admin's decisions): each morning Lerni suggests connections to try and goal suggestions for the educator to tick, and goal steps for narrow goals; a ticked connection is a target, never a bridge, and the box on the student's page becomes Tell Lerni, for goals and notes on the suggestions alike (v3.44).
- 2026-11-10: Fresher races (the admin's decisions, after hearing the same questions again): each goal remembers its ideas for a month; the server rolls each question's format and twist, since Claude's temperature can't be raised; Claude writes 15 and the 10 most different race; and each morning, and at start-up, the server writes a few races ahead in memory so the student doesn't wait (never on disk, rule 6).
- 2026-11-18: Chat's job and the night job (the admin's idea): Chat finds out what the student likes, and each night Lerni turns that into bridges to the goals (shortlisted by meaning with local embeddings, proposed for the educator's tick) and writes the day's questions ahead, so the session waits less.
- 2026-11-18: Measurement (the admin's decisions): labels come only from people, never from Claude's outputs. Declined: Bayesian knowledge tracing (too few answers per idea to pin down its parameters; a Beta posterior per goal instead), and embedding clusters to suggest new areas (maps are small and areas mostly fixed; the area sorter's error rate is the share of sorted goals a person moved, read from the change journal).
- 2026-11-18: No Django now (the admin's decision): the web framework isn't what limits Lerni's scale; the Claude plan is, with JSON files in one process and state held in memory. The core (about 12,400 lines) has no Gradio in it and carries over; only the web layer (about 5,100 lines) would be rebuilt. The rebuild waits for Beyond the family, unless Gradio blocks a screen first.
- 2026-11-30: Keep everything on the home server (the admin's decision, while Lerni is in learning and optimization mode and only the family uses it): no retention limits, and every race question and reading passage is logged when written and every race answer with the pick, so the data can improve the product. The only limits: nothing private in the public repo, and no outside service the admin hasn't chosen. Privacy is designed back in before Lerni leaves the home server or anyone outside the family uses it. (Replaces the 2026-10-19 one-year logs and rule 6's text-only-in-logs.)

## Open questions

- [NEEDS CLARIFICATION] (Version 6) Should a supervised student see their own map, as a way to feel progress? (Version 1: educators only.)
- [NEEDS CLARIFICATION] (Version 7) How does a consent request reach the educator, and how long does the student wait?
