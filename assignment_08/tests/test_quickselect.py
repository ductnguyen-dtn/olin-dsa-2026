import random

import pytest

from kd_tree.point import Point
from kd_tree.quickselect import quickselect


@pytest.mark.parametrize("seed", range(20))
def test_quickselect_matches_sorted_order(seed: int) -> None:
    rng = random.Random(seed)
    n = rng.randint(1, 200)
    points: list[Point] = [(float(rng.randint(-1000, 1000)),) for _ in range(n)]
    expected_sorted = sorted(points, key=lambda p: p[0])

    for target_index in range(n):
        working = list(points)
        quickselect(working, axis=0, target_index=target_index, lo=0, hi=n - 1, rng=random.Random(seed))
        assert working[target_index] == expected_sorted[target_index]


def test_quickselect_only_touches_the_given_range() -> None:
    points: list[Point] = [(float(i),) for i in [5, 4, 3, 2, 1, 0]]
    # Only rearrange indices [1, 4]; index 0 and 5 must stay untouched.
    quickselect(points, axis=0, target_index=2, lo=1, hi=4, rng=random.Random(0))
    assert points[0] == (5.0,)
    assert points[5] == (0.0,)
    assert sorted(p[0] for p in points[1:5]) == [1.0, 2.0, 3.0, 4.0]


def test_quickselect_on_multidimensional_points_uses_only_the_given_axis() -> None:
    points: list[Point] = [(3.0, 9.0), (1.0, 1.0), (2.0, 5.0)]
    quickselect(points, axis=0, target_index=1, lo=0, hi=2, rng=random.Random(0))
    assert points[1][0] == 2.0
