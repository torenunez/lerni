"""The question audit (v4.24): a weekly batch of raced questions for a person to mark.

Drawn from the question ledger in three strata, each uniformly at random with its chance
logged: likely wrong (a miss on a goal the student usually gets right, or an idea missed
twice), the rest, and the blind check's doubts. Rows are shown shuffled, so the stratum can't
tip a mark. Marks go into the checked bank (ok: Good; bad or fix: never raced again), and
the logged chances give a stratified estimate of the share of bad questions. Standard
library only.
"""

from __future__ import annotations

import math
import random
import uuid
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from lerni.student.bank import BankStore
from lerni.student.concepts import normalize
from lerni.student.interests import MapStore
from lerni.student.jsonfiles import read_json, write_json_atomic
from lerni.student.ledger import Ledger, fold
from lerni.student.results import ResultsLog, question_hash
from lerni.student.students import check_username, default_data_dir

WEEK = 7  # days a batch covers
QUOTA = {"likely": 5, "rest": 3, "doubted": 2}  # rows a week per stratum: about 10
USUAL_RIGHT, USUAL_MIN, USUAL_DAYS = 0.8, 5, 30  # "usually right": 80%+ of 5+ in 30 days
MARKS = {"ok": "Good", "bad": "Bad", "fix": "Needs a fix"}  # the reply's words -> bank ratings


def _day(at: Any) -> str:
    return str(at or "")[:10]  # an ISO time's date


def _checkable(row: dict[str, Any]) -> bool:
    # a choice question on a goal, whole enough for the bank: 3 choices and the answer's index
    choices, key = row.get("choices"), row.get("key")
    return (
        row.get("kind") == "choice"
        and bool(row.get("goal_id"))
        and not row.get("probe")
        and not row.get("reading")
        and isinstance(choices, list)
        and len(choices) == 3
        and isinstance(key, int)
        and not isinstance(key, bool)
        and key in (0, 1, 2)
        and bool(row.get("question"))
    )


def usually_right(results: Sequence[dict[str, Any]], goal_id: str, before: str) -> bool:
    """Whether the student got this goal right 80%+ of 5+ times in the 30 days before."""
    start = (date.fromisoformat(before) - timedelta(USUAL_DAYS)).isoformat()
    tries = [
        bool(r.get("right"))
        for r in results
        if r.get("goal_id") == goal_id and start <= str(r.get("day", "")) < before
    ]
    return len(tries) >= USUAL_MIN and sum(tries) / len(tries) >= USUAL_RIGHT


def strata(
    rows: Sequence[dict[str, Any]], results: Sequence[dict[str, Any]], today: date, done: set[str]
) -> dict[str, list[dict[str, Any]]]:
    """The week's checkable questions not yet marked, sorted into the three strata.

    Params:
        rows: the student's folded ledger rows.
        results: their results log, for each goal's usual right rate.
        today: the batch's last day; the week is the 7 days up to it.
        done: question fingerprints already in the bank.
    Returns:
        "likely", "rest", and "doubted", each a list of rows.
    """
    start = (today - timedelta(WEEK - 1)).isoformat()
    week = [  # checkable, and not marked yet
        r for r in rows if _checkable(r) and r.get("q", question_hash(r["question"])) not in done
    ]
    raced = [  # answered in a race this week
        r
        for r in week
        if r["outcome"] == "answered" and start <= _day(r.get("answered_at")) <= today.isoformat()
    ]
    doubted = [  # written this week, never raced: the blind check disagreed
        r
        for r in week
        if r["outcome"] == "doubted" and start <= _day(r.get("written_at")) <= today.isoformat()
    ]
    misses = Counter(  # each idea's misses this week
        normalize(r.get("concept") or "") for r in raced if r.get("right") is False
    )

    def likely(r: dict[str, Any]) -> bool:
        if r.get("right") is not False:
            return False  # only misses look suspicious
        idea = normalize(r.get("concept") or "")
        return (
            usually_right(results, r["goal_id"], _day(r.get("answered_at")))
            or bool(idea)
            and misses[idea] >= 2
        )  # one idea missed again and again

    return {
        "likely": [r for r in raced if likely(r)],
        "rest": [r for r in raced if not likely(r)],
        "doubted": doubted,
    }


