"""Quickselect for median finding (the assignment's extra credit): finding
the k-th smallest point along one axis in expected Theta(n) time, instead
of sorting first in Theta(n log n).

`kdtree.py` calls this once per node while building the tree, in place of
sorting, to find the median point along the splitting axis.
"""

from __future__ import annotations

import random

from kd_tree.point import Point


def _partition(points: list[Point], axis: int, lo: int, hi: int, rng: random.Random) -> int:
    """Lomuto partition on points[lo:hi+1] by their `axis` coordinate,
    using a random pivot so the expected Theta(n) runtime holds regardless
    of input order. Returns the pivot's final index: everything left of it
    is strictly less, everything at or right of it is greater-or-equal."""
    pivot_index = rng.randint(lo, hi)
    points[pivot_index], points[hi] = points[hi], points[pivot_index]
    pivot_value = points[hi][axis]

    store = lo
    for i in range(lo, hi):
        if points[i][axis] < pivot_value:
            points[i], points[store] = points[store], points[i]
            store += 1
    points[store], points[hi] = points[hi], points[store]
    return store


def quickselect(
    points: list[Point],
    axis: int,
    target_index: int,
    lo: int,
    hi: int,
    rng: random.Random,
) -> None:
    """Rearranges points[lo:hi+1] in place so that points[target_index]
    holds the point that would be there if that range were sorted by its
    `axis` coordinate (everything to its left is <=, everything to its
    right is >=). Only that range is touched; nothing outside [lo, hi]
    moves. Expected Theta(hi - lo), same idea as quicksort's partitioning
    but recursing into only one side each round instead of both."""
    while lo < hi:
        pivot_index = _partition(points, axis, lo, hi, rng)
        if target_index == pivot_index:
            return
        elif target_index < pivot_index:
            hi = pivot_index - 1
        else:
            lo = pivot_index + 1
