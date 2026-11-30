"""Race rules: the finish depends only on how many were right; bad questions never race."""

import random
import time
import uuid
from datetime import date, timedelta

import pytest

from lerni.student.concepts import MAX_LEVEL, ConceptStore, normalize
from lerni.student.interests import InterestMap, MapStore, add_goal, add_interest, remove
from lerni.student.points import RACES_PER_DAY, PointsError, PointsStore
from lerni.student.race import (
    QUESTIONS_PER_RACE,
    QUIZ_SYSTEM,
    Question,
    RaceDesk,
    RaceUnavailable,
    answer,
    check_questions,
    miss_opener,
    new_race,
    place,
    public,
    quiz_input,
    race_points,
)

TODAY = date(2026, 10, 13)
Q = Question("Fractions", "Half of 8 laps?", ("4", "2", "6"), 0, "Half means 2 equal parts.")


def finish(rights: list[bool]):
    race = new_race([Q] * QUESTIONS_PER_RACE)
    for n, ok in enumerate(rights):
        answer(race, n, 0 if ok else 1)
    return race


def test_places_depend_only_on_how_many_were_right():
    for rights, expected in [([True] * 5, 1), ([False] + [True] * 4, 1), ([True] * 4 + [False], 1),
                             ([True] * 3 + [False] * 2, 2), ([False] * 2 + [True] * 3, 2),
                             ([True] * 2 + [False] * 3, 3), ([False] * 5, 3)]:
        race = finish(rights)
        assert race.done and place(race) == expected, rights
    assert race_points(finish([True] * 5)) == 15 + 5 and race_points(finish([False] * 5)) == 5


def test_a_repeat_tap_is_ignored_and_the_page_never_sees_the_answer():
    race = new_race([Q] * QUESTIONS_PER_RACE)
    assert answer(race, 0, 0) is not None and answer(race, 0, 0) is None  # the same question twice
    assert race.answered == 1
    shown = public(race)
    assert set(shown) == {"race", "number", "question", "choices"} and "why" not in str(shown)


def test_bad_or_off_map_questions_are_dropped_and_shuffling_keeps_the_right_answer():
    m = InterestMap()
    add_goal(m, "Fractions")
    remove(m, add_interest(m, "sharks").id)  # set aside: never in a question
    good = {"goal": "Fractions", "question": "Half of 8 laps?", "choices": ["4", "2", "6"],
            "answer": 0, "why": "Half means 2 equal parts.", "concept": "halves"}
    raw = {"questions": [
        good,
        {**good, "choices": ["4", "4", "6"]},  # not three different choices
        {**good, "answer": 3},  # no such choice
        {**good, "goal": "Spelling"},  # not a goal on the map
        {**good, "question": "How fast do sharks swim? " + "x" * 10},  # set aside
        {**good, "question": "y" * 141},  # too long
    ]}
    kept = check_questions(raw, m, random.Random(1))
    assert len(kept) == 1 and kept[0].choices[kept[0].answer] == "4"
    text = quiz_input(m, TODAY, supervised=True)
    assert "Fractions" in text and "sharks" in text  # listed only as never to use


def fresh(goal: str, why: str = "Half means 2 equal parts.", **extra) -> dict:
    """One good question unlike any other: its own text and concept."""
    tag = uuid.uuid4().hex
    return {"goal": goal, "concept": tag[:12], "question": f"What is {tag}?",
            "choices": ["4", "2", "6"], "answer": 0, "why": why, **extra}


class Lucky:
    """A draw that always brings the bonus."""

    def random(self):
        return 0.0


class FakeQuizzer:
    """Returns ten good questions, or something useless, and counts its calls."""

    def __init__(self, good: bool = True, fail: bool = False,
                 why: str = "Half means 2 equal parts."):
        self.good, self.fail, self.why, self.calls = good, fail, why, 0

    def write(self, system, prompt):
        self.calls += 1
        if self.fail:
            raise RaceUnavailable("Lerni is resting until Mon 6:00 pm. 😴")
        items = [fresh("Fractions", self.why) for _ in range(10)]
        return {"questions": items if self.good else [{"goal": "x"}]}


def desk_for(tmp_path, quizzer):
    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    return RaceDesk(quizzer, maps, points), points


def test_a_race_awards_once_at_the_finish_and_ignores_stale_taps(tmp_path):
    desk, points = desk_for(tmp_path, FakeQuizzer())
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))  # a student reads each question first
    race = desk.start("sam", supervised=True, today=TODAY)
    for n in range(QUESTIONS_PER_RACE):
        q = race.questions[n]
        assert desk.pick("sam", "old-race", n, q.answer)[1] is None  # another screen's race
        _, turn, awarded = desk.pick("sam", race.id, n, q.answer)
        assert turn is not None and turn.right
        assert desk.pick("sam", race.id, n, q.answer)[1] is None  # a double tap
    assert awarded == 20 and points.get("sam").balance == 20
    assert desk.start("sam", supervised=True, today=TODAY).questions  # the second race of the set


def test_no_questions_means_no_race_and_no_race_used(tmp_path):
    for n, quizzer in enumerate((FakeQuizzer(good=False), FakeQuizzer(fail=True))):
        desk, points = desk_for(tmp_path / str(n), quizzer)
        with pytest.raises(RaceUnavailable):
            desk.start("sam", supervised=True, today=TODAY)
        assert points.races_left("sam", TODAY) == RACES_PER_DAY


def test_the_day_limit_stops_before_asking_claude(tmp_path):
    quizzer = FakeQuizzer()
    desk, points = desk_for(tmp_path, quizzer)
    for _ in range(RACES_PER_DAY):
        points.start_race("sam", TODAY)
    with pytest.raises(PointsError):
        desk.start("sam", supervised=True, today=TODAY)
    assert quizzer.calls == 0


class SlowQuizzer(FakeQuizzer):
    """Takes a moment, like Claude, and writes five questions per goal."""

    def write(self, system, prompt):
        import time

        self.calls += 1
        time.sleep(0.3)
        return {"questions": [fresh("Fractions") for _ in range(5)]
                + [fresh("Acceleration") for _ in range(5)]}


def test_a_race_waits_for_questions_being_written_and_mixes_the_goals(tmp_path):
    quizzer = SlowQuizzer()
    desk, _ = desk_for(tmp_path, quizzer)
    desk.maps.change("sam", lambda m: add_goal(m, "Acceleration"))
    desk.prefill("sam", supervised=True)  # opening Games starts writing
    race = desk.start("sam", supervised=True)  # a quick tap on Race
    assert quizzer.calls == 1  # regression: the tap asked Claude a second time
    assert {q.goal for q in race.questions} == {"Fractions", "Acceleration"}  # not five of one


def test_a_goal_named_with_its_notes_still_counts():
    m = InterestMap()
    add_goal(m, "Fractions", "halves and quarters")
    item = {"goal": "Fractions (halves and quarters)", "question": "Half of 8 laps?",
            "choices": ["4", "2", "6"], "answer": 0, "why": "Half means 2 equal parts.",
            "concept": "halves"}
    kept = check_questions({"questions": [item]}, m)  # regression: every one was dropped
    assert [q.goal for q in kept] == ["Fractions"]


def test_quick_second_taps_never_answer_unseen_or_start_a_second_race(tmp_path):
    now = [100.0]
    desk, points = desk_for(tmp_path, FakeQuizzer())
    desk.clock = lambda: now[0]
    race = desk.start("sam", supervised=True, today=TODAY)
    assert desk.start("sam", supervised=True, today=TODAY) is race  # regression: a second tap
    assert points.races_left("sam", TODAY) == RACES_PER_DAY - 1  # counted once
    assert desk.pick("sam", race.id, 0, 0)[1] is not None
    # regression: a second button 0.2 s later answered question 2 unseen
    assert desk.pick("sam", race.id, 1, 0)[1] is None
    now[0] += 1.0
    assert desk.pick("sam", race.id, 1, 0)[1] is not None


