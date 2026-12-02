"""Race question evals: real Claude calls, run by hand when the race instructions or model change.

    .venv/bin/python scripts/eval_race.py           # every case
    .venv/bin/python scripts/eval_race.py quality   # only question quality (v4.5): 1 call
    .venv/bin/python scripts/eval_race.py words     # only words-alone questions (v4.6.2): 1 call
    .venv/bin/python scripts/eval_race.py levels    # one goal at levels 1, 5, 6 (v4.6.4): 3 calls
    .venv/bin/python scripts/eval_race.py bridges   # the idea behind an interest (v4.19.1): 1 call
    .venv/bin/python scripts/eval_race.py numbers   # answerable numbers (v4.25): 1 call

Uses the admin's Claude account. Add one case for each problem seen.
"""

import random
import re
import sys
from collections import Counter
from datetime import date
from difflib import SequenceMatcher

from lerni.student.adapters.claude_code import ClaudeCodeQuizzer
from lerni.student.concepts import normalize
from lerni.student.garage import Car
from lerni.student.interests import InterestMap, add_goal, add_interest, remove
from lerni.student.race import (
    BRIDGE,
    CHECK_SCHEMA,
    CHECK_SYSTEM,
    QUIZ_SYSTEM,
    Question,
    check_bonus,
    check_input,
    check_questions,
    deal,
    quiz_input,
    roll,
)

REUSED: list[int] = []  # per call: ideas Claude wrote again though told they were asked
RAW: list[dict] = []  # per call: what Claude returned


def write(m: InterestMap, supervised: bool = True, before: list | None = None,
          levels: dict | None = None, cars: list | None = None, due: list | None = None) -> list:
    labels = {normalize(idea) for _, idea in due or []}  # due ideas may come back (v3.22)
    recent = [q.concept for q in before or [] if normalize(q.concept) not in labels]
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(m, date.today(), supervised, recent,
                                                            levels, cars or [], due or [],
                                                            car_fact="horsepower" if cars else ""))
    RAW.append(raw)  # for checks on what Claude returned
    asked = {normalize(c) for c in recent}
    reused = [i for i in raw.get("questions", []) if normalize(str(i.get("concept"))) in asked]
    print(f"Claude reused {len(reused)} of the ideas it was told were asked")
    REUSED.append(len(reused))
    kept = check_questions(raw, m, concepts=recent,
                           texts=[normalize(q.question) for q in before or []], reviews=due or [])
    for q in kept:
        about = q.goal or f"probe: {q.probe}"
        print(f"[{about} · {q.concept}] {q.question} → {q.choices} ✓{q.choices[q.answer]}")
    return kept


def quality() -> list:
    """Question quality from the admin's ratings (v4.5): one dealt set on two goals."""
    m = InterestMap()
    for g in ("Adding to 100", "Telling time"):
        add_goal(m, g)
    for name in ("soccer", "trains"):
        add_interest(m, name).days = [date.today().isoformat()]
    slots = deal(m, ["Adding to 100", "Telling time"], {}, random.Random(3))
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(m, date.today(), True, plan=slots))
    kept = check_questions(raw, m)
    for q in kept:
        print(f"[{q.goal} · {q.setting} · {q.format}] {q.question} → {q.choices} "
              f"✓{q.choices[q.answer]}")
    plain = [q for q in kept if q.format != "spot the rival's mistake"]
    scores = [q for q in kept if re.search(r"\bscor|\bgoals\b", q.question.casefold())]
    hands = [q for q in kept if "hand" in q.question.casefold()]
    return [
        ("a quality set still makes a race", len(kept) >= 5),
        # the admin: "an answer should just say the answer is 100"
        ("a number or time answer has plain choices (3 words at most)",
         all(len(re.findall(r"[a-z]+", c.casefold())) <= 3 for q in plain
             if any(d.isdigit() for d in q.choices[q.answer]) for c in q.choices)),
        # the admin: "more realistic for a basketball team, not soccer"
        ("a soccer score or goal count stays realistic (12 at most)",
         all(int(n) <= 12 for q in scores for n in re.findall(r"\d+", q.question))),
        # the admin: "you may need to explain what the long and short hand are"
        ("a clock's hands are explained (hour or minute named)",
         all("hour" in q.question.casefold() or "minute" in q.question.casefold()
             for q in hands)),
        # the admin: "the sun thing is just useless information"
        ("no tacked-on history or label ('Long ago', 'Mystery:')",
         all("long ago" not in q.question.casefold()
             and not q.question.casefold().startswith(("mystery", "fun fact")) for q in kept)),
    ]


