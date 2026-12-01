"""Stat duel (v4.23): the hands, the round's winner, the questions by level, and exact checks."""

import json
import random

from lerni.student.duel import (
    BY_KEY,
    QUICK,
    ROUNDS,
    DuelDesk,
    DuelStore,
    Question,
    check,
    question,
)
from lerni.student.garage import Garage
from lerni.student.points import PointsStore


def _garage(tmp_path):
    # mine (owned), push (more hp, slower 0–60), and a covered car the bot must never play
    cars = [
        {"id": "mine", "name": "Mine GT", "usd": 100000, "zero_to_60": 3.0, "power_hp": 647,
         "top_speed_mph": 216, "picture": "m.webp"},
        {"id": "push", "name": "Push V12", "usd": 120000, "zero_to_60": 3.4, "power_hp": 789,
         "top_speed_mph": 211, "picture": "p.webp"},
        {"id": "zap", "name": "Zap EV", "usd": 90000, "zero_to_60": 2.5, "power_hp": 572,
         "top_speed_mph": 198, "picture": "z.webp"},
        {"id": "secret", "name": "Secret", "usd": 95000, "zero_to_60": 2.0, "power_hp": 900,
         "top_speed_mph": 250, "picture": "s.webp", "coming": True},
    ]
    (tmp_path / "cars").mkdir()
    for c in cars:  # a car loads only with its picture
        (tmp_path / "cars" / c["picture"]).write_bytes(b"RIFF")
    (tmp_path / "garage.json").write_text(json.dumps({"cars": cars}))
    return Garage(tmp_path)


def test_a_duel_plays_meanings_first_scores_by_the_stat_and_moves_the_level(tmp_path):
    garage, points, store = _garage(tmp_path), PointsStore(tmp_path), DuelStore(tmp_path)
    points.buy("sam", "mine", 0)  # their only real car
    desk = DuelDesk(garage, points, store, rng=random.Random(1))
    d = desk.start("sam")
    assert len(d.rounds) == ROUNDS
    assert {m for m, _ in d.rounds} == {"mine"} and {t for _, t in d.rounds} <= {"push", "zap"}
    desk.pick("sam", d.id, 0, QUICK)  # 0–60: fewer seconds wins
    assert (d.you, d.bot) == ((1, 0) if d.rounds[0][1] == "push" else (0, 1))
    assert d.q.kind == "meaning"  # level 1: what the stats mean, before any maths
    for n in range(ROUNDS):  # every answer right: 5 ⭐ and the level climbs
        if n:
            desk.pick("sam", d.id, n, "power_hp")
        desk.answer("sam", d.id, n, d.q.answer)
        desk.next("sam", d.id, n)
    assert d.done and d.stars == ROUNDS and points.get("sam").balance == ROUNDS
    assert store.get("sam")["level"] == 2


def test_questions_teach_push_versus_launch_and_check_decimals_exactly(tmp_path):
    garage = _garage(tmp_path)
    mine, push, zap = garage.car("mine"), garage.car("push"), garage.car("zap")
    asked = {question(1, BY_KEY[QUICK], mine, push, random.Random(s)).prompt for s in range(20)}
    assert any("more horsepower, but" in p for p in asked)  # more push isn't always quicker
    q = question(5, BY_KEY[QUICK], mine, zap, random.Random(0))  # level 5: seconds quicker
    assert (q.kind, q.answer, q.why) == ("seconds", "0.5", "3.0 − 2.5 = 0.5 seconds")
    assert check(q, " .50 s") and not check(q, "0.6") and not check(q, "½")
    r = question(3, BY_KEY["power_hp"], mine, push, random.Random(0))  # hp rounds to hundreds
    assert (r.answer, r.why) == ("600", "647 is closer to 600 than to 700.")
    assert check(Question("more", "", "142", ""), "142 hp")
