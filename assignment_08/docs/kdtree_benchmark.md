# K-D Tree vs. Brute Force Nearest Neighbor Search

## What this covers

This assignment asked for a K-D tree, a brute-force baseline, a benchmark
comparing them, and a discussion of where the K-D tree actually wins. This
writeup covers the design of both, the real benchmark results from running
`src/kd_tree/benchmark.py`, and what those numbers say about when a K-D
tree is worth building at all.

## The K-D tree

`src/kd_tree/kdtree.py` builds a tree over k-dimensional points by picking
an axis (cycling through dimensions by depth), finding the median point
along that axis, and recursing on everything below and above it. Finding
that median is the one place `quickselect.py` gets used: instead of
sorting the points at every level, which would cost Theta(n log n) per
level and Theta(n log^2 n) overall, quickselect finds the median of a
range of points in expected Theta(n), the same way picking a random pivot
and partitioning does for quicksort, just stopping after finding the one
index it's looking for instead of continuing to sort everything. That
keeps the whole build at expected Theta(n log n), the same bound a fully
sorted approach gets, without the extra log n factor on every level.

Nearest-neighbor search descends toward the query point the same way a
binary search tree would, then backtracks. At each node it checks the
other branch only if that branch could possibly contain something closer
than the best point found so far, which it can tell just from how far the
query point is from the splitting plane along that one axis, without
having to actually visit anything on the other side. `test_hand_verified_2d_nearest`
in `tests/test_kdtree.py` works out one query by hand against six points
from the standard Wikipedia K-D tree example, and
`test_matches_brute_force_on_random_data` cross-checks the tree against
brute force directly, across several values of k and many random point
sets and queries, since the two methods are answering the exact same
question two different ways and have to agree every time.

## Brute force

`src/kd_tree/brute_force.py` is the baseline the assignment asks for:
check every point, keep the closest one. There is nothing to optimize
here on purpose, since the whole point of this assignment is to measure
how much the tree buys over just doing that.

## Benchmark design

`run_experiment(k, num_points)` mirrors the assignment's own
`runExperiment(k, numPoints)` signature: it generates `num_points` random
training points and 1,000 random query points, all uniformly distributed,
builds the tree once, times answering all 1,000 queries with the tree,
and separately times answering all 1,000 queries with brute force on the
same training set. `run_sweep` in `benchmark.py` runs that across five
values of k (1, 2, 3, 5, 10) and training sizes spanning four orders of
magnitude (10, 100, 1,000, 10,000), which is what the assignment asks for
instead of a linear range, since the whole point is to see how each
method's cost grows as the data gets bigger, not to sample it evenly.

10,000 points at k = 10 already takes several real seconds per trial for
brute force, so the sweep stops there rather than pushing to 100,000 and
letting one slow combination dominate the whole run. That upper bound is
plenty to see the pattern this writeup is actually after.

## Real results

The real numbers from running `python -m kd_tree.benchmark` (times are for
all 1,000 queries together, not per query):

| k | n | K-D tree query time | brute force query time | speedup |
|---|---|---|---|---|
| 1 | 10 | 0.0026s | 0.0029s | 1.2x |
| 1 | 100 | 0.0034s | 0.0221s | 6.5x |
| 1 | 1,000 | 0.0037s | 0.2157s | 57.7x |
| 1 | 10,000 | 0.0050s | 2.1887s | 434.0x |
| 2 | 10,000 | 0.0081s | 2.7180s | 336.3x |
| 3 | 10,000 | 0.0153s | 3.2759s | 214.7x |
| 5 | 10,000 | 0.0667s | 4.2456s | 63.6x |
| 10 | 10 | 0.0089s | 0.0069s | 0.8x |
| 10 | 100 | 0.0766s | 0.0675s | 0.9x |
| 10 | 1,000 | 0.6152s | 0.6679s | 1.1x |
| 10 | 10,000 | 2.3355s | 6.6967s | 2.9x |

(The full sweep, all five k values across all four sizes, is in
`benchmark_data/kdtree_results.csv`, and the plot in
`benchmark_data/kdtree_vs_brute_force.png` shows all of it at once.)

## Discussion: where the K-D tree actually wins

At k = 1, the tree is not just faster, it barely slows down at all as n
grows. Query time only goes from 0.0026s to 0.0050s while n goes from 10
to 10,000, a thousandfold increase in data for roughly a two-fold increase
in query time, which is exactly what logarithmic scaling looks like next
to brute force's linear scaling. The speedup column shows the same thing
from the other direction: it climbs from 1.2x to 434x across that same
range, purely because brute force keeps paying for every single point
while the tree keeps pruning most of them away.

Moving along a fixed n = 10,000 row and increasing k instead tells a
different story. The speedup drops from 434x at k = 1 down to 63.6x at
k = 5 and all the way to 2.9x at k = 10. The tree is not getting slower in
absolute terms by much, 0.0050s to 2.3355s is still a large number but
still well under brute force's 6.6967s, but the margin it wins by keeps
shrinking as the dimension grows. This is the curse of dimensionality
showing up directly in the pruning condition: the check for whether the
far branch could contain something closer only rules a branch out when
the distance along one single axis already exceeds the best distance
found so far, and in higher dimensions a given radius has to be split
across more axes, so that one-axis distance is far less likely to be
large enough to rule anything out. More branches end up genuinely visited
instead of pruned, and at high enough k the tree is doing almost as much
work as brute force while also paying extra bookkeeping for the pointer
chasing and the comparisons that decide whether to backtrack.

The k = 10, small-n rows make the same point even more sharply: at n = 10
and n = 100, the tree is actually a little slower than brute force
(0.8x and 0.9x, meaning brute force won both times). With that few points
relative to that many dimensions, there is nothing for a tree structure to
exploit, since nearly every branch has to be visited anyway, and the
overhead of recursive descent and backtracking loses to brute force's
flat, cache-friendly loop over a small list. The K-D tree only starts
pulling ahead again once n grows large enough, at that same k = 10, for
even its partial pruning to start mattering: by n = 10,000 it is back to
a real 2.9x win.

So the short version: a K-D tree is the right choice when the data has
relatively few dimensions and a lot of points, which is exactly the
regime where brute force's linear-in-n cost actually hurts and the tree's
logarithmic-ish cost does not. It stops being worth the added complexity
once the dimension count climbs into the double digits, unless the
dataset is also large enough for even partial pruning to pay for itself,
and even then the margin is nowhere near what it is at k = 1 or k = 2.