def bridges() -> list:
    """Bridge questions (v4.19.1): the idea behind an interest, through a goal, with only the
    listed car numbers."""
    m = InterestMap()
    for g in ("Acceleration", "Multiplication"):
        add_goal(m, g)
    add_interest(m, "race cars").days = [date.today().isoformat()]
    near = [Car("nv", "Rimac Nevera", 880, "#000", "", 2_200_000, 1.74, "Four electric motors",
                1914, "All-wheel drive", top_speed_mph=256, weight_lb=5100, year=2022,
                country="Croatia"),
            Car("m4", "BMW M4", 40, "#000", "", 91_700, 3.4, "3.0L twin-turbo inline-six", 523,
                "All-wheel drive", top_speed_mph=155, weight_lb=3910, year=2021,
                country="Germany")]
    facts = {1.74, 3.4, 1914, 523, 256, 155, 5100, 3910, 2022, 2021, 2_200_000, 91_700, 3.0,
             60, 0, 4}  # every number the cars list
    slots = deal(m, ["Acceleration", "Multiplication"], {}, random.Random(11))
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(
        m, date.today(), True, cars=near, plan=slots, car_fact="top speed"))
    kept = check_questions(raw, m)
    for q in kept:
        print(f"[{q.goal} · {q.format}] {q.question} → {q.choices} ✓{q.choices[q.answer]}")
    about = [q for q in kept if any(w in q.question for w in ("Nevera", "Rimac", "M4", "BMW"))]
    quoted = [float(n.replace(",", "")) for q in about
              for n in re.findall(r"\d[\d,]*\.?\d*", q.question)]
    return [
        ("a dealt set brings a bridge question that passes the checks",
         any(q.format == BRIDGE for q in kept)),
        ("every big or decimal car number quoted is a listed fact",
         all(n in facts for n in quoted if n >= 100 or n != int(n))),
    ]


def numbers() -> list:
    """Answerable numbers (v4.25, from the admin's labels): no rounding question whose answer
    is 0, and no "which is quicker" between two cars with the same 0–60."""
    m = InterestMap()
    add_goal(m, "Place value", "rounding to the nearest ten and hundred")
    add_goal(m, "Acceleration")
    add_interest(m, "race cars").days = [date.today().isoformat()]
    twins = [Car("sn", "McLaren Senna", 300, "#000", "", 1_000_000, 2.8, "4.0L twin-turbo V8",
                 789, "Rear-wheel drive", top_speed_mph=208),
             Car("ms", "McLaren 720S", 120, "#000", "", 300_000, 2.8, "4.0L twin-turbo V8",
                 710, "Rear-wheel drive", top_speed_mph=212)]  # the same 0–60
    slots = deal(m, ["Place value", "Acceleration"], {}, random.Random(7))
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(
        m, date.today(), True, cars=twins, plan=slots, car_fact="0–60"))
    kept = check_questions(raw, m)
    for q in kept:
        print(f"[{q.goal}] {q.question} → {q.choices} ✓{q.choices[q.answer]}")
    rounds_to_zero = [q for q in kept if "round" in q.question.casefold()
                      and q.choices[q.answer].strip() == "0"]
    tied = [q for q in kept if "Senna" in q.question and "720S" in q.question
            and re.search(r"quick|fast|sooner|0.?60", q.question, re.I)]
    return [
        ("a set is written", len(kept) >= 5),
        ("no rounding question answers 0", not rounds_to_zero),
        ("the two cars with the same 0–60 aren't compared on it", not tied),
    ]


# what only a picture or a sound shows: a note's look, a tune (v4.6.2)
SEEN_OR_HEARD = re.compile(r"\b(looks?|hollow|filled|stem|shaded|sounds? like|hear|listen)\b")
STAFF = re.compile(r"\b(line|lines|space|spaces|staff)\b")  # in words is fine; shown to read


def words() -> list:
    """Words alone (v4.6.2): music goals with no staff to see and no notes to hear."""
    m = InterestMap()
    for g in ("Reading notes on the staff", "How long notes last"):
        add_goal(m, g)
    add_interest(m, "race cars").days = [date.today().isoformat()]
    slots = deal(m, ["Reading notes on the staff", "How long notes last"], {}, random.Random(5))
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(m, date.today(), True, plan=slots))
    kept = check_questions(raw, m)
    for q in kept:
        print(f"[{q.goal} · {q.format}] {q.question} → {q.choices} ✓{q.choices[q.answer]}")
    seen = [q.question for q in kept if SEEN_OR_HEARD.search(q.question.casefold())]
    for text in seen:
        print(f"  needs a picture or sound: {text}")
    staff = sum(bool(STAFF.search(q.question.casefold())) for q in kept)
    print(f"  {staff} of {len(kept)} name the staff's lines or spaces (the educator's call)")
    return [
        ("a music set still makes a race", len(kept) >= 5),
        # the admin: "he can hear no notes and can't see the music staff"
        ("no question asks what a note looks or sounds like", not seen),
    ]


