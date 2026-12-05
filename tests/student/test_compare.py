import pytest

from lerni.student.compare import chance_above, keep


def test_the_beta_tail_and_the_keep_rule():
    assert chance_above(0, 0) == pytest.approx(0.6)  # a flat prior: 60% of it lies above 0.4
    assert chance_above(10, 10) == pytest.approx(0.8256, abs=1e-4)  # checked by simulation
    assert keep(10, 10) and not keep(3, 7)  # an even split clears 80%; 3 of 10 doesn't
