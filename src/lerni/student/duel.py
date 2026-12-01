"""Stat duel (v4.23): the student's own cars against a bot's, one stat a round (spec 09c).

Each round the student picks the stat they think wins, the bot's card flips, then one
question set by the duel's level: what the stats mean first (horsepower, acceleration, top
speed), then comparing, rounding, and differences. Fixed maths and no Claude calls; numbers
are read as ``Decimal``, so 3.0 − 2.5 is exactly 0.5. Standard library only.
"""

from __future__ import annotations

import random
import re
import threading
import time
import uuid
from collections.abc import Sequence
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from lerni.student.garage import Car, Garage
from lerni.student.jsonfiles import read_json, write_json_atomic
from lerni.student.points import PointsStore
from lerni.student.race import note_answer
from lerni.student.students import check_username, default_data_dir

ROUNDS = 5
MAX_LEVEL = 5  # 1 meanings, 2 who wins, 3 rounding, 4 how many more, 5 seconds quicker too
POWER, SPEED, QUICK = "power_hp", "top_speed_mph", "zero_to_60"


@dataclass(frozen=True)
class Stat:
    """One stat a round can be played on."""

    key: str  # the Car field
    label: str
    means: str  # the few words on every card
    unit: str
    higher_wins: bool


STATS = (
    Stat(POWER, "Horsepower", "the engine's push", "hp", True),
    Stat(QUICK, "0–60", "how quick from a stop", "s", False),  # fewer seconds is quicker
    Stat(SPEED, "Top speed", "the fastest it can go", "mph", True),
)
BY_KEY = {s.key: s for s in STATS}
LABELS = tuple(s.label for s in STATS)  # a meaning question's 3 buttons, always this order

# what each stat is, said after a meaning answer (uses the word acceleration, as asked)
WHY = {
    POWER: "Horsepower is the engine's push: how hard it can drive the car.",
    QUICK: "0–60 is acceleration: how fast the speed goes up from a stop.",
    SPEED: "Top speed is the fastest a car can ever go.",
}
# hand-written meaning questions, checked once, never generated: (prompt, answer's stat)
WHAT = {
    POWER: "Which stat tells you how strong the engine's push is?",
    QUICK: "Which stat tells you how quickly a car gets going from a stop?",
    SPEED: "Which stat tells you the fastest a car can ever go?",
}
WHERE = (
    ("A short race from a stop: which stat matters most?", QUICK),
    ("A long, straight road: which stat tells you who is fastest in the end?", SPEED),
    ("Climbing a steep hill quickly: which stat helps most?", POWER),  # power = push × speed
)
_NUMBER = re.compile(r"\d{0,6}(\.\d{0,3})?")  # "75", "0.5", ".5", "600."
_UNITS = ("seconds", "second", "secs", "sec", "mph", "hp", "s")  # longest first


def value(c: Car, key: str) -> Decimal:
    """A car's stat as an exact number; 0 when unknown. A float goes through its text, so
    2.5 stays 2.5."""
    return Decimal(str(getattr(c, key) or 0))


def show(d: Decimal) -> str:
    """A number as it's typed back: "0.5", "647", "100"; no commas, so answers compare."""
    return format(d.normalize(), "f")  # 0.50 -> 0.5, 1E+2 -> 100


def say(stat: Stat, d: Decimal) -> str:
    """A stat with its unit: "647 hp", "2.5 s"."""
    return f"{show(d)} {stat.unit}" if stat.key != QUICK else f"{d} s"  # 0–60 keeps its tenth


def playable(c: Car) -> bool:
    """A real car with at least one stat to play."""
    return bool(c.usd) and any(value(c, s.key) for s in STATS)


def hand(garage: Garage, owned: Sequence[str]) -> list[Car]:
    """The student's cards: their own real cars with a stat to play."""
    return [c for c in garage.cars if c.id in owned and playable(c)]


def deck(garage: Garage, owned: Sequence[str], arrived: Sequence[str]) -> list[Car]:
    """The bot's cards: any garage car here with all 3 stats; never a covered car."""
    here = garage.sold(owned, arrived)  # a covered car stays a surprise until it arrives
    return [c for c in here if c.usd and all(value(c, s.key) for s in STATS)]