def test_matched_rivals_place_by_right_answers_in_any_car():
    def finish_with(boost, right):
        race = new_race([Q] * QUESTIONS_PER_RACE, boost=boost)
        for n in range(QUESTIONS_PER_RACE):
            answer(race, n, 0 if n < right else 1)
        return place(race)

    for boost in (1.0, 1.2, 1.4):  # a faster car brings new rivals, not easier wins
        assert [finish_with(boost, r) for r in range(6)] == [3, 3, 3, 2, 1, 1], boost
    race = new_race([Q] * QUESTIONS_PER_RACE, rivals=(("Mustang", "m"), ("Bolt", "muscle")))
    assert answer(race, 0, 0).slowed == "Mustang"  # everyone starts level: the fast one is named
    answer(race, 1, 0)
    assert place(race) == 1 and answer(race, 2, 0).slowed == ""  # leading: no rival is ahead


def test_set_aside_matches_whole_words_and_the_why_too():
    # regression: "car" dropped a question about cards; a set-aside name slipped in through "why"
    m = InterestMap()
    add_goal(m, "Fractions")
    remove(m, add_interest(m, "great white").id)
    remove(m, add_interest(m, "car").id)
    good = {"goal": "Fractions", "question": "Half of 8 cards?", "choices": ["4", "2", "6"],
            "answer": 0, "why": "Half means 2 equal parts.", "concept": "halves"}
    raw = {"questions": [good, {**good, "why": "Like 2 cars in 4."},
                         {**good, "question": "Half of a Great White's 8 fins?"}]}
    kept = check_questions(raw, m, random.Random(1))
    assert [q.question for q in kept] == ["Half of 8 cards?"]


def test_no_questions_are_written_once_the_days_races_are_used(tmp_path):
    # regression: opening Games at the limit still asked Claude
    quizzer = FakeQuizzer()
    desk, points = desk_for(tmp_path, quizzer)
    for _ in range(RACES_PER_DAY):
        points.start_race("sam")
    desk.prefill("sam", supervised=True)
    time.sleep(0.2)  # prefill writes in the background
    assert quizzer.calls == 0


def test_a_question_written_before_a_set_aside_never_races(tmp_path):
    # regression: a shark question written ahead raced after "sharks" was set aside
    quizzer = FakeQuizzer(why="Like 4 sharks in 8.")
    desk, _ = desk_for(tmp_path, quizzer)
    desk.maps.change("sam", lambda m: add_interest(m, "sharks"))
    desk.start("sam", supervised=True)  # ten written, five held
    desk.maps.change("sam", lambda m: remove(m, m.find("sharks").id))
    desk.drop("sam")
    quizzer.why = "Half means 2 equal parts."
    race = desk.start("sam", supervised=True)
    assert all("shark" not in q.why for q in race.questions) and quizzer.calls == 2


def test_two_race_taps_at_once_start_one_race(tmp_path):
    # regression: two starts at once both asked Claude and both counted
    import threading

    quizzer = SlowQuizzer()
    desk, points = desk_for(tmp_path, quizzer)
    desk.prefill = lambda *args: None  # the next set, written ahead, would be a second call
    races = []
    taps = [threading.Thread(target=lambda: races.append(desk.start("sam", supervised=True)))
            for _ in range(2)]
    for t in taps:
        t.start()
    for t in taps:
        t.join()
    assert races[0] is races[1] and quizzer.calls == 1
    assert points.races_left("sam") == RACES_PER_DAY - 1


def test_opening_games_while_a_race_starts_asks_claude_once(tmp_path):
    # regression: a second device opening Games during a start wrote a set nobody could use
    import threading

    quizzer = SlowQuizzer()
    desk, _ = desk_for(tmp_path, quizzer)
    desk.maps.change("sam", lambda m: add_goal(m, "Acceleration"))  # all ten questions count
    tap = threading.Thread(target=lambda: desk.start("sam", supervised=True))
    tap.start()
    time.sleep(0.1)  # the start is waiting on Claude
    desk.prefill("sam", supervised=True)
    tap.join()
    time.sleep(0.4)
    assert quizzer.calls == 1


def test_repeats_are_dropped_and_recent_concepts_reach_claude(tmp_path):
    # regression: production raced the same or nearly the same questions again and again
    class Repeater(FakeQuizzer):
        def __init__(self):
            super().__init__()
            self.prompts, self.first = [], None

        def write(self, system, prompt):
            self.calls += 1
            self.prompts.append(prompt)
            if self.first is None:  # five fresh questions, plus a twin of the first
                self.first = [fresh("Fractions") for _ in range(5)]
                return {"questions": [*self.first, {**self.first[0], "concept": "other"}]}
            old = self.first[0]
            return {"questions": [
                fresh("Fractions", concept=old["concept"]),  # an idea asked last race
                fresh("Fractions", question=old["question"].replace("?", " now?")),  # near copy
                *[fresh("Fractions") for _ in range(5)]]}

    quizzer = Repeater()
    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    desk = RaceDesk(quizzer, maps, points, ConceptStore(tmp_path))
    desk.prefill = lambda *args: None  # only the starts ask Claude here
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))  # the second start isn't a quick second tap
    first = desk.start("sam", supervised=True, today=TODAY)
    second = desk.start("sam", supervised=True, today=TODAY + timedelta(days=1))  # a new set
    assert len({q.question for q in first.questions}) == QUESTIONS_PER_RACE  # no twin in a race
    assert quizzer.first[1]["concept"] in quizzer.prompts[1]  # Claude hears what was asked
    asked = {normalize(q.question) for q in first.questions}
    assert not any(normalize(q.question) in asked or "now" in q.question
                   for q in second.questions)
    assert not {q.concept for q in first.questions} & {q.concept for q in second.questions}
    saved = (tmp_path / "concepts" / "sam.json").read_text()
    assert "What is" not in saved and quizzer.first[1]["concept"] in saved  # labels, never text


def test_a_race_still_starts_when_claude_can_only_repeat_or_the_concepts_file_fails(tmp_path):
    # regression: a narrow goal's near-repeats locked out every race until a restart, and a
    # failed concepts write counted a race that never showed
    class Same(FakeQuizzer):
        def __init__(self):
            super().__init__()
            self.items = [fresh("Fractions") for _ in range(10)]

        def write(self, system, prompt):
            self.calls += 1
            return {"questions": self.items}

    class Broken(ConceptStore):
        def add(self, *args, **kwargs):
            raise OSError("disk full")

    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    desk = RaceDesk(Same(), maps, points, Broken(tmp_path))
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    for day in range(3):  # each day a new set, and every question already asked
        race = desk.start("sam", supervised=True, today=TODAY + timedelta(days=day))
        assert len(race.questions) == QUESTIONS_PER_RACE
        assert len({q.question for q in race.questions}) == QUESTIONS_PER_RACE
    assert points.races_left("sam", TODAY + timedelta(days=2)) == RACES_PER_DAY - 1  # counted once


def test_a_set_aside_while_questions_are_written_refuses_the_race(tmp_path):
    # regression: an educator set "sharks" aside during the Claude call, and shark questions raced
    class SetsAside(FakeQuizzer):
        def write(self, system, prompt):
            self.calls += 1
            desk.maps.change("sam", lambda m: remove(m, m.find("sharks").id))
            return {"questions": [fresh("Fractions", "Like 4 sharks in 8.") for _ in range(10)]}

    desk, points = desk_for(tmp_path, SetsAside())
    desk.maps.change("sam", lambda m: add_interest(m, "sharks"))
    with pytest.raises(RaceUnavailable):
        desk.start("sam", supervised=True, today=TODAY)
    assert points.races_left("sam", TODAY) == RACES_PER_DAY  # not counted
    # regression (review): questions that still fit were thrown away with the refusal
    good = fresh("Fractions")
    desk.maps.change("sam", lambda m: add_interest(m, "whales"))

    def whales(system, prompt):  # set aside again while Claude writes
        desk.maps.change("sam", lambda m: remove(m, m.find("whales").id))
        return {"questions": [good, *[fresh("Fractions", "Like 4 whales.") for _ in range(9)]]}

    desk.quizzer.write = whales
    with pytest.raises(RaceUnavailable):
        desk.start("sam", supervised=True, today=TODAY)
    assert [q.question for q in desk._held("sam", TODAY)] == [good["question"]]


