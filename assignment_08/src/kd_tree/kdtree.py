"""A K-D tree: recursively splits k-dimensional points on the median along
one axis at a time, cycling through axes by depth, so nearest-neighbor
search can prune away whole subtrees instead of checking every point.

Building uses `quickselect` to find each node's median in expected
Theta(n) rather than sorting, so the whole tree builds in expected
Theta(n log n), the same bound sorting-based construction gets but without
needing a full sort at every level.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from kd_tree.point import Point, squared_distance
from kd_tree.quickselect import quickselect


@dataclass
class _Node:
    point: Point
    axis: int
    left: _Node | None
    right: _Node | None


class KDTree:
    def __init__(self, points: list[Point], rng: random.Random | None = None) -> None:
        if not points:
            raise ValueError("KDTree needs at least one point")
        self._k = len(points[0])
        if any(len(p) != self._k for p in points):
            raise ValueError("all points must have the same dimension")

        working = list(points)  # never mutate the caller's list
        self._rng = rng if rng is not None else random.Random()
        self._root: _Node | None = self._build(working, 0, len(working) - 1, depth=0)

    def _build(self, points: list[Point], lo: int, hi: int, depth: int) -> _Node | None:
        if lo > hi:
            return None

        axis = depth % self._k
        mid = (lo + hi) // 2
        quickselect(points, axis, mid, lo, hi, self._rng)

        left = self._build(points, lo, mid - 1, depth + 1)
        right = self._build(points, mid + 1, hi, depth + 1)
        return _Node(point=points[mid], axis=axis, left=left, right=right)

    def nearest(self, query: Point) -> Point:
        """The nearest point to `query` by Euclidean distance, found by
        descending the tree toward `query` and backtracking into the
        sibling subtree only when it could possibly hold something closer
        than the best point found so far."""
        if len(query) != self._k:
            raise ValueError(f"query must have dimension {self._k}, got {len(query)}")
        assert self._root is not None

        best_point = self._root.point
        best_sq_dist = squared_distance(best_point, query)

        def recurse(node: _Node | None) -> None:
            nonlocal best_point, best_sq_dist
            if node is None:
                return

            dist_sq = squared_distance(node.point, query)
            if dist_sq < best_sq_dist:
                best_point, best_sq_dist = node.point, dist_sq

            diff = query[node.axis] - node.point[node.axis]
            near, far = (node.left, node.right) if diff < 0 else (node.right, node.left)
            recurse(near)
            # The far subtree is entirely on the other side of this node's
            # splitting plane, so every point in it is at least |diff|
            # away along this one axis alone. If that alone already rules
            # out anything closer than the current best, skip it.
            if diff * diff < best_sq_dist:
                recurse(far)

        recurse(self._root)
        return best_point
