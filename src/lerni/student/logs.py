"""Conversation logs: each exchange, race question, and what the tagger did, kept for good.

``<data root>/logs/<username>/<date>.jsonl``, one JSON line per exchange. The
only place message text is saved; read with ``lerni logs``. Standard library only.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from lerni.student.students import check_username, default_data_dir


class ConversationLog:
    """Every student's exchanges, kept for good while the family hosts Lerni."""

    def __init__(self, root: Path | None = None, today: Callable[[], date] = date.today) -> None:
        self.root = (root or default_data_dir()) / "logs"
        self.today = today
        self._lock = threading.Lock()

    def write(self, username: str, record: dict[str, Any]) -> None:
        """Append one exchange to today's file."""
        today = self.today()
        line = {"time": datetime.now().isoformat(timespec="seconds"), **record}
        path = self.root / check_username(username) / f"{today.isoformat()}.jsonl"
        with self._lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(line, ensure_ascii=False) + "\n")

    def read(self, username: str | None = None, days: int | None = None) -> list[dict[str, Any]]:
        """The kept exchanges (only the last ``days``, if given), oldest first, with usernames."""
        if not self.root.is_dir():
            return []
        if username:
            folders = [self.root / check_username(username)]
        else:
            folders = sorted(self.root.iterdir())
        since = (self.today() - timedelta(days=days)).isoformat() if days is not None else ""
        records = []
        for folder in folders:
            for path in sorted(folder.glob("*.jsonl")):
                if days is not None and path.stem <= since:
                    continue
                for line in path.read_text(encoding="utf-8").splitlines():
                    records.append({"username": folder.name, **json.loads(line)})
        return sorted(records, key=lambda r: r.get("time", ""))