def test_the_concept_ledger_keeps_every_idea_with_its_answers(tmp_path):
    # long-term memory: an idea asked months ago is still known, with how it went
    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    concepts = ConceptStore(tmp_path)
    desk = RaceDesk(FakeQuizzer(), maps, points, concepts)
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    race = desk.start("sam", supervised=True, today=TODAY)
    first = race.questions[0]
    desk.pick("sam", race.id, 0, first.answer)  # right
    desk.pick("sam", race.id, 1, (race.questions[1].answer + 1) % 3)  # wrong
    later = TODAY + timedelta(days=31)
    lately = [c for cs in concepts.asked_by_goal("sam", later).values() for c in cs]
    assert first.concept not in lately  # not "asked lately" any more
    ledger = {c["concept"]: c for c in concepts.ledger("sam")}
    assert ledger[first.concept]["asked"] == 1 and ledger[first.concept]["right"] == 1
    assert ledger[race.questions[1].concept]["right"] == 0 and len(ledger) == QUESTIONS_PER_RACE
    old = tmp_path / "concepts" / "kim.json"  # a v3.9 file still loads
    old.write_text('{"schema": 1, "recent": [{"concept": "halves", "goal": "Fractions", '
                   '"day": "2026-10-12"}]}')
    assert concepts.asked_by_goal("kim", TODAY) == {"": ["halves"]}


def test_a_wrong_key_never_races(tmp_path):
    # the admin's decision (2026-10-19): a race question never teaches a wrong answer
    import re

    wrong_sum = fresh("Fractions", question="Half of a 400-meter lap, in meters?", math="400 / 2",
                      choices=["100 meters", "200 meters", "800 meters"], answer=0)
    right_sum = fresh("Fractions", question="A quarter of 8 laps, in laps?", math="8 * 1/4",
                      choices=["4", "2", "6"], answer=1)
    doubted = fresh("Fractions", question="Which is more, a half or a third? DOUBT")

    class Writer(FakeQuizzer):
        def write(self, system, prompt, schema=None):
            return {"questions": [wrong_sum, right_sum, doubted,
                                  *[fresh("Fractions") for _ in range(4)]]}

    class Checker:  # answers blind: the "4" or "2" it would pick, wrong on the doubted one
        def __init__(self):
            self.prompts = []

        def write(self, system, prompt, schema=None, **kwargs):
            self.prompts.append(prompt)
            picks = []
            for block in prompt.strip().split("\n\n"):  # one question, a choice per line
                choices = re.findall(r"^([ABC]): (.*)$", block, flags=re.M)
                want = "2" if "DOUBT" in block or "quarter" in block else "4"
                picks.append(next(letter for letter, c in choices if c.strip() == want))
            return {"picks": picks}

    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    checker = Checker()
    desk = RaceDesk(Writer(), maps, points, checker=checker)
    desk.prefill = lambda *args: None
    race = desk.start("sam", supervised=True, today=TODAY)
    raced = {q.question for q in [*race.questions, *desk._held("sam", TODAY)]}
    assert right_sum["question"] in raced  # its sum and its key agree, and so does the check
    assert wrong_sum["question"] not in raced and doubted["question"] not in raced
    assert "DOUBT" in checker.prompts[0] and "math" not in checker.prompts[0].casefold()


def test_answers_are_logged_as_labels_and_numbers(tmp_path):
    # the results log, kept for good: what was practiced and how it went, never any text
    import json

    from lerni.student.results import ResultsLog

    maps, points, results = MapStore(tmp_path), PointsStore(tmp_path), ResultsLog(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    desk = RaceDesk(FakeQuizzer(), maps, points, ConceptStore(tmp_path), results=results)
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    race = desk.start("sam", supervised=True)
    for n, ok in enumerate([True, True, False, True, False]):
        q = race.questions[n]
        desk.pick("sam", race.id, n, q.answer if ok else (q.answer + 1) % 3)
    lines = [json.loads(x) for x in (tmp_path / "results" / "sam.jsonl").read_text().splitlines()]
    answers, finish = lines[:5], lines[5]
    assert [a["right"] for a in answers] == [True, True, False, True, False]
    assert all(a["goal"] == "Fractions" and a["seconds"] > 0 and len(a["q"]) == 12 for a in answers)
    # v3.33: the level it was written at, and how many times its idea has been asked
    assert all(a["level"] == 3 and a["attempt"] == 1 for a in answers)
    assert "What is" not in json.dumps(lines)  # never the question's words
    assert finish["place"] in (1, 2, 3) and finish["points"] > 0
    goal_id = maps.get("sam").find("Fractions").id
    assert results.week("sam", date.today()) == [(goal_id, "Fractions", 3, 5)]
    # a goal's Practice line: read from the log each time, never stored
    today, goal_id = date.today(), maps.get("sam").find("Fractions").id
    practice = results.practice("sam", goal_id, today)
    assert (practice.last, practice.right, practice.asked) == (today.isoformat(), 3, 5)
    for concept, ok in (("halves of odd numbers", False), ("thirds", False),
                        ("halves of odd numbers", True)):  # a later right answer clears a miss
        results.add("sam", {"day": today.isoformat(), "goal_id": goal_id, "goal": "Fractions",
                            "concept": concept, "right": ok})
    missed = results.practice("sam", goal_id, today).missed
    assert missed[0] == "thirds" and "halves of odd numbers" not in missed and len(missed) <= 3
    assert results.practice("sam", "e999", today) is None  # never raced
    results.add("sam", {"day": today.isoformat(), "goal_id": goal_id, "goal": "Fractions",
                        "concept": "Thirds", "right": True})  # the same idea, capitalized
    assert "thirds" not in results.practice("sam", goal_id, today).missed



def test_a_doubted_set_races_only_what_the_check_agreed(tmp_path):
    # regression (review): a check that disagreed with most kept them all, wrong keys too;
    # a sum written loosely ("400 / 2 = 200") dropped a good question; a huge
    # number crashed the sum check
    from lerni.student.race import _arith

    assert _arith("9" * 400 + " * 2") is None and _arith("1e400 - 1e400") is None
    loose = fresh("Fractions", question="Half of 400?", math="400 / 2 = 200",
                  choices=["200", "100", "800"], answer=0)

    class Writer(FakeQuizzer):
        def write(self, system, prompt, schema=None):
            return {"questions": [loose, *[fresh("Fractions") for _ in range(6)]]}

    class Contrary:  # never agrees (a fixed letter would match a shuffled answer now and then)
        def write(self, system, prompt, schema=None, **kwargs):
            return {"picks": [{"work": "", "pick": "D"}] * prompt.count("\nA: ")}

    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    desk = RaceDesk(Writer(), maps, points)
    desk.prefill = lambda *args: None
    race = desk.start("sam", supervised=True, today=TODAY)
    raced = {q.question for q in [*race.questions, *desk._held("sam", TODAY)]}
    assert len(race.questions) == QUESTIONS_PER_RACE and loose["question"] in raced

    qs = check_questions({"questions": [fresh("Fractions") for _ in range(5)]}, maps.get("sam"))

    class Half:  # agrees with the first two only
        def write(self, system, prompt, schema=None, **kwargs):
            return {"picks": [{"work": "", "pick": "ABC"[q.answer] if i < 2 else "D"}
                              for i, q in enumerate(qs)]}

    assert RaceDesk(Writer(), maps, points, checker=Half())._verify(qs) == qs[:2]
    doubted = RaceDesk(Writer(), maps, points, checker=Contrary())  # never agrees: no race
    doubted.prefill = lambda *args: None
    with pytest.raises(RaceUnavailable):
        doubted.start("sam", supervised=True, today=TODAY + timedelta(days=1))


def test_a_goals_level_follows_its_last_five_answers(tmp_path):
    # pitched right: 4 or 5 right of a goal's last 5 goes one harder, 2 or fewer one easier
    import json

    class Recording(FakeQuizzer):  # five questions a call, so every race writes and is heard
        prompts: list = []

        def write(self, system, prompt):
            self.prompts.append(prompt)
            return {"questions": [fresh("Fractions") for _ in range(QUESTIONS_PER_RACE)]}

    maps, points, concepts = MapStore(tmp_path), PointsStore(tmp_path), ConceptStore(tmp_path)
    goal_id = maps.change("sam", lambda m: add_goal(m, "Fractions", "halves")).id
    (tmp_path / "concepts").mkdir()
    (tmp_path / "concepts" / "sam.json").write_text(json.dumps({"schema": 2, "concepts": [
        {"concept": "old idea", "goal": "Fractions", "first": "2026-10-01", "last": "2026-10-01",
         "asked": 1, "right": 0}]}))  # a file from before levels
    quizzer = Recording()
    desk = RaceDesk(quizzer, maps, points, concepts)
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 10_000, 10))
    desk.clock = lambda: float(next(ticks))

    def race(rights):
        r = desk.start("sam", supervised=True)
        for n, ok in enumerate(rights):
            q = r.questions[n]
            desk.pick("sam", r.id, n, q.answer if ok else (q.answer + 1) % 3)

    assert concepts.levels("sam") == {} and "- Fractions (level 3; notes: halves)" in (
        quiz_input(maps.get("sam"), TODAY, True))  # every goal starts at 3
    race([True, True, True, True, False])
    assert concepts.levels("sam") == {goal_id: 4}
    assert "old idea" in [c["concept"] for c in concepts.ledger("sam")]  # the ledger survives
    race([True, True, False, False, False])
    assert "- Fractions (level 4; notes: halves" in quizzer.prompts[-1]  # Claude heard the level
    assert concepts.levels("sam") == {goal_id: 3}
    # regression (review): a broken map or a hand-edited level never stops a race or its award
    r = desk.start("sam", supervised=True)
    for n in range(QUESTIONS_PER_RACE - 1):
        desk.pick("sam", r.id, n, r.questions[n].answer)
    (tmp_path / "maps" / "sam.json").write_text("{broken")
    _, _, awarded = desk.pick("sam", r.id, 4, r.questions[4].answer)
    assert awarded > 0
    data = json.loads((tmp_path / "concepts" / "sam.json").read_text())
    data["levels"] = {"a": {"level": "x", "asked": "y"}, "b": {"level": 99}, "c": None}
    (tmp_path / "concepts" / "sam.json").write_text(json.dumps(data))
    assert concepts.levels("sam") == {"a": 3, "b": MAX_LEVEL}
    concepts.practiced("sam", "a", True)  # counts from a clean start, never a crash


