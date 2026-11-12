"""Brute-force nearest neighbor: check every point, keep the closest."""

from __future__ import annotations

from kd_tree.point import Point, squared_distance


def nearest_neighbor_brute_force(points: list[Point], query: Point) -> Point:
    if not points:
        raise ValueError("need at least one point")

    best_point = points[0]
    best_sq_dist = squared_distance(best_point, query)
    for point in points[1:]:
        dist_sq = squared_distance(point, query)
        if dist_sq < best_sq_dist:
            best_point, best_sq_dist = point, dist_sq
    return best_point
