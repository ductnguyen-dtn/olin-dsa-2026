# Assignment 7: Associative Arrays and Applications

[Assignment page](https://olindsa2026.github.io/assignments/assignment_07.html)

## Part 1: Associative array

`src/hash_table/associative_array.py`: `HashMap[K, V]`, a hash table using
separate chaining and the division method (`hash(key) % capacity`), with
bucket counts drawn from a hardcoded list of primes that roughly double
each time. It grows into the next prime-sized table once the load factor
would cross 0.75, rehashing every entry. `AssociativeArray` is the
assignment's interface (`set`, `contains`, `get`, `remove`, `size`,
`key_value_pairs`), spelled in snake_case; `HashMap` is the implementation
of it. `tests/test_associative_array.py` covers basic operations, missing
keys, and that a rehash across several growths keeps every entry.

## Part 2: LZ78 compression

`src/hash_table/lz78.py`: `lz78_encode`/`lz78_decode` build and walk the
LZ78 codebook as a trie of `HashMap[int, int]` nodes, one per codebook
entry, so the codebook lookups are going through this assignment's own
hash table rather than a Python dict. `compress`/`decompress` go one step
further and pack the emissions into a real variable-bit-width bitstream
(`pack_emissions`/`unpack_emissions`), since the assignment requires an
actual encoded string, not just the codebook, for full credit. The decoder
is implemented too, for the extra credit option.
`tests/test_lz78.py` includes a hand-verified encoding of `"aaaa"` plus
round-trip tests through both the emission list and the packed bitstream.

`src/hash_table/benchmark.py` runs the compressor on real inputs,
including the text of Alice in Wonderland (`fixtures/alice_in_wonderland.txt`,
from Project Gutenberg) and several synthetic inputs spanning best case to
worst case, and writes `benchmark_data/compression_results.csv`. See
[`docs/lz78_compression.md`](docs/lz78_compression.md) for the design
decisions and the real compression ratios from that run.

## Running the checks

```bash
make venv    # one-time
make check   # pytest + mypy
```

## Running the benchmark

```bash
PYTHONPATH=src python -m hash_table.benchmark
```

## AI assistance

The code, its docstrings and inline comments, and the writeup in `docs/`
were produced with the help of Claude (Anthropic), under my direction and
review.