@dataclass(frozen=True)
class Pick:
    """One row of a batch: its number, the question, and how it came to be drawn."""

    n: int
    qid: str
    stratum: str
    chance: float  # quota ÷ stratum size, capped at 1
    size: int  # the stratum's size, N


class Audit:
    """Each student's current batch on disk, and the draw, marks, and estimate around it."""

    def __init__(
        self,
        root: Path | None = None,
        ledger: Ledger | None = None,
        results: ResultsLog | None = None,
        bank: BankStore | None = None,
        maps: MapStore | None = None,
        rng: random.Random | None = None,
    ) -> None:
        base = root or default_data_dir()  # every store under one data folder (--data)
        self.root = base / "audit"
        self.ledger = ledger or Ledger(base)
        self.results = results or ResultsLog(base)
        self.bank = bank or BankStore(base)
        self.maps = maps or MapStore(base)
        self.rng = rng or random.Random()  # tests pass a seeded one

    def _path(self, username: str) -> Path:
        return self.root / f"{check_username(username)}.json"

    def rows(self, username: str) -> dict[str, dict[str, Any]]:
        """The student's folded ledger rows by qid."""
        mine = [e for e in self.ledger.read() if e.get("username") == username]
        return {r["qid"]: r for r in fold(mine)}

    def batch(self, username: str) -> dict[str, Any]:
        """The current batch: its id, day, and picks; empty before the first draw."""
        return read_json(self._path(username)) or {}

    def draw(self, username: str, today: date, new: bool = False) -> tuple[list[Pick], int]:
        """This week's batch (the same one again within 7 days, unless ``new``), and how many
        questions the week had."""
        old = self.batch(username)
        fresh = old.get("day", "") > (today - timedelta(WEEK)).isoformat()  # drawn this week
        rows = self.rows(username)
        done = {str(i.get("id")) for i in self.bank.items(username)}  # already marked
        groups = strata(list(rows.values()), self.results.read(username), today, done)
        total = sum(len(g) for g in groups.values())
        if fresh and not new:
            return [Pick(**p) for p in old.get("picks", [])], total
        picks: list[tuple[str, str, float, int]] = []
        for name, group in groups.items():  # uniform within each stratum, without replacement
            k = min(QUOTA[name], len(group))  # a small stratum is taken whole
            chance = k / len(group) if group else 0.0
            picks += [(r["qid"], name, chance, len(group)) for r in self.rng.sample(group, k)]
        self.rng.shuffle(picks)  # blind: the order never tells a row's stratum
        batch_id = uuid.uuid4().hex[:12]
        out = [Pick(n, qid, s, c, size) for n, (qid, s, c, size) in enumerate(picks, 1)]
        for p in out:  # every pick's chance, for the weighted estimate later
            self.ledger.add(
                username,
                "sampled",
                qid=p.qid,
                batch=batch_id,
                stratum=p.stratum,
                chance=round(p.chance, 4),
                size=p.size,
                sizes={k: len(v) for k, v in groups.items()},
            )
        write_json_atomic(
            self._path(username),
            {
                "schema": 1,
                "id": batch_id,
                "day": today.isoformat(),
                "picks": [p.__dict__ for p in out],
            },
        )
        return out, total

    def marked(self, username: str) -> set[str]:
        """The qids marked in the current batch so far."""
        batch_id = self.batch(username).get("id")
        return {e["qid"] for e in self.ledger.read()
                if e.get("username") == username and e.get("event") == "checked"
                and e.get("batch") == batch_id}

    def mark(
        self, username: str, marks: dict[int, tuple[str, str]], today: date, rest: str = ""
    ) -> tuple[int, list[int]]:
        """Apply a person's marks by row number: into the bank and the ledger.

        Params:
            marks: row number -> (ok, bad, or fix; the why, "" for none).
            rest: a mark for every row not named ("ok" for "all ok except…"), or "".
        Returns:
            How many the bank kept, and the row numbers it couldn't use.
        """
        b, rows = self.batch(username), self.rows(username)
        picks = {p["n"]: p for p in b.get("picks", [])}
        if rest:  # "all ok except 3 and 7": only rows not named and not marked before
            done = self.marked(username)
            marks = {**{n: (rest, "") for n, p in picks.items() if p["qid"] not in done},
                     **marks}
        labels, bad_numbers = [], []
        for n, (word, why) in sorted(marks.items()):
            row = rows.get(picks[n]["qid"]) if n in picks else None
            if row is None or word not in MARKS:
                bad_numbers.append(n)  # not in this batch, or an unknown word
                continue
            labels.append(  # the fields the bank import reads
                {
                    "id": row.get("q") or question_hash(row["question"]),  # what blocked() checks
                    "goal_id": row["goal_id"],
                    "goal": row.get("goal", ""),
                    "question": row["question"],
                    "choices": row["choices"],
                    "answer": row["key"],  # the right choice's index
                    "why": row.get("why", ""),
                    "concept": row.get("concept", ""),
                    "format": row.get("format", ""),
                    "setting": row.get("setting", ""),
                    "rating": MARKS[word],
                    "problem": why,
                }
            )
            self.ledger.add(
                username,
                "checked",
                qid=row["qid"],
                batch=b.get("id"),
                mark=word,
                why=why,
                by="admin",
            )  # the person's reply, as rule 5 asks
        kept, _ = self.bank.add_labels(username, labels, self.maps.get(username), today)
        return kept, bad_numbers


