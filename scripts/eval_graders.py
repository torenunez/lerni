"""The grader check (v4.26): the bonus grader against a person's grades. Real Claude calls, run
by hand whenever the grading prompt or its model changes.

    .venv/bin/python scripts/eval_graders.py   # 19 small-model calls

Grades each made-up answer in `scripts/data/grader_set.json` with the app's own prompt, then
prints the agreement table, exact agreement, a linear-weighted kappa with a 95% bootstrap
range, how often the grader is more generous, and every disagreement. Uses the admin's Claude
account. The grades in the set come only from people (rule 5).
"""

import json
from pathlib import Path

from lerni.student.adapters.claude_code import ClaudeCodeQuizzer
from lerni.student.agreement import TIERS, bootstrap, exact, higher, kappa, table
from lerni.student.race import GRADE_SCHEMA, GRADE_SYSTEM, Bonus, grade_prompt

SET = Path(__file__).parent / "data" / "grader_set.json"
TIMEOUT = 60  # seconds: longer than the app's 20, since a slow call says nothing about the grade


def main() -> None:
    data = json.loads(SET.read_text())
    grader = ClaudeCodeQuizzer()  # the same small model the app grades with
    pairs, misses = [], []  # (person, grader); the answers they disagree on
    for q in data["bonus"]:
        bonus = Bonus("", "", q["question"], tuple(q["key_ideas"]))
        for a in q["answers"]:
            try:
                got = grader.write(GRADE_SYSTEM, grade_prompt(bonus, a["text"], supervised=True),
                                   GRADE_SCHEMA, timeout=TIMEOUT)
            except Exception as exc:  # noqa: BLE001 - the app counts these ungraded too
                got = repr(exc)
            tier = got.get("tier") if isinstance(got, dict) else None
            print(f"{a['grade']:>6} → {tier}: {a['text']!r}", flush=True)  # progress
            if tier not in TIERS:  # care, or no answer: shown, not scored
                print(f"SKIP {a['text']!r} → {got}")
                continue
            pairs.append((a["grade"], tier))
            if tier != a["grade"]:
                misses.append((a["text"], a["grade"], tier))
    print("\nPerson ↓ / grader →  " + "  ".join(f"{t:>6}" for t in TIERS))
    for person, row in table(pairs).items():  # rows: the person's grade
        print(f"{person:>19}  " + "  ".join(f"{row[t]:>6}" for t in TIERS))
    k, span = kappa(pairs), bootstrap(pairs, kappa)
    print(f"\nExact agreement: {exact(pairs):.0%} of {len(pairs)}")
    if k is not None:
        rng = f" (95% range {span[0]:.2f} to {span[1]:.2f})" if span else ""
        print(f"Weighted kappa: {k:.2f}{rng}")
    print(f"Grader higher than the person: {higher(pairs):.0%}")
    print("\nDisagreements (person → grader):")
    for text, person, tier in misses:
        print(f"  {person} → {tier}: {text!r}")


if __name__ == "__main__":
    main()
