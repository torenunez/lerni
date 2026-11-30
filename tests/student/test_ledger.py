"""v4.17.3: every race question's life is kept as events, and folds into stats.sqlite."""

import sqlite3

from lerni.student.interests import MapStore, add_goal
from lerni.student.ledger import Ledger
from lerni.student.points import PointsStore
from lerni.student.race import RaceDesk
from lerni.student.stats import FILE, build
from tests.student.test_race import FakeQuizzer


def test_a_raced_question_becomes_one_row_with_its_story(tmp_path):
    maps, ledger = MapStore(tmp_path), Ledger(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    desk = RaceDesk(FakeQuizzer(), maps, PointsStore(tmp_path), ledger=ledger)
    race = desk.start("sam", supervised=True)
    q = race.questions[0]
    desk.pick("sam", race.id, 0, q.answer)
    events = {e["event"] for e in ledger.read()}
    assert {"write", "written", "shown", "answered"} <= events
    build(tmp_path)
    db = sqlite3.connect(tmp_path / FILE)
    row = db.execute("SELECT question, pick, right, outcome, write_id FROM questions "
                     "WHERE qid = ?", (q.qid,)).fetchone()
    assert row[:4] == (q.question, q.answer, 1, "answered") and row[4]  # tied to its write
    prompt = db.execute("SELECT prompt FROM writes WHERE write_id = ?", (row[4],)).fetchone()
    assert prompt and prompt[0]  # the writer's whole input, for before and after


def test_a_ledger_that_cannot_write_never_stops_anything(tmp_path):
    # the guarantee: a full disk or a broken folder costs the record, never the race
    (tmp_path / "ledger").write_text("not a folder")
    Ledger(tmp_path).add("sam", "shown", qid="x")  # no exception
    assert Ledger(tmp_path).read() == []