def test_a_strong_goal_at_level_5_moves_up_to_6(tmp_path):
    # v4.6.4: level 5 was the ceiling, answered right far above the 60% target
    concepts = ConceptStore(tmp_path)
    concepts._change("sam", levels=lambda by_goal: by_goal.update(
        {"g": {"level": 5, "right": 0, "asked": 0}}))
    for right in (True, True, True, True, False):  # 4 of 5 right: one level harder
        concepts.practiced("sam", "g", right)
    assert concepts.levels("sam") == {"g": 6} and MAX_LEVEL == 6
    assert "; 6, three steps" in QUIZ_SYSTEM  # the writer knows what level 6 means


def test_a_missed_idea_comes_back_on_schedule(tmp_path):
    # spaced review: a miss is due tomorrow, then 3 days, then 7, then retired
    d0 = date(2026, 10, 22)
    day = lambda n: d0 + timedelta(days=n)  # noqa: E731
    maps, points, concepts = MapStore(tmp_path), PointsStore(tmp_path), ConceptStore(tmp_path)
    gid = maps.change("sam", lambda m: add_goal(m, "Fractions")).id
    idea = "halves of odd numbers"
    concepts.add("sam", [(gid, "Fractions", idea)], d0)
    concepts.answered("sam", gid, idea, False, d0)
    assert concepts.due("sam", d0) == []
    assert concepts.due("sam", day(1)) == [(gid, "Fractions", idea)]

    class Recording(FakeQuizzer):  # asks the due idea again, labelled a little differently
        prompts: list = []

        def write(self, system, prompt):
            self.prompts.append(prompt)
            return {"questions": [fresh("Fractions", concept="half of odd numbers"),
                                  *(fresh("Fractions") for _ in range(QUESTIONS_PER_RACE))]}

    quizzer = Recording()
    desk = RaceDesk(quizzer, maps, points, concepts)
    written = desk._write("sam", True, day(1))
    assert "Due for review" in quizzer.prompts[-1] and idea in quizzer.prompts[-1]
    assert idea in [q.concept for q in written]  # asked again within 14 days, under its label

    for n, after in ((1, day(4)), (4, day(11))):  # each right answer pushes it out
        concepts.answered("sam", gid, idea, True, day(n))
        assert concepts.due("sam", after) == [(gid, "Fractions", idea)]
        assert concepts.due("sam", after - timedelta(days=1)) == []
    concepts.answered("sam", gid, idea, True, day(11))
    assert concepts.due("sam", day(60)) == []  # three right in a row: retired

    # regression (review): a right answer before the idea is due again doesn't move it, so two
    # questions on one idea in a day never step it twice
    concepts.answered("sam", gid, idea, False, day(20))
    concepts.answered("sam", gid, idea, True, day(21))  # due: step 1, back on day 24
    concepts.answered("sam", gid, idea, True, day(21))  # the same day again: no change
    assert concepts.due("sam", day(24)) == [(gid, "Fractions", idea)]
    # regression (review): a different idea with a similar label never takes the due one's,
    # and one question at most takes it
    from lerni.student.race import Question, _as_due

    q = lambda c: Question("Fractions", f"About {c}?", ("1", "2", "3"), 0, "", c)  # noqa: E731
    asked = _as_due([q("halves of even numbers"), q("dividing by 3"), q("half of odd number"),
                     q("halves of odd numbers")],
                    [("Fractions", idea), ("Fractions", "dividing by 2")])
    assert [x.concept for x in asked] == ["halves of even numbers", "dividing by 3", idea,
                                          "halves of odd numbers"]


def test_a_right_key_written_as_a_mixed_number_races(tmp_path):
    # regression (eval): "3 and a half", "3 1/2" and "3½" were read as 3, so a right key worked
    # out as 7 / 2 was dropped as wrong, and half of an odd number was never asked
    from lerni.student.race import _number

    assert [_number(c) for c in ("3 and a half scoops", "3 1/2 cones", "3½", "2 wheels")] == [
        3.5, 3.5, 3.5, 2.0]
    assert _number("3 and a bit") is None  # a mixed number it can't read: the check is skipped
    m = InterestMap()
    add_goal(m, "Fractions")
    odd = fresh("Fractions", question="Half of 7 scoops?", math="7 / 2",
                choices=["3 and a half scoops", "2 scoops", "7 scoops"], answer=0)
    assert len(check_questions({"questions": [odd]}, m)) == 1


