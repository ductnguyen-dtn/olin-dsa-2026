# Assignment 9: Final Project

[Assignment page](https://olindsa2026.github.io/assignments/assignment_09.html)

Project plan: [`docs/proposal.md`](docs/proposal.md). Writeup: [`docs/report.md`](docs/report.md).
Slides: [`docs/slides.pdf`](docs/slides.pdf).

## Status

Implementation done: a pluggable hash function and an independent bucket-capacity
strategy added to the `HashMap` from Assignment 7, three hash functions, a full
benchmark sweep, and the writeup. I wrote the code myself, using Claude for
guidance and review rather than having it write the implementation, same as the
plan from `docs/proposal.md`.

## Files

- `src/hash_table/associative_array.py`: `HashMap` with pluggable `division_hash`,
  `multiplicative_hash`, and `fnv1a_hash`; independent `prime` / `power_of_two`
  capacity growth.
- `tests/test_hash_map.py`: correctness tests for all six hash-function /
  capacity-strategy combinations, including resize, lookup, update, and deletion.
- `src/hash_table/benchmark.py`: full 3 x 2 x 3 benchmark (hash function x
  capacity strategy x key type). Writes a CSV with bucket variance, empty
  buckets, maximum bucket length, insert time, and lookup time.
- `benchmark_data/hash_map_results.csv`: full benchmark output for N=10,000.
- `benchmark_data/bucket_variance.png`, `insert_time.png`, `lookup_time.png`:
  plots of the measured results.

## Run

```bash
make venv
make test
.venv/bin/python src/hash_table/benchmark.py --n 10000 --output benchmark_data/hash_map_results.csv
```

## API

```python
from hash_table.associative_array import HashMap, fnv1a_hash

m = HashMap(hash_fn=fnv1a_hash, capacity_strategy="power_of_two")
m.set("robot", 42)
assert m.get("robot") == 42
```

`hash_fn` has signature `(key, capacity) -> bucket_index`. The default is the
original division method. `capacity_strategy` is either `"prime"` or
`"power_of_two"` and does not depend on the hash function.

## Interpretation caution

The results are measurements for this implementation, Python version, machine,
and N=10,000. The benchmark's bucket variance is an absolute variance, so
capacities and mean load factors differ slightly between prime and
power-of-two tables. Compare it alongside load factor and maximum bucket size
rather than treating tiny differences as universal.
