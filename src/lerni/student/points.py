"""Points: won in a race or in Chat, spent on cars in the garage (spec 09).

One JSON file per person in ``<data root>/points/``: ids and numbers only, never
what anyone said. Each award or purchase has an id and applies once, so a double
tap, a refresh, or a late repeat never counts twice. Standard library only.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Literal, TypeVar

from lerni.student.jsonfiles import read_json, write_json_atomic
from lerni.student.students import check_username, default_data_dir

STARTER = "starter"  # every player starts with this car
CHAT_CAP = 30  # Chat points a day
DUEL_CAP = 10  # stat duel points a day (v4.23): races stay the main way to earn
RACES_PER_DAY = 10
T = TypeVar("T")


class PointsError(ValueError):
    """Something a player can't do: not enough points, a car they don't own, no races left."""


@dataclass
class Points:
    """One person's points, cars, and today's races."""

    balance: int = 0
    cars: list[str] = field(default_factory=lambda: [STARTER])
    car: str = STARTER  # the one they drive
    awards: list[dict[str, Any]] = field(default_factory=list)  # id, source, amount, day
    races: dict[str, Any] = field(default_factory=dict)  # day and count
    hearts: list[str] = field(default_factory=list)  # covered cars they want (v4.17)
    arrived: dict[str, str] = field(default_factory=dict)  # car id -> the day it arrived
    delivery: str = ""  # the next delivery day; "" before the first, or with none to come
    news: dict[str, str] = field(default_factory=dict)  # v4.19.2: "seen", "shown", and "day"

    def races_today(self, today: date) -> int:
        """How many races they started today."""
        return int(self.races.get("count", 0)) if self.races.get("day") == today.isoformat() else 0


def _record(p: Points, award_id: str, source: str, amount: int, today: date) -> None:
    p.awards.append({"id": award_id, "source": source, "amount": amount, "day": today.isoformat()})


class PointsStore:
    """Everyone's points on disk, changed one at a time per person."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or default_data_dir()) / "points"
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()

    def _path(self, username: str) -> Path:
        return self.root / f"{check_username(username)}.json"

    def _lock(self, username: str) -> threading.Lock:
        with self._guard:
            return self._locks.setdefault(username, threading.Lock())

    def get(self, username: str) -> Points:
        """Their points; a new player has none and the starter car."""
        # a broken file is moved aside, an unreadable one raises: neither is written over (v4.3)
        data = read_json(self._path(username), strict=True)
        if data is None:
            return Points()
        return Points(int(data.get("balance", 0)), list(data.get("cars", [STARTER])),
                      str(data.get("car", STARTER)), list(data.get("awards", [])),
                      dict(data.get("races", {})), list(data.get("hearts", [])),
                      dict(data.get("arrived", {})), str(data.get("delivery", "")),
                      {str(k): str(v) for k, v in dict(data.get("news") or {}).items()})

    def _change(self, username: str, fn: Callable[[Points], T]) -> T:
        with self._lock(username):  # only the server writes points, so a thread lock is enough
            p = self.get(username)
            result = fn(p)
            write_json_atomic(self._path(username), {"schema": 1, **asdict(p)})
            return result

    def news_shown(self, username: str, version: str, today: date) -> None:
        """Note the day a news line first popped, for its ✨ NEW marker (v4.19.2)."""
        if self.get(username).news.get("shown") == version:
            return  # noted already: no write on every visit
        def apply(p: Points) -> None:
            if p.news.get("shown") != version:  # the first time this one shows
                p.news.update(shown=version, day=today.isoformat())
        self._change(username, apply)

    def news_seen(self, username: str, version: str) -> None:
        """They tapped Show me or Got it: this line never pops again."""
        def apply(p: Points) -> None:
            p.news["seen"] = version
        self._change(username, apply)

    def award(self, username: str, award_id: str, source: Literal["race", "chat", "duel"],
              amount: int, today: date | None = None) -> int:
        """Add points once per ``award_id``; Chat and duels stop at their day's cap.

        Returns:
            The points added (0 for a repeat or a full day).
        """
        day = today or date.today()

        def apply(p: Points) -> int:
            if any(a["id"] == award_id for a in p.awards):
                return 0  # a double tap, a refresh, or a late repeat
            give = amount
            cap = {"chat": CHAT_CAP, "duel": DUEL_CAP}.get(source)  # races have no cap
            if cap is not None:
                so_far = sum(a["amount"] for a in p.awards
                             if a["source"] == source and a["day"] == day.isoformat())
                give = min(amount, cap - so_far)
            if give <= 0:
                return 0
            _record(p, award_id, source, give, day)
            p.balance += give
            return give

        return self._change(username, apply)

    def buy(self, username: str, car_id: str, price: int, today: date | None = None) -> None:
        """Spend points on a car; it's theirs for good.

        Raises:
            PointsError: Already theirs, or not enough points (nothing changes).
        """

        def apply(p: Points) -> None:
            if car_id in p.cars:
                raise PointsError("That car is already yours.")
            if p.balance < price:
                raise PointsError(f"{price - p.balance:,} more ⭐ for that one.")
            _record(p, f"buy-{car_id}", "buy", -price, today or date.today())
            p.balance -= price
            p.cars.append(car_id)

        self._change(username, apply)

    def heart(self, username: str, car_id: str) -> bool:
        """Want a covered car, or stop wanting it; True when it's wanted now."""

        def apply(p: Points) -> bool:
            if car_id in p.hearts:  # a second tap takes it back
                p.hearts.remove(car_id)
                return False
            p.hearts.append(car_id)  # ids only; the caller checks it's a covered car
            return True

        return self._change(username, apply)

    def settle(
        self, username: str, deliver: Callable[[Points], tuple[str | None, str]]
    ) -> tuple[Points, str | None]:
        """Bring their deliveries up to date: their points, and the car that just arrived.

        ``deliver`` says, from their points, which car arrives now and the next delivery
        day (``Garage.deliver``); nothing is written when nothing changes.
        """
        p = self.get(username)
        car, day = deliver(p)
        if car is None and day == p.delivery:
            return p, None  # the common case: a read, no write

        def apply(p: Points) -> str | None:
            car, day = deliver(p)  # again under the lock, in case two screens settle at once
            if car is not None:
                p.arrived[car] = p.delivery  # dated by its delivery day, for the measure
                if car in p.hearts:
                    p.hearts.remove(car)  # here now: no longer a wish
            p.delivery = day
            return car

        car = self._change(username, apply)
        return self.get(username), car

    def drive(self, username: str, car_id: str) -> None:
        """Race with a car they own.

        Raises:
            PointsError: Not theirs.
        """

        def apply(p: Points) -> None:
            if car_id not in p.cars:
                raise PointsError("Buy that car first.")
            p.car = car_id

        self._change(username, apply)

    def races_left(self, username: str, today: date | None = None) -> int:
        """Races they can still start today."""
        return RACES_PER_DAY - self.get(username).races_today(today or date.today())

    def start_race(self, username: str, today: date | None = None) -> None:
        """Count a race toward today's limit.

        Raises:
            PointsError: Today's races are used up.
        """
        day = today or date.today()

        def apply(p: Points) -> None:
            n = p.races_today(day)
            if n >= RACES_PER_DAY:
                raise PointsError("The track is closed for today 🌙 Come back tomorrow.")
            p.races = {"day": day.isoformat(), "count": n + 1}

        self._change(username, apply)