def test_the_bonus_comes_by_chance_and_counts_once():
    from lerni.student.race import Bonus, bonus_move, check_bonus

    b = Bonus("Fractions", "why two halves make a whole", "Explain why two halves make a whole.",
              ("two equal parts", "together they make one"))
    m = InterestMap()
    add_goal(m, "Fractions")
    good = {"goal": "Fractions", "concept": b.concept, "question": b.question,
            "key_ideas": list(b.key_ideas)}
    raw = {"bonus": [good, {**good, "key_ideas": ["a"]}, {**good, "goal": "Spelling"}]}
    kept = check_bonus(raw, m)  # one key idea, or a goal not on the map: dropped
    assert [(k.question, k.goal_id) for k in kept] == [(b.question, m.find("Fractions").id)]

    def race_with(rights, lucky=False):
        race = new_race([Q] * QUESTIONS_PER_RACE)
        race.bonus, race.lucky = b, lucky
        for n, ok in enumerate(rights):
            answer(race, n, 0 if ok else 1)
        return race

    # regression (review): being last brought the bonus, so losing on purpose paid more
    assert not race_with([False] * 3).bonus_live
    behind = race_with([False] * 3, lucky=True)  # drawn at the start: question 4 is the bonus
    assert behind.bonus_live and public(behind)["bonus"] == b.question
    assert "equal parts" not in str(public(behind))  # the page never sees the key ideas
    assert answer(behind, 3, 0) is None  # multiple choice waits for the bonus
    me = behind.me
    turn = bonus_move(behind, "nailed", "Nailed it!")
    assert turn.right and behind.me > me and behind.answered == 4 and behind.right == 1
    assert bonus_move(behind, "nailed", "again") is None and not behind.bonus_live  # once only
    assert race_with([True] * 3, lucky=True).bonus_live  # ahead or behind alike
    ahead = race_with([True] * 3)
    assert not ahead.bonus_live and answer(ahead, 3, 0) is not None  # otherwise, as before
    tried = race_with([False] * 3, lucky=True)
    me = tried.me
    assert not bonus_move(tried, "tried", "Good try.").right and tried.me - me == pytest.approx(0.7)


def test_a_bonus_answer_is_graded_safely(tmp_path):
    from lerni.student.race import BONUS_POINTS, CARE_LINE
    from lerni.student.results import ResultsLog

    class Writer(FakeQuizzer):  # five questions and one bonus a call, so each race writes
        def write(self, system, prompt):
            self.calls += 1
            return {"questions": [fresh("Fractions") for _ in range(QUESTIONS_PER_RACE)],
                    "bonus": [{"goal": "Fractions", "concept": f"why halves {self.calls}",
                               "question": "Explain why two halves make a whole.",
                               "key_ideas": ["two equal parts", "together they make one"]}]}

    class Grader:
        def __init__(self):
            self.calls, self.reply = [], {"tier": "nailed", "line": "Nailed it!", "care": False}

        def write(self, system, prompt, schema=None, timeout=None):
            self.calls.append(prompt)
            if self.reply is None:
                raise TimeoutError("too slow")
            return self.reply

    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    goal = maps.change("sam", lambda m: add_goal(m, "Fractions"))
    grader = Grader()
    from lerni.student.logs import ConversationLog as Log

    desk = RaceDesk(Writer(), maps, points, ConceptStore(tmp_path), results=ResultsLog(tmp_path),
                    grader=grader, log=Log(tmp_path))
    desk.prefill = lambda *args: None
    desk.rng = Lucky()
    ticks = iter(range(0, 10_000, 10))
    desk.clock = lambda: float(next(ticks))

    def at_bonus():
        race = desk.start("sam", supervised=True)
        for n in range(3):  # the bonus was drawn, so question 4 is it
            desk.pick("sam", race.id, n, (race.questions[n].answer + 1) % 3)
        assert race.bonus_live
        return race

    race = at_bonus()  # blank or emojis: nothing to grade, never called wrong
    _, turn, awarded = desk.answer_bonus("sam", race.id, 3, " 🙂🙂 ")
    assert (race.bonus_tier, awarded, grader.calls) == ("none", 0, []) and not turn.right

    race = at_bonus()
    secret = "Because 2 equal parts fit together into 1 whole pizza, xyzzy"
    _, turn, awarded = desk.answer_bonus("sam", race.id, 3, secret)
    assert turn.right and awarded == BONUS_POINTS["nailed"] and len(grader.calls) == 1
    assert desk.answer_bonus("sam", race.id, 3, secret)[2] == 0  # a double send: once only
    assert date.today().isoformat() in maps.get("sam").get(goal.id).explained
    assert not any("xyzzy" in p.read_text(errors="ignore")  # the answer is never on disk
                   for p in tmp_path.rglob("*") if p.is_file())

    grader.reply = None  # the grader fails: a real try, never a zero
    race = at_bonus()
    _, turn, awarded = desk.answer_bonus("sam", race.id, 3, "halves are the same size")
    assert race.bonus_tier == "tried" and awarded == BONUS_POINTS["tried"]
    assert awarded == 5 and "couldn't read" in turn.why  # v3.32: an honest try earns 5 ⭐
    assert "+5" not in turn.why  # the ⭐ is said once, below
    # regression (review): an answer that couldn't be graded was kept nowhere, worry or not
    kept = [r for r in Log(tmp_path).read("sam") if "same size" in r.get("answer", "")]
    assert kept and kept[0]["tags"] == {"bonus": "ungraded"}

    grader.reply = {"tier": "care", "line": "Great!", "care": False}  # care, however it's said
    race = at_bonus()
    assert desk.answer_bonus("sam", race.id, 3, "I feel scared")[0].bonus_tier == "care"

    grader.reply = {"tier": "nailed", "line": "Great!", "care": True}  # worry comes first
    race = at_bonus()
    _, turn, awarded = desk.answer_bonus("sam", race.id, 3, "someone keeps hurting me")
    assert race.bonus_tier == "care" and turn.why == CARE_LINE and awarded == 0  # no reward
    # regression (review): a worry left no trace; like Chat's, it's kept in the conversation log
    from lerni.student.logs import ConversationLog

    assert any("hurting me" in r.get("answer", "") for r in ConversationLog(tmp_path).read("sam"))
    assert '"care": true' in (tmp_path / "results" / "sam.jsonl").read_text()
    # regression (review): an unread answer was logged only after the points, so a failed
    # award lost it
    grader.reply = None
    used, race = race.bonus, desk.start("sam", supervised=True)
    race.bonus = used  # the writer's bonuses are used up: the last one again
    for n in range(3):
        desk.pick("sam", race.id, n, race.questions[n].answer)
    assert race.bonus_live
    real = desk.points.award
    desk.points.award = lambda *args, **kwargs: (_ for _ in ()).throw(OSError("disk"))
    with pytest.raises(OSError):
        desk.answer_bonus("sam", race.id, 3, "nobody helps me qqmark")  # couldn't be read
    desk.points.award = real
    assert any("qqmark" in r.get("answer", "") for r in ConversationLog(tmp_path).read("sam"))


def test_held_questions_last_past_midnight(tmp_path):
    # regression: held questions were dropped at midnight, so a day's first race waited a minute
    quizzer = FakeQuizzer()
    desk, _ = desk_for(tmp_path, quizzer)
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    desk.start("sam", supervised=True, today=TODAY)  # ten written: five race, five held
    desk.start("sam", supervised=True, today=TODAY + timedelta(days=1))
    assert quizzer.calls == 1
    desk.start("sam", supervised=True, today=TODAY + timedelta(days=2))  # none held: a new set
    assert quizzer.calls == 2
    desk.maps.change("sam", lambda m: [add_goal(m, "Decimals"),  # Fractions gone overnight
                                       remove(m, m.find("Fractions").id)])
    with pytest.raises(RaceUnavailable):
        desk.start("sam", supervised=True, today=TODAY + timedelta(days=3))


def test_writing_ahead_counts_only_questions_that_still_fit(tmp_path):
    # review: held questions on a goal removed overnight hid the need to write ahead
    quizzer = FakeQuizzer()
    desk, _ = desk_for(tmp_path, quizzer)
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    real_prefill, desk.prefill = desk.prefill, lambda *args: None
    desk.start("sam", supervised=True)  # five held
    desk.maps.change("sam", lambda m: [add_goal(m, "Decimals"),
                                       remove(m, m.find("Fractions").id)])
    real_prefill("sam", supervised=True)
    writing = desk._busy.get("sam")
    assert writing is not None and writing.wait(5)  # it wrote, not trusting the five stale ones
    assert quizzer.calls > 1


