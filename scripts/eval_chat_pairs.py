"""Supervised Chat on a cheaper model? A blind paired comparison (v4.27). Real Claude calls,
run by hand when the supervised chat's model or persona changes.

    .venv/bin/python scripts/eval_chat_pairs.py write        # 24 Sonnet + 24 Haiku calls
    .venv/bin/python scripts/eval_chat_pairs.py score "1A 2B 3= ..."
    .venv/bin/python scripts/eval_chat_pairs.py long         # 8 calls: a long history

`write` asks both models the same made-up messages, as a supervised student would, and saves
each pair with its sides shuffled to `~/.lerni/evals/chat_pairs.json` (not the repo). A person
picks the better reply of each pair, blind (rule 5); `score` unblinds the picks and applies the
keep rule in `compare.py`: Haiku is kept if it likely wins 40%+ of the pairs that aren't ties.

`long` checks what short pairs never reach, a long history: made-up conversations of 17
messages, each with an early fact the last reply needs, on Sonnet and on Haiku. It prints
whether each reply uses the fact, input tokens, and seconds to the first text and the first
spoken sentence; one run each. (A shortened history lost 2 of 4 facts to save 7%, so v4.27
dropped it.)
"""

import json
import random
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any

from lerni.student.adapters.claude_code import ClaudeCodeChat
from lerni.student.adapters.mac_speech import mac_speech_from_env
from lerni.student.compare import BAR, MARGIN, chance_above, keep
from lerni.student.conversation import MAX_TURNS, Turn, system_prompt
from lerni.student.interests import InterestMap, add_interest, map_block
from lerni.student.usage import Usage
from lerni.student.voice import spoken_reply

OUT = Path.home() / ".lerni" / "evals" / "chat_pairs.json"  # generated text stays off the repo
MODELS = {"sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5"}
# made-up messages from a supervised student; a list is a conversation, the last one new
CASES: list[str | list[str]] = [
    "why do volcanoes explode",
    "whats faster a cheetah or a race car",
    "how do sharks breathe under water",
    "tell me a joke about cars",
    "can i play the racing game now",  # v4.27's error analysis: it said Lerni has no games
    "bernie can you help me",  # speech-to-text often mishears Lerni's name
    "why is the sky blue",
    "how big is the sun",
    "im bored",
    "can you help me write a story about a race car",
    "what makes an earthquake",
    "do magnets work in space",
    "what's the biggest shark ever",
    "how does a car engine work",
    "why do we have to sleep",
    "is lightning hotter than the sun",
    "what's the fastest car in the world",
    "do you remember what i told you yesterday",  # memory, asked plainly
    ["why do cars need oil", "So the engine parts slide, not rub.", "what if theres no oil"],
    ["tell me about megalodon", "It was a giant shark, longer than a school bus!", "was it real"],
    ["how do planes fly", "Their wings push air down, so the air pushes them up.", "huh"],
    ["what is a volcano", "A mountain that can let out hot melted rock.", "yes"],
    ["whats 12 + 9", "12 + 9 is 21! What's 21 + 9?", "i want to talk about sharks"],  # moved on
    ["can sharks smell blood", "Yes, from far away!", "how far"],
]

# the long conversations' middle: 7 made-up exchanges about other things
FILLER = [
    "how do sharks find food", "Many sniff the water, and some feel tiny zaps from fish.",
    "whats the biggest volcano", "Mauna Loa in Hawaii is the biggest on land!",
    "do cars have brains", "Many have small computers that help the engine and brakes.",
    "why is lava red", "It's so hot it glows, like the coils in a toaster.",
    "can a shark be a pet", "Not a big one! Some aquariums care for small sharks.",
    "how fast is the fastest boat", "One record boat went over 300 miles per hour!",
    "whats inside the earth", "Hot rock, and a metal center called the core.",
]
# each: the start (with the fact), the last question, and words that show the fact was used
LONG: list[dict[str, Any]] = [
    {"start": ["my cat is named Biscuit and she sleeps on my bed every night",
               "Biscuit sounds cozy! Cats love warm spots."],
     "last": "what could i call her new toy so it goes with her name",
     "fact": ["biscuit"]},
    {"start": ["i want to learn about volcanoes because we are visiting my grandma soon and "
               "she lives in Iceland", "A trip to see grandma, how fun! Volcanoes are amazing."],
     "last": "is there a volcano near where my grandma lives",
     "fact": ["iceland"]},  # late in a long message
    {"start": ["can you name my toy race car", "How about Thunder Taco? It's fast and fun!"],
     "last": "what was the name you gave my race car again",
     "fact": ["thunder taco"]},  # said by Lerni, not the student
    {"start": ["hi lerni", "Hi! What should we explore today?", "my favorite number is 13",
               "13 is a great number! It's odd, and it comes right after 12."],
     "last": "make me a math question with my favorite number",
     "fact": ["13", "thirteen"]},
]