def deal(mine: Sequence[Car], theirs: Sequence[Car], rng: random.Random) -> list[tuple[str, str]]:
    """Each round's (student's car, bot's car): their cars shuffled, repeated if fewer than
    5, and never the same car on both sides."""
    cards = list(mine)
    rng.shuffle(cards)
    rounds = []
    for n in range(ROUNDS):
        c = cards[n % len(cards)]  # fewer than 5 cars: the shuffle comes round again
        rivals = [t for t in theirs if t.id != c.id] or list(theirs)  # one car: a mirror
        rounds.append((c.id, rng.choice(rivals).id))
    return rounds


def winner(stat: Stat, mine: Decimal, theirs: Decimal) -> str:
    """ "you", "bot", or "tie": higher wins, or fewer seconds for 0–60."""
    if mine == theirs:
        return "tie"
    return "you" if (mine > theirs) == stat.higher_wins else "bot"


@dataclass(frozen=True)
class Question:
    """One question after a reveal: its text, the right answer, and how it's worked out."""

    kind: str  # meaning, compare, round, more, seconds
    prompt: str
    answer: str
    why: str
    choices: tuple[str, ...] = ()  # buttons; empty for a typed answer


def _meaning(stat: Stat, mine: Car, theirs: Car, rng: random.Random) -> Question:
    """A question on what the stats mean; a mixed pair gets "more push isn't always quicker"."""
    m_hp, t_hp = value(mine, POWER), value(theirs, POWER)
    m_q, t_q = value(mine, QUICK), value(theirs, QUICK)
    pushes, launches = (mine, theirs) if m_hp > t_hp else (theirs, mine)
    mixed = m_hp != t_hp and m_q and t_q and value(pushes, QUICK) > value(launches, QUICK)
    if mixed and rng.random() < 0.5:  # the misconception, half the time it's there to show
        side = {mine.id: "Yours", theirs.id: "The bot's"}
        return Question(
            "meaning",
            f"The {pushes.name} has more horsepower, but the {launches.name} gets to 60 "
            "sooner. Who wins a short race from a stop?",
            side[launches.id],
            f"The {launches.name}! {WHY[QUICK]} Weight and grip matter too, not only push.",
            ("Yours", "The bot's"),
        )
    if rng.random() < 0.5:  # what the picked stat is
        return Question("meaning", WHAT[stat.key], stat.label, WHY[stat.key], LABELS)
    prompt, key = rng.choice(WHERE)  # where a stat matters
    return Question("meaning", prompt, BY_KEY[key].label, WHY[key], LABELS)


def _round_to(stat: Stat) -> tuple[Decimal, str]:
    # each stat rounds where its numbers live: hp to 100, mph to 10, seconds to 1
    return {POWER: (Decimal(100), "hundred"), SPEED: (Decimal(10), "ten")}.get(
        stat.key, (Decimal(1), "whole second")
    )