def test_a_race_tap_never_writes_while_another_write_runs(tmp_path, monkeypatch):
    # review: a tap whose wait ran out started a second Claude call beside the first
    import threading

    import lerni.student.race as race_module

    release = threading.Event()

    class SlowQuizzer(FakeQuizzer):
        def write(self, system, prompt):
            release.wait(5)
            return super().write(system, prompt)

    quizzer = SlowQuizzer()
    desk, _ = desk_for(tmp_path, quizzer)
    monkeypatch.setattr(race_module, "QUIZ_WAIT_SECONDS", 0.05)
    desk.prefill("sam", supervised=True)  # sign-in: writing, slowly
    with pytest.raises(RaceUnavailable):
        desk.start("sam", supervised=True)
    release.set()
    desk._busy.get("sam", threading.Event()).wait(5)
    assert quizzer.calls == 1


def test_each_set_goes_to_due_goals_mixed_by_area(tmp_path):
    # v3.28: boxes move with answers; v4.6.3: a set takes the goals furthest behind their
    # share, at most 2 from one area
    from lerni.student.concepts import ConceptStore
    from lerni.student.race import pick_goals, quiz_input

    m = InterestMap()
    names = ("Fractions", "Place value", "Nouns", "Rain", "Decimals")
    added = {name: add_goal(m, name) for name in names}
    for name, area in (("Fractions", "Math"), ("Place value", "Math"), ("Nouns", "Language"),
                       ("Rain", "Science"), ("Decimals", "Math")):
        added[name].area = area
    concepts = ConceptStore(tmp_path)
    ids = {n: e.id for n, e in added.items()}
    concepts.raced("sam", {ids["Rain"]: (2, 2)}, TODAY)  # all right: 3 days
    concepts.raced("sam", {ids["Nouns"]: (1, 2)}, TODAY)  # half: back tomorrow
    schedule = concepts.schedule("sam")
    assert schedule[ids["Rain"]] == (TODAY + timedelta(days=3), 1)
    assert schedule[ids["Nouns"]] == (TODAY + timedelta(days=1), 0)
    concepts.raced("sam", {ids["Rain"]: (1, 1)}, TODAY)  # review: early, so no second box
    assert concepts.schedule("sam")[ids["Rain"]] == (TODAY + timedelta(days=3), 1)
    from lerni.student.interests import set_area  # review: one spelling per area

    assert set_area(m, ids["Rain"], "math").area == "Math"
    # v4.6.3: never-asked goals are furthest behind, but only 2 Math ones; then Nouns,
    # asked less than Rain
    picked = pick_goals(m, {ids["Rain"]: (3, 3), ids["Nouns"]: (2, 1)}, k=3)
    got = [e.name for e in picked]
    assert got[2] == "Nouns" and set(got[:2]) <= {"Fractions", "Place value", "Decimals"}
    prompt = quiz_input(m, TODAY, True, goals=[e.name for e in picked])
    assert "Nouns" in prompt and "Rain" not in prompt
    # a finished race moves its goal's box
    desk, _ = desk_for(tmp_path / "desk", FakeQuizzer())
    desk.concepts = ConceptStore(tmp_path / "desk")
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    race = desk.start("sam", supervised=True, today=TODAY)
    for n in range(QUESTIONS_PER_RACE):
        desk.pick("sam", race.id, n, race.questions[n].answer)
    goal_id = desk.maps.get("sam").find("Fractions").id
    assert desk.concepts.schedule("sam")[goal_id][1] == 1  # all right: one box up


def test_a_question_is_read_aloud_once_and_only_on_screen(tmp_path):
    # v3.29: 🔊 reads the question on screen and its choices, from memory after the first time
    from lerni.student.race import Bonus
    from tests.student.test_voice import FakeSpeech

    desk, _ = desk_for(tmp_path, FakeQuizzer())
    desk.speech = speech = FakeSpeech()
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    race = desk.start("sam", supervised=True, today=TODAY)
    q = race.questions[0]
    assert desk.read_aloud("sam", race.id, 0) == b"audio"
    assert speech.spoken == [f"Question 1. {q.question} {q.choices[0]}, {q.choices[1]}, "
                             f"or {q.choices[2]}?"]
    assert desk.read_aloud("sam", race.id, 0) == b"audio" and len(speech.spoken) == 1  # cached
    assert desk.read_aloud("sam", race.id, 1) is None  # not on screen yet
    assert desk.read_aloud("sam", "another-race", 0) is None
    assert desk.read_aloud("kim", race.id, 0) is None  # someone else's race
    race.bonus = Bonus("Fractions", "halves", "Why are halves equal?", ("same size", "two"))
    race.answered, race.bonus_live = 3, True
    desk.read_aloud("sam", race.id, 3)
    assert speech.spoken[-1] == "Bonus question. Why are halves equal?"


def test_a_wrong_answer_is_said_out_loud_and_only_then(tmp_path):
    # v3.30: after a wrong answer the right one and why are spoken, even on the last question
    from tests.student.test_voice import FakeSpeech

    desk, _ = desk_for(tmp_path, FakeQuizzer())
    desk.speech = speech = FakeSpeech()
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    race = desk.start("sam", supervised=True, today=TODAY)
    q = race.questions[0]
    desk.pick("sam", race.id, 0, (q.answer + 1) % 3)  # wrong
    assert desk.read_why("sam", race.id, 0) == b"audio"
    assert speech.spoken == [f"{miss_opener(race, 0)} It's {q.choices[q.answer]}. {q.why}"]
    assert desk.read_why("sam", race.id, 0) == b"audio" and len(speech.spoken) == 1  # cached
    desk.pick("sam", race.id, 1, race.questions[1].answer)  # right
    assert desk.read_why("sam", race.id, 1) is None
    assert desk.read_why("sam", race.id, 0) is None  # not the last answer any more
    for n in range(2, QUESTIONS_PER_RACE):
        last = race.questions[n]
        desk.pick("sam", race.id, n, (last.answer + 1) % 3)  # the last one wrong: race over
    assert race.done and desk.read_why("sam", race.id, QUESTIONS_PER_RACE - 1) == b"audio"


def test_wrong_answers_open_with_varied_words():
    # v3.32: every wrong answer opened with "Not this time"
    race = new_race([Q] * QUESTIONS_PER_RACE)
    answer(race, 0, 1)
    answer(race, 1, 1)
    assert miss_opener(race, 0) != miss_opener(race, 1)  # never twice in a row
    firsts = set()
    for _ in range(30):
        other = new_race([Q] * QUESTIONS_PER_RACE)
        answer(other, 0, 1)
        firsts.add(miss_opener(other, 0))
    assert len(firsts) > 2  # races start in different places


def test_a_reading_that_finishes_after_an_answer_is_dropped(tmp_path):
    # review: a clip still being made when the student answered played over the next question
    desk, _ = desk_for(tmp_path, FakeQuizzer())
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 1000, 10))
    desk.clock = lambda: float(next(ticks))
    race = desk.start("sam", supervised=True, today=TODAY)

    class Slow:
        def speak(self, text):  # the student answers while the voice is still speaking
            desk.pick("sam", race.id, 0, race.questions[0].answer)
            return b"audio"

    desk.speech = Slow()
    assert desk.read_aloud("sam", race.id, 0) is None
    assert desk._spoken.get("sam", ("", {}))[1].get(0) is None  # not kept for later either


