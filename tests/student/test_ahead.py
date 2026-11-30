"""v4.6.1: questions written ahead survive a restart, and go once their day ends.
v4.17.2: race questions reach the conversation log, raced or not."""

import json
from datetime import date

from lerni.student.ahead import AheadStore
from lerni.student.interests import MapStore, add_goal
from lerni.student.logs import ConversationLog
from lerni.student.points import PointsStore
from lerni.student.race import RaceDesk
from lerni.student.results import question_hash
from tests.student.test_race import FakeQuizzer

TODAY = date.today()  # the desk loads today's file at start-up


def test_a_restart_keeps_the_questions_written_ahead(tmp_path):
    maps = MapStore(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    first = FakeQuizzer()
    desk = RaceDesk(first, maps, PointsStore(tmp_path), ahead=AheadStore(tmp_path))
    desk.prefill("sam", supervised=True, races=2).wait(5)  # the morning write-ahead
    assert first.calls >= 1 and desk._held("sam", TODAY)
    later = FakeQuizzer()  # a deploy restarts the server
    again = RaceDesk(later, maps, PointsStore(tmp_path), ahead=AheadStore(tmp_path))
    race = again.start("sam", supervised=True)  # the next race needs no write
    assert race is not None and later.calls == 0
    kept = json.loads((tmp_path / "ahead" / "sam.json").read_text())["questions"]
    assert len(kept) == len(again._held("sam", TODAY))  # the raced ones left the file


def test_an_earlier_days_questions_are_deleted(tmp_path):
    store = AheadStore(tmp_path)
    store.save("sam", date(2026, 1, 1), [{"question": "Old?"}], [])  # a day that has ended
    assert store.load(TODAY) == {}  # never held again
    assert store.purge(TODAY) == 1 and not (tmp_path / "ahead" / "sam.json").exists()


def test_a_raced_question_is_logged_with_the_pick(tmp_path):
    maps, log = MapStore(tmp_path), ConversationLog(tmp_path)
    maps.change("sam", lambda m: add_goal(m, "Fractions"))
    desk = RaceDesk(FakeQuizzer(), maps, PointsStore(tmp_path), log=log)
    race = desk.start("sam", supervised=True)
    q = race.questions[0]
    desk.pick("sam", race.id, 0, q.answer)
    line = log.read("sam")[-1]
    assert (line["question"], line["answer"]) == (q.question, q.choices[q.answer])
    assert line["tags"]["race"]["q"] == question_hash(q.question)  # joins the results line


def test_the_purge_logs_unraced_questions_before_deleting_them(tmp_path):
    # the guarantee (v4.17.2): an unraced question is studied later, never just lost
    AheadStore(tmp_path).save("sam", date(2026, 1, 1), [{"question": "Old?"}], [])
    log = ConversationLog(tmp_path)
    desk = RaceDesk(FakeQuizzer(), MapStore(tmp_path), PointsStore(tmp_path), log=log)
    desk.ahead = AheadStore(tmp_path)  # attached after start-up, as at midnight
    desk.purge_ahead(TODAY)
    assert not (tmp_path / "ahead" / "sam.json").exists()
    line = log.read("sam")[-1]
    assert line["question"] == "Old?" and line["tags"]["race"]["unraced"] == "2026-01-01"
