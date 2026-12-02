"""How well a grader agrees with a person (v4.26): a grader is a classifier, a person's grade
is the truth.

An agreement table (confusion matrix), a linear-weighted kappa for ordered grades, a bootstrap
range around any of them, and how often the grader grades higher. Standard library only.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Sequence

Pair = tuple[str, str]  # (the person's grade, the grader's grade)
TIERS = ("none", "tried", "partly", "nailed")  # the bonus tiers, lowest first


def table(pairs: Sequence[Pair], order: Sequence[str] = TIERS) -> dict[str, dict[str, int]]:
    """Counts by the person's grade (rows), then the grader's (columns)."""
    out = {a: dict.fromkeys(order, 0) for a in order}
    for person, grader in pairs:
        out[person][grader] += 1  # an unknown grade raises: the set or grader is broken
    return out


def exact(pairs: Sequence[Pair]) -> float | None:
    """The share graded the same."""
    return sum(a == b for a, b in pairs) / len(pairs) if pairs else None


def higher(pairs: Sequence[Pair], order: Sequence[str] = TIERS) -> float | None:
    """The share the grader put above the person: its generosity."""
    rank = {g: i for i, g in enumerate(order)}
    return sum(rank[b] > rank[a] for a, b in pairs) / len(pairs) if pairs else None


def kappa(pairs: Sequence[Pair], order: Sequence[str] = TIERS) -> float | None:
    """Linear-weighted kappa: 1 is full agreement, 0 what chance alone would give.

    A disagreement costs its distance in tiers (nailed vs partly costs a third of nailed vs
    none). None when chance alone can't disagree (everyone gave one grade).
    """
    if not pairs:
        return None
    n, k = len(pairs), len(order)
    rank = {g: i for i, g in enumerate(order)}
    rows, cols = [0] * k, [0] * k  # each side's own grade counts
    seen = 0.0  # the weighted disagreement observed
    for a, b in pairs:
        i, j = rank[a], rank[b]
        rows[i] += 1
        cols[j] += 1
        seen += abs(i - j) / (k - 1)  # 0 for the same grade, 1 for opposite ends
    # what the two would disagree by if each graded at random with its own mix
    chance = sum(rows[i] * cols[j] * abs(i - j) / (k - 1) for i in range(k) for j in range(k)) / n
    return 1 - seen / chance if chance else None


def bootstrap(
    pairs: Sequence[Pair],
    stat: Callable[[Sequence[Pair]], float | None],
    runs: int = 2000,
    rng: random.Random | None = None,
) -> tuple[float, float] | None:
    """A 95% range for ``stat``: resample the pairs with replacement, take the middle 95%.

    None when too few resamples give a value.
    """
    rng = rng or random.Random()  # tests pass a seeded one
    got = [v for _ in range(runs) if (v := stat(rng.choices(pairs, k=len(pairs)))) is not None]
    if len(got) < runs // 2:  # mostly undefined: no honest range
        return None
    got.sort()
    return got[int(0.025 * len(got))], got[int(0.975 * len(got)) - 1]  # percentile ends
