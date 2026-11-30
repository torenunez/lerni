"""`lerni ledger backfill`: v4.17.2's race and passage lines from the logs, into the ledger once."""

import uuid
from datetime import date

import typer
from rich.console import Console

from lerni.student.ledger import Ledger
from lerni.student.logs import ConversationLog

console = Console()
ledger_app = typer.Typer(help="The question ledger: every race question's life (v4.17.3).")


@ledger_app.command("backfill")
def backfill_cmd() -> None:
    """Copy v4.17.2's race and passage lines from the logs into the ledger (once; logs stay)."""
    if any(e.get("backfill") for e in Ledger().read()):
        console.print("Already backfilled; nothing to do.")
        return
    latest: dict[tuple[str, str], str] = {}  # (username, q) -> the last qid written with it
    added = 0
    for r in ConversationLog().read():  # oldest first, every day kept
        tags = r.get("tags") if isinstance(r.get("tags"), dict) else {}
        race, passage = tags.get("race"), tags.get("passage")
        if not isinstance(race, dict) and not isinstance(passage, dict):
            continue  # a conversation line: it stays only in the logs
        day = date.fromisoformat(str(r.get("time", ""))[:10])  # its own day's file
        book = Ledger(today=lambda d=day: d)
        at, user = r.get("time"), r["username"]
        if isinstance(passage, dict):  # a passage as written
            book.add(user, "write", at=at, backfill=True, writer="passage", **passage)
        elif "written" in race:  # a candidate: a new id, remembered for its answer
            qid = latest[(user, race.get("q", ""))] = uuid.uuid4().hex
            fields = {k: v for k, v in race.items() if k not in ("written", "checked")}
            book.add(
                user,
                "written",
                at=at,
                backfill=True,
                qid=qid,
                question=r.get("question"),
                chosen="kept" if race.get("checked") else "doubted",
                **fields,
            )
        elif "pick" in race:  # an answer: joined to its written line by the text's hash
            qid = latest.get((user, race.get("q", "")), uuid.uuid4().hex)
            book.add(
                user,
                "answered",
                at=at,
                backfill=True,
                qid=qid,
                race=race.get("race"),
                pick=race.get("pick"),
                picked=r.get("answer"),
                right=race.get("right"),
            )
        else:
            continue
        added += 1
    console.print(f"Backfilled {added} events. Run `lerni stats` to rebuild the tables.")