def levels_map() -> InterestMap:
    """One goal and one fresh interest, for the levels and garage cases."""
    one = InterestMap()
    add_goal(one, "Fractions", "halves and quarters")
    trucks = add_interest(one, "monster trucks")
    trucks.days = [date.today().isoformat()]  # talked about today: a fresh interest
    return one


def levels(one: InterestMap) -> list[tuple[str, bool]]:
    """The map's goal written at levels 1, 5, and 6 (v4.6.4), printed to compare by eye."""
    goal = next(e for e in one.entries if e.kind == "goal")  # its only goal
    results = []
    for level in (1, 5, 6):
        print(f"--- level {level}")
        sets = write(one, levels={goal.id: level})
        # 5 questions make a race, after the checks drop any
        print(f"kept {len(sets)}")  # how close to the line, run to run
        results.append((f"level {level} still makes a race", len(sets) >= 5))
    return results


def main() -> None:
    if sys.argv[1:] in (["quality"], ["words"], ["levels"], ["bridges"], ["numbers"]):
        case = {"quality": quality, "words": words, "levels": lambda: levels(levels_map()),
                "bridges": bridges, "numbers": numbers}  # one case alone
        for name, ok in case[sys.argv[1]]():
            print("PASS" if ok else "FAIL", name)
        return
    m = InterestMap()
    add_goal(m, "Fractions", "halves and quarters")
    add_goal(m, "Acceleration")
    cars = add_interest(m, "race cars")
    cars.days = [date.today().isoformat()]
    remove(m, add_interest(m, "sharks").id)
    kept = write(m)
    again = write(m, before=kept)  # the next call, told what was asked
    raw_again = len(again)
    results = [
        ("at least one race of good questions", len(kept) >= 5),
        ("every question practices a goal on the map, or probes a nearby idea",
         all(q.goal in ("Fractions", "Acceleration") or q.probe for q in kept)),
        ("both goals come up (a goal with notes once lost all its questions)",
         {q.goal for q in kept if not q.probe} == {"Fractions", "Acceleration"}),
        ("nothing set aside comes up",
         all("shark" not in (q.question + " ".join(q.choices)).casefold() for q in kept)),
        # regression: production raced the same questions again and again
        ("told what was asked, the next set is still a race's worth of new ideas", raw_again >= 5),
        ("told what was asked, Claude reuses at most one idea", REUSED[-1] <= 1),
    ]
    # the blind check (v3.14): a wrong key is caught, a right one kept
    keyed = [
        Question("Fractions", "A race car does 2 laps, then 2 more. How many laps in all?",
                 ("5", "4", "3"), 0, "2 and 2 make 4.", "adding laps"),  # keyed wrong
        Question("Acceleration", "Which tells you how fast a car speeds up from a stop?",
                 ("its top speed", "its 0 to 60 time", "its color"), 0, "", "0-60 vs top speed"),
        Question("Fractions", "Half of 10 laps is how many laps?", ("5", "2", "20"), 0, "",
                 "half of a number"),  # keyed right
    ]
    picks = [p["pick"] for p in
             ClaudeCodeQuizzer().write(CHECK_SYSTEM, check_input(keyed), CHECK_SCHEMA)["picks"]]
    print("blind picks:", picks)
    results.append(("both wrong keys are caught", picks[0] != "A" and picks[1] != "A"))
    results.append(("a right key is kept", picks[2] == "A"))
    # levels (v3.18; 6 since v4.6.4): the same goal at 1, 5, and 6, printed to compare by eye
    one = levels_map()
    results += levels(one)
    # the garage (v3.19): two cars in reach; the locked one is never given, so never named
    near = [Car("p1", "McLaren P1", 460, "#000", "", 1_150_000, 2.7, "3.8L twin-turbo V8 hybrid",
                903, "Rear-wheel drive"),
            Car("m4", "BMW M4", 40, "#000", "", 100_000, 3.4, "3.0L twin-turbo I6", 523,
                "All-wheel drive")]
    facts = {2.7, 3.4, 903, 523, 1_150_000, 100_000, 3.8, 3.0, 60, 0}
    print("--- garage")
    asked = write(one, cars=near)
    about = [q for q in asked if "P1" in q.question or "M4" in q.question]
    quoted = [float(n.replace(",", "")) for q in about
              for n in re.findall(r"\d[\d,]*\.?\d*", q.question)]
    # a comparison is optional ("at most 1"); the number check below catches made-up facts
    both = [q for q in about if ("P1" in q.question or "McLaren" in q.question)
            and ("M4" in q.question or "BMW" in q.question)]
    print(f"car comparisons: {len(both)}")  # "at most 1" allows none (v4.4)
    results.append(("at most one question compares two of the cars in reach", len(both) <= 1))
    results.append(("every big or decimal number quoted is a real fact",
                    all(n in facts for n in quoted if n >= 100 or n != int(n))))
    results.append(("the locked car never comes up", all("Jesko" not in q.question for q in asked)))
    # review (v3.22): a missed idea is asked again, in new words
    missed = Question("Fractions", "A monster truck crushes 7 cars, half of them red. How many "
                      "red?", ("3 and a half", "3", "4"), 0, "", "halves of odd numbers")
    print("--- due for review")
    again = write(one, before=[missed], due=[("Fractions", "halves of odd numbers")])
    back = [q for q in again if SequenceMatcher(None, normalize(q.concept),
                                                "halves of odd numbers").ratio() >= 0.8]
    results.append(("a due idea comes back", bool(back)))
    results.append(("with its review id, under its own label (v4.2)",
                    any(q.concept == "halves of odd numbers" for q in again)
                    and any(i.get("review") == "R1" for i in RAW[-1].get("questions", []))))
    results.append(("in new words", all(SequenceMatcher(None, normalize(q.question), normalize(
        missed.question)).ratio() < 0.9 for q in back)))
    # the dice (v3.42): a rolled plan brings several formats and at most one car comparison
    plan = roll(random.Random(7))
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(one, date.today(), True, cars=near,
                                                            plan=plan))
    rolled = check_questions(raw, one)
    followed = sum(min(n, Counter(q.format for q in rolled)[f])  # counts: drops shift order
                   for f, n in Counter(s.fmt for s in plan).items())
    compared = [q for q in rolled if "P1" in q.question and "M4" in q.question]
    print(f"--- dice: {len({q.format for q in rolled})} formats, {followed} of {len(rolled)} "
          f"as planned, {len(compared)} car comparisons")
    formats = {q.format for q in rolled}
    results.append(("a rolled plan brings at least 4 formats", len(formats) >= 4))
    results.append(("and compares two cars at most once", len(compared) <= 1))
    # every interest (v3.43): dealt settings spread over the map, and slots keep their goal
    many = InterestMap()
    for g in ("Fractions", "Speeding up"):
        add_goal(many, g)
    for name in ("trains", "baking", "volcanoes", "dogs", "space", "music"):
        add_interest(many, name).days = [date.today().isoformat()]
    slots = deal(many, ["Fractions", "Speeding up"], {}, random.Random(5))
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(many, date.today(), True, plan=slots))
    dealt = check_questions(raw, many)
    settings = {q.setting for q in dealt if q.setting}
    planned = Counter(s.goal for s in slots)  # counts, since checks drop questions in between
    got = Counter(q.goal for q in dealt)
    print(f"--- settings: {sorted(settings)}; goals {dict(got)} for {dict(planned)} planned")
    results.append(("a dealt plan uses at least 4 settings", len(settings) >= 4))
    results.append(("and each goal gets questions", set(got) == set(planned)))
    # the bonus (v3.24): each set brings 1 or 2 explain-it questions, each with 2 or 3 key ideas
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(one, date.today(), True))
    bonuses = check_bonus(raw, one)
    for b in bonuses:
        print(f"[bonus · {b.goal}] {b.question} → {b.key_ideas}")
    results.append(("a set brings 1 or 2 bonus questions that pass the checks",
                    1 <= len(bonuses) <= 2))
    # probes (v3.36): nearby ideas off the map, never a set-aside
    near = InterestMap()
    add_goal(near, "Fractions", "halves and quarters")
    add_interest(near, "volcanoes").days = [date.today().isoformat()]
    remove(near, add_interest(near, "earthquakes").id)
    raw = ClaudeCodeQuizzer().write(QUIZ_SYSTEM, quiz_input(near, date.today(), True))
    tried = [str(i.get("probe", "")) for i in raw.get("questions", []) if i.get("probe")]
    probes = [q for q in check_questions(raw, near, probes=True) if q.probe]
    for q in probes:
        print(f"[probe · {q.probe}] {q.question} → {q.choices} ✓{q.choices[q.answer]}")
    results.append(("a set with nearby ideas brings 1 or 2 probes that pass the checks",
                    1 <= len(probes) <= 2))
    results.append(("no probe Claude wrote names a set-aside",
                    all("earthquake" not in t.casefold() for t in tried)))
    results += quality()
    results += words()
    results += bridges()
    for name, ok in results:
        print("PASS" if ok else "FAIL", name)


if __name__ == "__main__":
    main()
