"""A blind paired comparison's verdict (v4.27): is a cheaper model at least nearly as good?

A person picks the better of two replies, not knowing which model wrote which; ties are set
aside, as in a sign test. With a uniform prior, the cheaper model's win rate p has a
Beta(1 + wins, 1 + losses) posterior, and it's kept when p clears a margin with enough
certainty, both set before looking. Standard library only.
"""

from __future__ import annotations

from math import comb

MARGIN = 0.4  # "nearly as good": wins at least 40% of the pairs that aren't ties
BAR = 0.8  # how sure we must be that it clears the margin


def chance_above(wins: int, losses: int, margin: float = MARGIN) -> float:
    """P(p > margin) under Beta(1 + wins, 1 + losses), exactly.

    For whole-number parameters a and b, P(p ≤ m) equals P(at least a successes in
    a + b - 1 tries at rate m), so the answer is a binomial sum.
    """
    a, n = 1 + wins, wins + losses + 1  # n = a + b - 1 tries
    return sum(comb(n, k) * margin**k * (1 - margin) ** (n - k) for k in range(a))  # k < a


def keep(wins: int, losses: int, margin: float = MARGIN, bar: float = BAR) -> bool:
    """Whether the cheaper model is kept: P(p > margin) is at least ``bar``."""
    return chance_above(wins, losses, margin) >= bar
