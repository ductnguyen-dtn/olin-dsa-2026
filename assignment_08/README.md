# Assignment 8: K-D Trees and Nearest Neighbor Search

[Assignment page](https://olindsa2026.github.io/assignments/assignment_08.html)

## Part 1: K-D tree and brute force

`src/kd_tree/kdtree.py`: `KDTree`, built from a list of k-dimensional
points (any k), splitting on the median along a cycling axis at each
level. `nearest(query)` descends the tree toward the query point and
backtracks into the sibling subtree only when it could still hold
something closer, using Euclidean distance throughout.

`src/kd_tree/quickselect.py`: Quickselect for median finding (the extra
credit), expected Theta(n) per call instead of sorting at Theta(n log n).
`kdtree.py` uses it to find each node's median while building.

`src/kd_tree/brute_force.py`: the baseline, checking every point against
the query and keeping the closest.

`tests/test_kdtree.py` and `tests/test_quickselect.py`: a hand-verified
nearest-neighbor query against six points from the standard K-D tree
example, edge cases (single point, duplicate points, mismatched
dimensions), and a cross-check against brute force across several values
of k and many random point sets and queries.

## Part 2 & 3: Benchmarking and results

`src/kd_tree/benchmark.py`: `run_experiment(k, num_points)` mirrors the
assignment's `runExperiment(k, numPoints)`, generating random training and
query points and timing tree build, tree query, and brute-force query.
`run_sweep` runs it across k in {1, 2, 3, 5, 10} and training sizes
spanning four orders of magnitude (10 to 10,000), writing
`benchmark_data/kdtree_results.csv` and a plot. See
[`docs/kdtree_benchmark.md`](docs/kdtree_benchmark.md) for the real
numbers and the discussion of where the K-D tree actually wins (low
dimension, large n) versus where it does not (high dimension, small n).

## Running the checks

```bash
make venv    # one-time
make check   # pytest + mypy
```

## Running the benchmark

```bash
PYTHONPATH=src python -m kd_tree.benchmark
```

## AI assistance

The code, its docstrings and inline comments, and the writeup in `docs/`
were produced with the help of Claude (Anthropic), under my direction and
review.
