import random

import pytest

from kd_tree.brute_force import nearest_neighbor_brute_force
from kd_tree.kdtree import KDTree
from kd_tree.point import Point


def test_hand_verified_2d_nearest() -> None:
    """Six points from the classic Wikipedia K-D tree example. By hand:
    squared distance from (8.5, 1.5) to (8, 1) is 0.5^2 + 0.5^2 = 0.5, and
    every other point is farther (the next closest, (7, 2), is 2.5 away),
    so (8, 1) is the unambiguous nearest neighbor."""
    points: list[Point] = [(2, 3), (5, 4), (9, 6), (4, 7), (8, 1), (7, 2)]
    tree = KDTree(points)
    query = (8.5, 1.5)
    assert tree.nearest(query) == (8, 1)
    assert nearest_neighbor_brute_force(points, query) == (8, 1)


def test_single_point() -> None:
    tree = KDTree([(1.0, 1.0)])
    assert tree.nearest((100.0, -50.0)) == (1.0, 1.0)


def test_query_exactly_matching_a_training_point() -> None:
    points: list[Point] = [(0.0, 0.0), (5.0, 5.0), (10.0, 10.0)]
    tree = KDTree(points)
    assert tree.nearest((5.0, 5.0)) == (5.0, 5.0)


def test_duplicate_points() -> None:
    points: list[Point] = [(1.0, 1.0), (1.0, 1.0), (9.0, 9.0)]
    tree = KDTree(points)
    assert tree.nearest((0.0, 0.0)) == (1.0, 1.0)


def test_rejects_empty_point_list() -> None:
    with pytest.raises(ValueError):
        KDTree([])


def test_rejects_mismatched_dimensions() -> None:
    with pytest.raises(ValueError):
        KDTree([(1.0, 2.0), (1.0, 2.0, 3.0)])


def test_rejects_query_with_wrong_dimension() -> None:
    tree = KDTree([(1.0, 2.0)])
    with pytest.raises(ValueError):
        tree.nearest((1.0, 2.0, 3.0))


@pytest.mark.parametrize("k", [1, 2, 3, 5])
@pytest.mark.parametrize("seed", range(10))
def test_matches_brute_force_on_random_data(k: int, seed: int) -> None:
    """The real correctness test: for many random point sets and query
    points, across several dimensions, the K-D tree and brute force must
    agree on the nearest point, since they are answering the same
    question two different ways."""
    rng = random.Random(seed)
    points: list[Point] = [tuple(rng.uniform(-100.0, 100.0) for _ in range(k)) for _ in range(200)]
    tree = KDTree(points, rng=random.Random(seed))

    for _ in range(20):
        query = tuple(rng.uniform(-100.0, 100.0) for _ in range(k))
        assert tree.nearest(query) == nearest_neighbor_brute_force(points, query)
