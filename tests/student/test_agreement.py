import random

import pytest

from lerni.student.agreement import bootstrap, exact, higher, kappa, table


def test_agreement_on_a_hand_worked_example():
    # 4 pairs: two the same, one a tier apart, one opposite ends
    pairs = [("nailed", "nailed"), ("none", "none"), ("partly", "nailed"), ("none", "nailed")]
    assert table(pairs)["none"] == {"none": 1, "tried": 0, "partly": 0, "nailed": 1}
    assert exact(pairs) == 0.5
    assert higher(pairs) == 0.5  # both misses graded up
    # weighted misses seen: 0 + 0 + 1/3 + 1 = 4/3; by chance, from rows (2,0,1,1) and
    # columns (1,0,0,3): (6 + 2/3 + 1 + 1) / 4 = 13/6; kappa = 1 - (4/3) / (13/6) = 5/13
    assert kappa(pairs) == pytest.approx(5 / 13)
    assert kappa([("tried", "tried")] * 3) is None  # one grade only: chance can't disagree
    low, high = bootstrap(pairs * 5, exact, rng=random.Random(1))
    assert low < 0.5 < high
