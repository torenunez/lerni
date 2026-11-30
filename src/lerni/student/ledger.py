"""The question ledger (v4.17.3): every race question's life, as events, for learning from the data.

``<data root>/ledger/<username>/<date>.jsonl``, one JSON line per event, kept for good (rule
6). Events: ``write`` (a call to the question writer: its inputs and whole reply), ``written``
(a candidate, checked or doubted), ``dropped`` (a held one that no longer fits), ``shown`` (in
a race), and ``answered``. ``stats.sqlite`` folds them into tables. Standard library only.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from typing import Any

from lerni.student.students import check_username, default_data_dir

# a question's own fields, copied from its written or shown event
ABOUT = ("q", "goal_id", "goal", "concept", "level", "format", "setting", "probe", "reading",
         "question", "choices", "key", "why")


class Ledger:
    """Append-only race-question events per student, one file per day."""

    def __init__(self, root: Path | None = None, today: Callable[[], date] = date.today) -> None:
        self.root = (root or default_data_dir()) / "ledger"
        self.today = today
        self._lock = threading.Lock()  # one line at a time, never interleaved

    def add(self, username: str, event: str, **fields: Any) -> None:
        """Append one event; never raises, so a race never waits on its record."""
        # the guarantee: whatever goes wrong here, the race and the writer carry on
        try:
            line = {"at": datetime.now().isoformat(timespec="seconds"), "event": event, **fields}
            text = json.dumps(line, ensure_ascii=False, default=str)  # odd values as text
            path = self.root / check_username(username) / f"{self.today().isoformat()}.jsonl"
            with self._lock:
                path.parent.mkdir(parents=True, exist_ok=True)  # the first event makes it
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(text + "\n")
        except Exception as exc:  # noqa: BLE001 - a full disk or a bad name: noted, no more
            print(f"Ledger event not saved ({type(exc).__name__}).", flush=True)

    def read(self) -> list[dict[str, Any]]:
        """Every event, oldest first, each with its ``username``; a broken line is skipped."""
        out = []
        for folder in sorted(self.root.iterdir()) if self.root.is_dir() else []:
            for path in sorted(folder.glob("*.jsonl")):  # ISO dates sort like dates
                text = path.read_text(encoding="utf-8", errors="replace")  # a torn tail is fine
                for line in text.splitlines():
                    try:
                        record = json.loads(line)
                    except ValueError:
                        continue  # a line cut short by a crash
                    if isinstance(record, dict):
                        out.append({"username": folder.name, **record})
        return sorted(out, key=lambda r: str(r.get("at", "")))  # stable: same-second order kept


def outcome(row: dict[str, Any]) -> str:
    """What became of a question; only "answered" has a right or wrong (the rest are censored)."""
    if row.get("answered_at"):
        return "answered"
    if row.get("shown_at"):
        return "unanswered"  # shown, then the race was left or replaced
    if row.get("chosen") == "doubted":
        return "doubted"  # the blind check disagreed: never raced
    return "dropped" if row.get("dropped_at") else "never shown"


def fold(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One row per question from its events, oldest first: what it was, and what became of it."""
    # stats.sqlite's questions table: the piece that turns a life story into one row
    rows: dict[tuple[str, str], dict[str, Any]] = {}  # (username, qid) -> row
    for e in events:
        kind, qid = e.get("event"), e.get("qid")
        if not qid or kind not in ("written", "dropped", "shown", "answered"):
            continue  # a write event, or one from before qids
        row = rows.setdefault((e["username"], qid), {"username": e["username"], "qid": qid,
                                                     "nudges": 0})
        if kind in ("written", "shown"):  # what it asked: a typed slot's prompt is its question
            about = {**e, "question": e.get("question") or e.get("prompt"),
                     "key": e.get("key", e.get("answer"))}  # a choice's index, or typed's key
            for k in ABOUT:
                if about.get(k) is not None:
                    row.setdefault(k, about[k])  # the first telling wins
        if kind == "written":
            row.update(written_at=e["at"], write_id=e.get("write_id"), chosen=e.get("chosen"))
            row.setdefault("kind", "choice")  # written ones are choice questions; shown may say
        elif kind == "dropped":
            row["dropped_at"] = e["at"]
        elif kind == "shown":  # shown again later (a bonus's question returns): the latest
            row.update(shown_at=e["at"], race=e.get("race"), position=e.get("position"),
                       kind=e.get("kind"))
        elif e.get("nudged"):
            row["nudges"] += 1  # a typed try before the grade
        else:  # answered: the pick or the typing, and how it went
            row.update(answered_at=e["at"], race=e.get("race"), pick=e.get("pick"),
                       picked=e.get("picked"), typed=e.get("typed"), right=e.get("right"),
                       seconds=e.get("seconds"), tier=e.get("tier"))
            row.setdefault("question", e.get("question"))  # a bonus tells it only here
            row.setdefault("kind", e.get("kind"))
    for row in rows.values():
        row["outcome"] = outcome(row)
    return list(rows.values())