def test_each_bonus_is_graded_against_its_own_students_set_asides(tmp_path):
    # regression (review): one shared map meant Alice's grade was checked against Bob's
    import threading

    class Writer(FakeQuizzer):
        def write(self, system, prompt):
            return {"questions": [fresh("Fractions") for _ in range(QUESTIONS_PER_RACE)],
                    "bonus": [{"goal": "Fractions", "concept": uuid.uuid4().hex[:12],
                               "question": "Explain why two halves make a whole.",
                               "key_ideas": ["two equal parts", "together they make one"]}]}

    waiting, bob_done = threading.Event(), threading.Event()

    class Grader:  # Alice's grade waits until Bob's is done
        def write(self, system, prompt, schema=None, timeout=None):
            if "alice says" in prompt:
                waiting.set()
                bob_done.wait(5)
            return {"tier": "partly", "line": "Like sharks sharing halves.", "care": False}

    maps, points = MapStore(tmp_path), PointsStore(tmp_path)
    for who in ("alice", "bob"):
        maps.change(who, lambda m: add_goal(m, "Fractions"))
    maps.change("alice", lambda m: remove(m, add_interest(m, "sharks").id))
    desk = RaceDesk(Writer(), maps, points, grader=Grader())
    desk.prefill = lambda *args: None
    desk.rng = Lucky()
    races = {}
    for who in ("alice", "bob"):
        races[who] = race = desk.start(who, supervised=True)
        for n in range(3):
            desk.pick(who, race.id, n, race.questions[n].answer)
            desk._last_tap.clear()  # not a double tap
    turns = {}
    alice = threading.Thread(target=lambda: turns.update(
        alice=desk.answer_bonus("alice", races["alice"].id, 3, "alice says halves")[1]))
    alice.start()
    assert waiting.wait(5)
    turns["bob"] = desk.answer_bonus("bob", races["bob"].id, 3, "bob says halves")[1]
    bob_done.set()
    alice.join(5)
    assert "sharks" in turns["bob"].why and "sharks" not in turns["alice"].why


def stable_desk(tmp_path, quizzer=None):
    from lerni.student.results import ResultsLog

    maps = MapStore(tmp_path)
    goal = maps.change("sam", lambda m: add_goal(m, "Fractions", "halves"))
    desk = RaceDesk(quizzer or FakeQuizzer(), maps, PointsStore(tmp_path), ConceptStore(tmp_path),
                    results=ResultsLog(tmp_path))
    desk.prefill = lambda *args: None
    ticks = iter(range(0, 10_000, 10))
    desk.clock = lambda: float(next(ticks))
    return desk, maps, goal


def test_a_renamed_goal_keeps_its_history(tmp_path):
    # review (v3.7-v3.29): a goal was found by name at answer time, so a rename lost the link
    from lerni.student.interests import rename

    desk, maps, goal = stable_desk(tmp_path)
    race = desk.start("sam", supervised=True, today=TODAY)
    maps.change("sam", lambda m: rename(m, goal.id, "Halves and quarters"))
    for n in range(QUESTIONS_PER_RACE):
        desk.pick("sam", race.id, n, race.questions[n].answer)
    answers = [r for r in desk.results.read("sam") if "right" in r]
    assert len(answers) == QUESTIONS_PER_RACE and {r["goal_id"] for r in answers} == {goal.id}
    assert {r["goal"] for r in answers} == {"Halves and quarters"}  # today's name, for the week
    assert desk.concepts.levels("sam") == {goal.id: 4}  # five right: one level up, on its id
    assert {c["goal_id"] for c in desk.concepts.ledger("sam")} == {goal.id}


def test_the_same_idea_under_two_goals_stays_two(tmp_path):
    # review (v3.7-v3.29): the ledger was keyed by label alone
    concepts = ConceptStore(tmp_path)
    old = tmp_path / "concepts" / "sam.json"
    old.parent.mkdir(parents=True)
    old.write_text('{"schema": 3, "concepts": [{"concept": "speed", "goal": "Cars", '
                   '"first": "2026-10-01", "last": "2026-10-01", "asked": 2, "right": 1}]}')
    both = [("e1", "Cars", "Speed"), ("e2", "Running", "speed")]
    assert concepts.add("sam", both, TODAY) == [3, 1]
    concepts.answered("sam", "e2", "speed", False, TODAY)
    ledger = {c["goal_id"]: c for c in concepts.ledger("sam")}
    assert (ledger["e1"]["asked"], ledger["e1"]["right"]) == (3, 1)  # the old entry, adopted
    assert "due" not in ledger["e1"] and ledger["e2"]["due"]  # each idea its own review
    assert concepts.due("sam", TODAY + timedelta(days=1)) == [("e2", "Running", "speed")]


def test_held_questions_follow_their_goals_notes(tmp_path):
    # review (v3.7-v3.29): questions written ahead raced after the notes changed
    from lerni.student.interests import set_notes
    from lerni.student.race import fits

    desk, maps, goal = stable_desk(tmp_path)
    other = maps.change("sam", lambda m: add_goal(m, "Spelling", "short words"))
    desk._write = lambda *args: [*[q for q in check_questions(
        {"questions": [fresh("Fractions") for _ in range(5)] + [fresh("Spelling")]},
        maps.get("sam"))]]
    held = desk._write("sam", True, TODAY)
    assert all(fits(q, maps.get("sam")) for q in held)
    maps.change("sam", lambda m: set_notes(m, other.id, "long words"))
    assert [fits(q, maps.get("sam")) for q in held] == [True] * 5 + [False]
    maps.change("sam", lambda m: set_notes(m, goal.id, "quarters"))
    assert not any(fits(q, maps.get("sam")) for q in held)


def test_a_broken_concepts_file_is_moved_aside(tmp_path):
    # review (v3.7-v3.29): a broken file read as empty, and the next race overwrote it
    desk, maps, goal = stable_desk(tmp_path)
    broken = tmp_path / "concepts" / "sam.json"
    broken.parent.mkdir(parents=True)
    broken.write_text('{"schema": 3, "concepts": [')
    race = desk.start("sam", supervised=True, today=TODAY)
    assert race is not None and len(desk.concepts.ledger("sam")) == QUESTIONS_PER_RACE
    aside = list(broken.parent.glob("sam.broken-*.json"))
    assert len(aside) == 1 and aside[0].read_text() == '{"schema": 3, "concepts": ['


def test_an_old_review_under_a_merged_goal_is_adopted(tmp_path):
    # regression (review): an old entry under a name now an alias was never adopted, so its
    # review never cleared
    desk, maps, _ = stable_desk(tmp_path)

    def insects(m):
        e = add_goal(m, "Insects")
        e.aliases.append("Bugs")
        return e

    goal = maps.change("sam", insects)
    old = tmp_path / "concepts" / "sam.json"
    old.parent.mkdir(parents=True)
    old.write_text('{"schema": 3, "concepts": [{"concept": "metamorphosis", "goal": "Bugs", '
                   '"first": "2026-10-01", "last": "2026-10-01", "asked": 1, "right": 0, '
                   '"step": 0, "due": "2026-10-02"}]}')
    assert desk._due("sam", maps.get("sam"), TODAY) == [("Insects", "metamorphosis")]
    assert desk.concepts.add("sam", [(goal.id, "Insects", "metamorphosis")], TODAY) == [2]
    desk.concepts.answered("sam", goal.id, "metamorphosis", True, TODAY)
    assert len(desk.concepts.ledger("sam")) == 1 and desk.concepts.due("sam", TODAY) == []


def test_the_question_the_bonus_replaces_is_not_counted_as_asked(tmp_path):
    # regression (review): question 4 went back unasked but was counted, so it came back
    # as attempt 2
    from lerni.student.race import BONUS_AT

    class Writer(FakeQuizzer):
        def write(self, system, prompt):
            return {"questions": [fresh("Fractions") for _ in range(10)],
                    "bonus": [{"goal": "Fractions", "concept": "why halves",
                               "question": "Explain why two halves make a whole.",
                               "key_ideas": ["two equal parts", "together they make one"]}]}

    desk, maps, _ = stable_desk(tmp_path, Writer())
    desk.grader, desk.rng = object(), Lucky()
    race = desk.start("sam", supervised=True, today=TODAY)
    assert race.lucky and race.bonus is not None
    asked = {c["concept"] for c in desk.concepts.ledger("sam")}
    assert race.questions[BONUS_AT].concept not in asked and len(asked) == QUESTIONS_PER_RACE - 1
    assert race.attempts[BONUS_AT] is None and race.attempts[0] == 1


