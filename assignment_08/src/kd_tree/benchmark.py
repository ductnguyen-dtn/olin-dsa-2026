"""Benchmark the K-D tree against brute-force nearest neighbor search,
across dimension k and training-set size, exactly what the assignment's
`runExperiment(k, numPoints)` asks for.

Run with (from the assignment_08 directory, with the venv active)::

    PYTHONPATH=src python -m kd_tree.benchmark

Writes benchmark_data/kdtree_results.csv and, if matplotlib is installed,
a plot of query time vs. training-set size for both methods, one line per
k. See docs/kdtree_benchmark.md for the real results and discussion.
"""

from __future__ import annotations

import csv
import random
import time
from pathlib import Path
from typing import TypedDict

from kd_tree.brute_force import nearest_neighbor_brute_force
from kd_tree.kdtree import KDTree
from kd_tree.point import Point

NUM_QUERIES = 1_000

# k values and training-set sizes to sweep. numPoints spans orders of
# magnitude, as the assignment asks, rather than a linear range: brute
# force's cost scales directly with both k and numPoints, and 10,000
# points at k=10 already takes several real seconds per trial, so this
# stops there instead of pushing to 100,000 and letting one combination
# dominate the whole run.
K_VALUES = [1, 2, 3, 5, 10]
NUM_POINTS_VALUES = [10, 100, 1_000, 10_000]


class ResultRow(TypedDict):
    k: int
    num_points: int
    build_seconds: float
    kdtree_query_seconds: float
    brute_force_query_seconds: float


def run_experiment(k: int, num_points: int, seed: int = 0) -> tuple[float, float, float]:
    """Mirrors the assignment's `runExperiment(k, numPoints):
    Triple<Duration, Duration, Duration>`. Returns (build_seconds,
    kdtree_query_seconds, brute_force_query_seconds), where the two query
    times are each for running all NUM_QUERIES test points."""
    rng = random.Random(seed)
    training: list[Point] = [
        tuple(rng.uniform(-1000.0, 1000.0) for _ in range(k)) for _ in range(num_points)
    ]
    queries: list[Point] = [
        tuple(rng.uniform(-1000.0, 1000.0) for _ in range(k)) for _ in range(NUM_QUERIES)
    ]

    build_start = time.perf_counter()
    tree = KDTree(training, rng=random.Random(seed + 1))
    build_seconds = time.perf_counter() - build_start

    kdtree_start = time.perf_counter()
    for query in queries:
        tree.nearest(query)
    kdtree_query_seconds = time.perf_counter() - kdtree_start

    brute_start = time.perf_counter()
    for query in queries:
        nearest_neighbor_brute_force(training, query)
    brute_force_query_seconds = time.perf_counter() - brute_start

    return build_seconds, kdtree_query_seconds, brute_force_query_seconds


def run_sweep() -> list[ResultRow]:
    rows: list[ResultRow] = []
    for k in K_VALUES:
        for num_points in NUM_POINTS_VALUES:
            build_s, kdtree_s, brute_s = run_experiment(k, num_points)
            rows.append(
                ResultRow(
                    k=k, num_points=num_points, build_seconds=build_s,
                    kdtree_query_seconds=kdtree_s, brute_force_query_seconds=brute_s,
                )
            )
            print(f"k={k:>2}  n={num_points:>6}  build={build_s:.4f}s  "
                  f"kdtree_query={kdtree_s:.4f}s  brute_query={brute_s:.4f}s  "
                  f"speedup={brute_s / kdtree_s:.1f}x")
    return rows


def _write_csv(rows: list[ResultRow], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "kdtree_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "k", "num_points", "build_seconds",
                "kdtree_query_seconds", "brute_force_query_seconds",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


def plot_sweep(rows: list[ResultRow], output_dir: Path) -> None:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed; skipping the plot (the CSV still has the data).")
        return

    fig, axes = plt.subplots(1, len(K_VALUES), figsize=(4 * len(K_VALUES), 4), sharey=True)
    for ax, k in zip(axes, K_VALUES):
        k_rows = [r for r in rows if r["k"] == k]
        sizes = [r["num_points"] for r in k_rows]
        ax.plot(sizes, [r["kdtree_query_seconds"] for r in k_rows], marker="o", label="K-D tree")
        ax.plot(sizes, [r["brute_force_query_seconds"] for r in k_rows], marker="o", label="brute force")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("training points (n)")
        ax.set_title(f"k = {k}")
        ax.grid(True, which="both", linestyle=":", linewidth=0.5)
    axes[0].set_ylabel(f"time for {NUM_QUERIES} queries (seconds)")
    axes[-1].legend()

    fig.tight_layout()
    fig.savefig(output_dir / "kdtree_vs_brute_force.png", dpi=150)
    print(f"Wrote {output_dir / 'kdtree_vs_brute_force.png'}")


def main() -> None:
    output_dir = Path(__file__).resolve().parents[2] / "benchmark_data"
    rows = run_sweep()
    _write_csv(rows, output_dir)
    plot_sweep(rows, output_dir)


if __name__ == "__main__":
    main()