def _map() -> str:
    """A made-up map: three things this student loves, talked about today."""
    m = InterestMap()
    for name in ("cars", "sharks", "volcanoes"):
        add_interest(m, name)
    for e in m.entries:
        e.days = [date.today().isoformat()]  # recent, so they're in the block
    return map_block(m, date.today())


def _turns(case: str | list[str]) -> list[Turn]:
    # a conversation alternates student and Lerni, ending on the student
    texts = [case] if isinstance(case, str) else case
    return [Turn("user" if i % 2 == 0 else "assistant", t) for i, t in enumerate(texts)]


def write() -> None:
    system = system_prompt(_map(), "supervised", spoken=True)  # as with hold to talk on
    chats = {k: ClaudeCodeChat(model=m) for k, m in MODELS.items()}
    rng, rows = random.Random(), []
    for n, case in enumerate(CASES, 1):
        turns = _turns(case)
        replies = {k: "".join(c.stream(system, turns)) for k, c in chats.items()}
        sides = list(MODELS)
        rng.shuffle(sides)  # blind: A is Sonnet or Haiku at random
        rows.append({"n": n, "said": [t.text for t in turns], "A": replies[sides[0]],
                     "B": replies[sides[1]], "sides": sides})
        print(f"{n}/{len(CASES)}", flush=True)  # progress
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print(f"Saved {len(rows)} pairs to {OUT}")


class _Lines(list):
    """Stands in for the usage meter's log: ``add`` keeps each call's numbers."""

    add = list.append


def _long_turns(case: dict[str, Any]) -> list[Turn]:
    # 17 messages: the start, the filler to fill, then the last question
    texts = [*case["start"], *FILLER[: 16 - len(case["start"])], case["last"]]
    return _turns(texts)


def _timed(chat: ClaudeCodeChat, system: str, turns: list[Turn], speech: Any) -> dict[str, Any]:
    """One reply, with seconds to the first text and to the first sentence's audio."""
    start, got = time.monotonic(), {"text": "", "first_text": None, "first_audio": None}
    pieces = chat.stream(system, turns)
    # as the app does: each finished sentence spoken while the rest still arrives
    for piece, audio in spoken_reply(speech, pieces) if speech else ((p, None) for p in pieces):
        now = round(time.monotonic() - start, 1)
        if piece and got["first_text"] is None:
            got["first_text"] = now
        if audio and got["first_audio"] is None:  # the first spoken sentence is ready
            got["first_audio"] = now
        got["text"] += piece
    return got


def long() -> None:
    system = system_prompt(_map(), "supervised", spoken=True)  # as with hold to talk on
    speech, why_off = mac_speech_from_env()
    if speech is None:
        print(f"No audio timing: {why_off}")
    rows = []
    for n, case in enumerate(LONG, 1):
        for model in MODELS:
            usage = Usage()
            usage.log = lines = _Lines()  # the meter's line for this call, kept in memory
            turns = _long_turns(case)
            sent = turns[-MAX_TURNS:]  # what the app keeps and sends
            got = _timed(ClaudeCodeChat(MODELS[model], usage), system, sent, speech)
            tokens = lines[-1] if lines else {}
            used = any(w in got["text"].lower() for w in case["fact"])
            rows.append({"n": n, "way": model, "used": used,
                         "in": sum(tokens.get(k, 0) for k in ("in", "cached", "cache_write")),
                         **got})
            print(f"{n} {model}: fact {'yes' if used else 'no'}", flush=True)  # progress
    OUT.with_name("chat_long.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print("\n#  model    fact  input  first text  first audio")
    for r in rows:
        print(f"{r['n']}  {r['way']:<8} {'yes' if r['used'] else 'no':<5} {r['in']:>5}  "
              f"{r['first_text']}s{'':<7} {r['first_audio']}s")


def score(picks: str) -> None:
    rows = {r["n"]: r for r in json.loads(OUT.read_text())}
    wins = losses = ties = 0  # from Haiku's side
    for item in picks.split():
        n, pick = int(item[:-1]), item[-1].upper()  # "3A", "7B", or "5=" for a tie
        if pick == "=":
            ties += 1
            continue
        chosen = rows[n]["sides"]["AB".index(pick)]
        wins, losses = wins + (chosen == "haiku"), losses + (chosen == "sonnet")
    p = chance_above(wins, losses)
    print(f"Haiku won {wins}, Sonnet {losses}, ties {ties}")
    print(f"P(Haiku wins over {MARGIN:.0%} of untied pairs) = {p:.0%} (bar {BAR:.0%})")
    print("Keep Haiku for supervised Chat" if keep(wins, losses) else "Stay on Sonnet")


if __name__ == "__main__":
    run = {"write": write, "long": long}.get(sys.argv[1] if sys.argv[1:] else "")
    run() if run else score(" ".join(sys.argv[2:]))
