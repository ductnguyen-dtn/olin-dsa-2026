"""A point is just a tuple of floats; its dimension k is len(point)."""

from __future__ import annotations

Point = tuple[float, ...]


def squared_distance(a: Point, b: Point) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def euclidean_distance(a: Point, b: Point) -> float:
    return float(squared_distance(a, b) ** 0.5)
