"""What's new (v4.19.2): one line per release the student will see, popped once in Games.

The newest line a student hasn't dismissed shows as a banner (read aloud for a supervised
student), and the new spot carries a ✨ NEW marker for a few days from when it first showed.
Each student-facing release adds its line here (CLAUDE.md rule 10). Standard library only.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any


@dataclass(frozen=True)
class News:
    """One release's news: its version, the spot it's about, and the line the student sees."""

    version: str
    place: str  # where Show me goes and the marker sits: "garage" or "duel"
    line: str


# newest last; a line is short, kind, and says what to look for
NEWS = (
    News("4.19", "garage", "🆕 Your cars have Spec cards now, and a 🏆 for your best!"),
    News("4.23", "duel", "🆕 Duel the bot with your own cars! Pick the stat you think wins."),
)
MARK_DAYS = 5  # the ✨ NEW marker shows this many days from the first time the news popped


def _number(version: str) -> tuple[int, ...]:
    """A version as numbers, so "4.19" comes after "4.9"; anything odd counts as 0."""
    try:
        return tuple(int(x) for x in str(version).split("."))
    except ValueError:
        return (0,)


def unseen(seen: str) -> News | None:
    """The newest news after ``seen`` (the last one dismissed), or None: one pop, never a pile."""
    newer = [n for n in NEWS if _number(n.version) > _number(seen or "0")]
    return newer[-1] if newer else None


def marked(place: str, state: dict[str, Any], today: date) -> bool:
    """Whether ``place`` wears ✨ NEW: its news first showed under ``MARK_DAYS`` days ago."""
    shown = next((n for n in NEWS if n.version == state.get("shown")), None)
    try:
        day = date.fromisoformat(str(state.get("day", "")))
    except ValueError:
        return False  # never shown, or a broken day: no marker
    return shown is not None and shown.place == place and today < day + timedelta(MARK_DAYS)
