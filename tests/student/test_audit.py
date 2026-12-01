"""The question audit (v4.24): a stratified, blind batch, marks into the bank, the estimate."""

import random
from datetime import date

from lerni.student.audit import Audit, estimate
from lerni.student.bank import BankStore
from lerni.student.interests import MapStore, add_goal
from lerni.student.ledger import Ledger
from lerni.student.results import ResultsLog, question_hash

TODAY = date.today()  # the ledger stamps events with today's file
AT = f"{TODAY.isoformat()}T10:00:00"


def _race(ledger, goal, n, right, concept="adding", doubted=False):
    # one written question, then raced and answered (or doubted, so never raced)
    qid, text = f"q{n}", f"What is {n} + {n}?"
    ledger.add("sam", "written", at=AT, qid=qid, goal=goal.name, goal_id=goal.id,
               q=question_hash(text), question=text, choices=[str(n), str(2 * n), str(3 * n)],
               answer=1, why="Two of them.", concept=concept,
               chosen="doubted" if doubted else "kept")
    if not doubted:
        ledger.add("sam", "shown", at=AT, qid=qid, race="r", position=n, kind="choice")
        ledger.add("sam", "answered", at=AT, qid=qid, race="r", pick=1 if right else 0, right=right)


def test_a_batch_draws_each_stratum_blind_and_marks_reach_the_bank(tmp_path):
    goal = MapStore(tmp_path).change("sam", lambda m: add_goal(m, "Adding"))
    ledger, results = Ledger(tmp_path), ResultsLog(tmp_path)
    yesterday = date.fromordinal(TODAY.toordinal() - 1).isoformat()
    for _ in range(6):  # usually right on Adding, so a miss there looks suspicious
        results.add("sam", {"day": yesterday, "goal_id": goal.id, "right": True})
    _race(ledger, goal, 1, right=False)  # likely wrong
    for n in range(2, 8):
        _race(ledger, goal, n, right=True)  # the rest: 6, so 3 of 6 are drawn
    _race(ledger, goal, 8, right=True, doubted=True)
    audit = Audit(tmp_path, rng=random.Random(0))
    picks, total = audit.draw("sam", TODAY)
    assert total == 8 and len(picks) == 5
    by = {p.stratum: p for p in picks}
    assert by["likely"].qid == "q1" and by["likely"].chance == 1.0
    assert by["rest"].chance == 0.5 and by["doubted"].qid == "q8"
    assert audit.draw("sam", TODAY)[0] == picks  # the same batch again this week
    likely = next(p.n for p in picks if p.stratum == "likely")
    kept, unused = audit.mark("sam", {likely: ("bad", "two right answers")}, TODAY, rest="ok")
    assert (kept, unused) == (5, [])
    assert question_hash("What is 1 + 1?") in BankStore(tmp_path).blocked("sam")  # never again
    audit.mark("sam", {}, TODAY, rest="ok")  # a later "--rest ok" never undoes the bad mark
    assert question_hash("What is 1 + 1?") in BankStore(tmp_path).blocked("sam")


def test_the_estimate_weights_each_stratum_by_its_size():
    # likely: 2 of 4 drawn from 4, both bad; rest: 2 drawn of 20, 1 bad -> (4·1 + 20·0.5) / 24
    events = []
    for qid, stratum, size, mark in (("a", "likely", 4, "bad"), ("b", "likely", 4, "fix"),
                                     ("c", "rest", 20, "bad"), ("d", "rest", 20, "ok")):
        events += [
            {"event": "sampled", "qid": qid, "batch": "w1", "stratum": stratum, "size": size},
            {"event": "checked", "qid": qid, "mark": mark},
        ]
    events += [  # a batch not fully marked is left out, and the same question counts once
        {"event": "sampled", "qid": "c", "batch": "w2", "stratum": "rest", "size": 5},
        {"event": "sampled", "qid": "e", "batch": "w2", "stratum": "rest", "size": 5},
        {"event": "checked", "qid": "c", "batch": "w2", "mark": "bad"},
    ]
    for ev in events[:8]:
        ev.setdefault("batch", "w1")
    e = estimate(events)
    assert e["open"] == 1 and e["marked"] == 4
    assert abs(e["share"] - 14 / 24) < 1e-9 and e["lift"] == 2.0
    # add-two smoothing per stratum: likely (2+2)/(2+4), rest (1+2)/(2+4), each over n + 4
    var = (4 / 24) ** 2 * (4 / 6) * (2 / 6) / 6 + (20 / 24) ** 2 * 0.5 * 0.5 / 6
    assert abs(e["se"] ** 2 - var) < 1e-9