def _rounding(stat: Stat, v: Decimal) -> Question:
    step, name = _round_to(stat)
    r = (v / step).quantize(Decimal(1), rounding=ROUND_HALF_UP) * step  # halfway rounds up
    low = (v // step) * step  # the step at or below
    if v == r and v == low:
        why = f"{show(v)} is already a {name}."
    elif v - low == step / 2:
        why = f"{show(v)} is halfway, and halfway rounds up: {show(r)}."
    else:
        other = low if r != low else low + step
        why = f"{show(v)} is closer to {show(r)} than to {show(other)}."
    return Question("round", f"Round {say(stat, v)} to the nearest {name}.", show(r), why)


def question(
    level: int, stat: Stat, mine: Car, theirs: Car, rng: random.Random, first: bool = False
) -> Question:
    """The question after a reveal, by level; ``first`` round of a duel keeps a meaning one.

    Params:
        level: 1 to 5 (a hand-edited level is clamped).
        stat: the stat this round was played on.
        mine, theirs: the student's and the bot's cars.
        rng: the draw for which question.
        first: the duel's first round, which asks a meaning question at every level.
    Returns:
        The question.
    """
    level = min(max(level, 1), MAX_LEVEL)
    if level == 1 or first:
        return _meaning(stat, mine, theirs, rng)
    m, t = value(mine, stat.key), value(theirs, stat.key)
    if level == 2 and m != t:  # which number wins; a tie has no answer, so it rounds instead
        word = "more" if stat.higher_wins else "quicker"
        best = max(m, t) if stat.higher_wins else min(m, t)
        pair = [say(stat, m), say(stat, t)]
        rng.shuffle(pair)  # never always "yours first"
        why = (
            "Fewer seconds to 60 is quicker."
            if not stat.higher_wins
            else f"{show(max(m, t))} is bigger than {show(min(m, t))}."
        )
        return Question(
            "compare",
            f"Which is {word}: {pair[0]} or {pair[1]}?",
            say(stat, best),
            why,
            tuple(pair),
        )
    whole = stat.key != QUICK  # 0–60 differences are decimals: level 5 only
    if m != t and level >= 4 and (whole or level >= 5):
        side = {mine.id: f"your {mine.name}", theirs.id: f"the bot's {theirs.name}"}
        big, small = (mine, theirs) if m > t else (theirs, mine)
        d = abs(m - t)
        hi, lo = (show(max(m, t)), show(min(m, t))) if whole else (max(m, t), min(m, t))
        work = f"{hi} − {lo} = {show(d)}"  # seconds keep their tenths: 3.0 − 2.5
        if whole:
            prompt = f"How many more {stat.unit} does {side[big.id]} have than {side[small.id]}?"
            return Question("more", prompt, show(d), work)
        prompt = f"How many seconds quicker to 60 is {side[small.id]} than {side[big.id]}?"
        return Question("seconds", prompt, show(d), f"{work} seconds")
    return _rounding(stat, m)  # level 3, or a stat or tie the level can't ask yet


def check(q: Question, given: str) -> bool:
    """Whether ``given`` answers ``q``: a button's label exactly, or a typed number exactly."""
    if q.choices:
        return given == q.answer
    t = "".join(given[:24].split()).lower().replace(",", "")  # "1,200" and " 75 " both read
    for unit in _UNITS:
        t = t.removesuffix(unit)  # "75 hp" and "0.5 s" count; the unit isn't the question
    if not t.isascii() or not _NUMBER.fullmatch(t) or not t.strip("."):
        return False  # only plain digits: never "²" or "३"
    try:
        return Decimal(t) == Decimal(q.answer)  # exact: 0.5 == .50
    except InvalidOperation:
        return False


class DuelStore:
    """Each student's duel level and the answers since it last moved, numbers only."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or default_data_dir()) / "duel"
        self._lock = threading.Lock()  # one change at a time, so none is lost

    def _path(self, username: str) -> Path:
        return self.root / f"{check_username(username)}.json"  # a checked name: no ../ paths

    def get(self, username: str) -> dict[str, Any]:
        """Their level (1 to 5) and recent answers; a new player starts at meanings."""
        raw = read_json(self._path(username)) or {}
        level = raw.get("level", 1)
        return {
            "level": min(max(level, 1), MAX_LEVEL) if isinstance(level, int) else 1,
            "recent": [bool(x) for x in raw.get("recent") or []],
        }

    def change(self, username: str, right: bool) -> None:
        """Note one answer; every 5, the level moves (4 or 5 right: up; 2 or fewer: down)."""
        with self._lock:
            data = self.get(username)
            note_answer(data, right, MAX_LEVEL)
            write_json_atomic(self._path(username), {"schema": 1, **data})


@dataclass
class Duel:
    """One duel in progress: the cards, the score, and where it is."""

    id: str
    rounds: list[tuple[str, str]]  # (student's car, bot's car) ids
    n: int = 0  # the round on screen, from 0
    stat: str = ""  # this round's stat; "" until picked
    q: Question | None = None
    given: str = ""  # this round's answer; "" until answered
    right: bool = False
    star: bool = False  # this answer earned a ⭐ (not once the day's cap is reached)
    you: int = 0
    bot: int = 0
    stars: int = 0
    level: int = 1  # the level this round's question was set at
    asked_at: float = 0.0  # when the question showed, for its seconds
    log: list[bool] = field(default_factory=list)  # each round's answer, right or not

    @property
    def done(self) -> bool:
        """Every round played and answered."""
        return self.n >= ROUNDS


class DuelDesk:
    """Each student's open duel, in memory (a restart ends it; ⭐ are saved as they're won)."""

    def __init__(
        self,
        garage: Garage,
        points: PointsStore,
        store: DuelStore,
        ledger: Any = None,
        rng: random.Random | None = None,
    ) -> None:
        self.garage, self.points, self.store, self.ledger = garage, points, store, ledger
        self.rng = rng or random.Random()  # tests may pass a seeded one
        self._open: dict[str, Duel] = {}
        self._lock = threading.Lock()  # a double tap changes a duel once

    def can_play(self, username: str) -> bool:
        """They own a real car with a stat, and the garage has a car for the bot."""
        p = self.points.get(username)
        return bool(hand(self.garage, p.cars) and deck(self.garage, p.cars, p.arrived))

    def start(self, username: str) -> Duel | None:
        """A new duel (any open one ends); None when they can't play yet."""
        p = self.points.get(username)
        mine, theirs = hand(self.garage, p.cars), deck(self.garage, p.cars, p.arrived)
        if not mine or not theirs:
            return None
        d = Duel(uuid.uuid4().hex[:12], deal(mine, theirs, self.rng))
        with self._lock:
            self._open[username] = d
        return d

    def current(self, username: str) -> Duel | None:
        """Their open duel, if any."""
        return self._open.get(username)

    def drop(self, username: str) -> None:
        """End their duel (they left Games)."""
        with self._lock:
            self._open.pop(username, None)

    def cars(self, d: Duel) -> tuple[Car, Car]:
        """This round's two cars."""
        mine, theirs = d.rounds[min(d.n, ROUNDS - 1)]
        return self.garage.car(mine), self.garage.car(theirs)

    def pick(self, username: str, duel_id: str, n: int, key: str) -> Duel | None:
        """Play this round on ``key``: score it and set its question. A stale, repeated, or
        unknown pick changes nothing."""
        with self._lock:
            d = self._open.get(username)
            stat = BY_KEY.get(key)
            if d is None or d.id != duel_id or d.n != n or d.stat or stat is None:
                return d  # an old screen or a double tap
            mine, theirs = self.cars(d)
            m, t = value(mine, key), value(theirs, key)
            if not m:
                return d  # an unknown stat can't be played
            won = winner(stat, m, t)
            d.you += won == "you"
            d.bot += won == "bot"
            level = self.store.get(username)["level"]
            d.stat, d.level = key, level
            d.q = question(level, stat, mine, theirs, self.rng, first=n == 0)
            d.asked_at = time.monotonic()
            return d

    def answer(self, username: str, duel_id: str, n: int, given: str) -> Duel | None:
        """Check this round's answer once: its ⭐ (capped a day), the level, and the ledger."""
        with self._lock:
            d = self._open.get(username)
            if d is None or d.id != duel_id or d.n != n or d.q is None or d.given:
                return d  # an old screen or a double tap
            d.given = given.strip()[:24] or "?"  # "" means unanswered, so a blank is kept
            d.right = check(d.q, given)
            d.log.append(d.right)
            seconds = round(time.monotonic() - d.asked_at, 1)
        self.store.change(username, d.right)
        if d.right:  # one ⭐ per question; points stops them at the day's cap
            d.star = self.points.award(username, f"duel-{d.id}-{n}", "duel", 1) > 0
            d.stars += d.star
        if self.ledger is not None:  # every duel answer, beside the race questions (rule 6)
            mine, theirs = self.cars(d)  # ids only; the cars' stats are in the garage file
            self.ledger.add(
                username,
                "answered",
                kind="duel",
                qid=uuid.uuid4().hex,
                duel=d.id,
                round=n,
                level=d.level,
                stat=d.stat,
                mine=mine.id,
                theirs=theirs.id,
                form=d.q.kind,
                question=d.q.prompt,
                answer=d.q.answer,
                typed=d.given,
                right=d.right,
                seconds=seconds,
            )
        return d

    def next(self, username: str, duel_id: str, n: int) -> Duel | None:
        """On to the next round, once this one is answered."""
        with self._lock:
            d = self._open.get(username)
            if d is None or d.id != duel_id or d.n != n or not d.given:
                return d
            d.n, d.stat, d.q, d.given, d.right, d.star = d.n + 1, "", None, "", False, False
            return d