def estimate(events: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The share of bad raced questions, stratified over every marked batch, with a
    standard error for the writer's rate (add-two smoothed); the targeting's lift; and the
    blind check's precision.

    Params:
        events: ledger events (any students); only "sampled" and "checked" are read.
    Returns:
        share, se, lift (None when the rest has no bad), doubted_bad (None when none
        marked), marked (rows counted), and open (batches not fully marked, left out).
    """
    # a mark belongs to its batch: a question drawn again in a later batch counts there only
    marks = {(e.get("batch"), e["qid"]): e["mark"] for e in events
             if e.get("event") == "checked"}  # the last mark wins
    picked: dict[str, list[dict[str, Any]]] = {}  # batch -> its sampled events
    for e in events:
        if e.get("event") == "sampled":
            picked.setdefault(e["batch"], []).append(e)
    whole = {b for b, ps in picked.items() if all((b, p["qid"]) in marks for p in ps)}
    cells: dict[tuple[str, str], dict[str, Any]] = {}  # (batch, stratum) -> N and marks
    for b in whole:  # only fully marked batches: a forgotten row never skews the share
        for e in picked[b]:
            cell = cells.setdefault((b, e["stratum"]), {"N": int(e["size"]), "bad": []})
            cell["bad"].append(marks[(b, e["qid"])] in ("bad", "fix"))
    raced = {k: c for k, c in cells.items() if k[1] != "doubted"}
    total = sum(c["N"] for c in raced.values())
    share = var = 0.0
    for c in raced.values():
        n, bad = len(c["bad"]), sum(c["bad"])
        w = c["N"] / total  # the stratum's weight in every raced question marked
        share += w * bad / n
        # the writer's rate, not just this week's: no finite-population correction; add-two
        # (Agresti–Coull) smoothing keeps spread when a stratum is all ok or all bad
        smooth = (bad + 2) / (n + 4)
        var += w * w * smooth * (1 - smooth) / (n + 4)

    def rate(name: str) -> float | None:
        flags = [x for k, c in cells.items() if k[1] == name for x in c["bad"]]
        return sum(flags) / len(flags) if flags else None

    likely, rest = rate("likely"), rate("rest")
    return {
        "share": share if total else None,
        "se": math.sqrt(var) if total else None,
        "lift": likely / rest if likely is not None and rest else None,
        "doubted_bad": rate("doubted"),
        "marked": sum(len(c["bad"]) for c in cells.values()),
        "open": len(picked) - len(whole),
    }