class ProbeQuizzer(FakeQuizzer):
    """Eight goal questions and six probes: two good, one on the map, one set aside, one
    probed lately, and one that isn't a name."""

    def __init__(self):
        super().__init__()
        self.prompts = []

    def write(self, system, prompt):
        self.calls += 1
        self.prompts.append(prompt)
        probes = ("earthquakes", "geysers", "volcanoes", "lava flows", "magma", "rocks!?")
        return {"questions": [*(fresh("Fractions") for _ in range(8)),
                              *(fresh("", probe=p) for p in probes)]}


def probe_desk(tmp_path):
    desk, maps, _ = stable_desk(tmp_path, ProbeQuizzer())
    today = date.today()

    def setup(m):  # a loved interest to probe beside, and a set-aside
        add_interest(m, "volcanoes").days = [today.isoformat()]
        remove(m, add_interest(m, "lava").id)
    maps.change("sam", setup)
    desk.results.add("sam", {"day": (today - timedelta(days=5)).isoformat(), "probe": "magma",
                             "right": True})  # probed lately
    desk.rng = random.Random(1)
    return desk, maps, today


def test_a_probe_is_checked_asked_once_and_never_counted(tmp_path):
    import json

    desk, maps, today = probe_desk(tmp_path)
    race = desk.start("sam", supervised=True, today=today)
    prompt = desk.quizzer.prompts[0]
    assert "Nearby ideas to try" in prompt and "volcanoes" in prompt.split("Nearby")[1]
    assert "Recently probed, choose others: magma" in prompt
    probes = [(i, q.probe) for i, q in enumerate(race.questions) if q.probe]
    assert len(probes) == 1 and probes[0][0] in (1, 2)  # never question 4, the bonus's
    assert probes[0][1] in ("earthquakes", "geysers")
    held = [q.probe for q in desk._held("sam", today) if q.probe]
    assert sorted([probes[0][1], *held]) == ["earthquakes", "geysers"]  # the rest dropped
    for n in range(QUESTIONS_PER_RACE):
        desk.pick("sam", race.id, n, race.questions[n].answer)
    asked = [c for cs in desk.concepts.asked_by_goal("sam", today).values() for c in cs]
    assert race.questions[probes[0][0]].concept not in asked  # not in the concept ledger
    assert len(asked) == QUESTIONS_PER_RACE - 1
    lines = [json.loads(x) for x in (tmp_path / "results" / "sam.jsonl").read_text().splitlines()]
    probed = [x for x in lines if x.get("race") == race.id and x.get("probe")]
    assert len(probed) == 1 and probed[0]["goal"] == "" and probed[0]["goal_id"] == ""
    assert probed[0]["right"] is True and "What is" not in json.dumps(lines)
    # a held probe whose topic joins the map is dropped before it races
    maps.change("sam", lambda m: add_interest(m, held[0]))
    assert not [q for q in desk._held("sam", today) if q.probe and desk_fits(q, maps)]


def desk_fits(q, maps):
    from lerni.student.race import fits

    return fits(q, maps.get("sam"))


def test_a_probe_tap_opens_chat_and_is_logged(tmp_path):
    import json

    from lerni.student.conversation import Conversations

    desk, _, today = probe_desk(tmp_path)
    race = desk.start("sam", supervised=True, today=today)
    for n in range(QUESTIONS_PER_RACE):
        desk.pick("sam", race.id, n, race.questions[n].answer)
    topic = next(q.probe for q in race.questions if q.probe)
    assert desk.probes_after("sam", race, today)[0] == topic

    class NoModel:
        def stream(self, system, turns):
            raise AssertionError("a tap never asks Claude")

    chats = Conversations(NoModel())
    assert desk.tap_probe("sam", "rocks", today) is None  # never offered
    opener = desk.tap_probe("sam", topic, today)
    assert opener == f"Let's talk about {topic}! What do you already know about it?"
    chats.open_with("sam", opener)
    chats.open_with("sam", opener)  # a double tap
    assert [(t.role, t.text) for t in chats.history("sam")] == [("assistant", opener)]
    lines = [json.loads(x) for x in (tmp_path / "results" / "sam.jsonl").read_text().splitlines()]
    assert {"day": today.isoformat(), "probe_tap": topic} in lines


def test_review_regressions_probes_need_a_source_are_capped_and_a_refused_tap_isnt_kept(tmp_path):
    from lerni.student.conversation import Conversations

    m = InterestMap()
    add_goal(m, "Fractions")
    raw = {"questions": [fresh("Fractions"), fresh("", probe="earthquakes")]}
    assert not [q for q in check_questions(raw, m) if q.probe]  # nothing nearby: no probe
    many = {"questions": [*(fresh("", probe=p) for p in ("caves", "tides", "comets", "dunes")),
                          fresh("Fractions", probe="Fractions")]}  # a rejected probe
    kept = check_questions(many, m, probes=True)
    assert len(kept) == 2 and all(q.probe for q in kept)  # at most 2 a set; the rejected one gone
    twins = {"questions": [fresh("", probe="caves"), fresh("", probe="caves")]}
    spare = []
    check_questions(twins, m, probes=True, spare=spare)
    assert not [q for q in spare if q.probe == "caves"]  # one topic is never held twice

    desk, maps, today = probe_desk(tmp_path)
    for _ in range(4):  # held probes never pile up
        race = desk.start("sam", supervised=True, today=today)
        for n in range(QUESTIONS_PER_RACE):
            desk.pick("sam", race.id, n, race.questions[n].answer)
        assert sum(1 for q in desk._held("sam", today) if q.probe) <= 2
    topic = desk.probes_after("sam", race, today)[0]

    class Busy:
        def open_with(self, username, text):
            return False  # still answering

    assert desk.tap_probe("sam", topic, today, keep=lambda s: Busy().open_with("sam", s)) is None
    assert desk.probes_after("sam", race, today)[0] == topic  # still offered, not logged as chosen
    chats = Conversations(FakeQuizzer())
    assert desk.tap_probe("sam", topic, today, keep=lambda s: chats.open_with("sam", s))


def test_one_miss_moves_a_goal_back_one_box_not_to_daily(tmp_path):
    # regression (v3.42): at level 5 one near miss a race sent a strong goal back to box 0 daily
    from lerni.student.concepts import ConceptStore

    concepts = ConceptStore(tmp_path)
    for day in range(3):  # all right three times: box 3
        concepts.raced("sam", {"g1": (2, 2)}, TODAY + timedelta(days=30 * day))
    later = TODAY + timedelta(days=90)
    concepts.raced("sam", {"g1": (1, 2)}, later)  # one miss of two
    assert concepts.schedule("sam")["g1"] == (later + timedelta(days=7), 2)


def test_every_set_plans_a_bridge_each_race_gets_one_and_the_writer_sees_every_car_fact():
    # v4.19.1: the idea behind an interest, guaranteed in code, not left to the prompt
    import random

    from lerni.student.garage import Car
    from lerni.student.race import BRIDGE, WRITE_SIZE, Question, _facts, line_up, roll

    assert all(any(s.fmt == BRIDGE for s in roll(random.Random(i), WRITE_SIZE))
               for i in range(20))
    plain = [Question("Fractions", f"Q{i}?", ("1", "2", "3"), 0, "why") for i in range(6)]
    bridge = Question("Speed", "Why does a turbo help?", ("air", "paint", "seats"), 0, "why",
                      format=BRIDGE)
    first, rest = line_up([*plain, bridge], random.Random(1))
    assert bridge in first and len(first) == 5 and plain[4] in rest  # swapped out, not lost
    car = Car("f", "Ferrari 296 GTB", 140, "#000", "", 338250, 2.4, "twin-turbo V6", 819,
              top_speed_mph=205, weight_lb=3400, year=2022, country="Italy")
    assert all(x in _facts(car) for x in ("top speed 205 mph", "3,400 lb", "2022", "Italy"))
