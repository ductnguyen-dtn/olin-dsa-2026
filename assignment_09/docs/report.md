HashMap Hash-Function and Capacity-Strategy Experiment
Implementation

The HashMap stores entries via separate chaining, with each bucket being a Python list of (key, value) pairs. Two parts of the design are swappable.

Hash function. _bucket_for(key, capacity) delegates to the injected hash_fn(key, capacity) and then applies % capacity as a final range guard, so a custom function cannot return an out-of-bounds index. The constructor defaults to division_hash, preserving the previous behavior exactly. Three functions are provided:

    division_hash — hash(key) % capacity, the original approach. It stays fast because Python's built-in hash runs in C.

    multiplicative_hash — folds the key into 64 bits (integers are masked; strings and bytes are folded byte by byte as value * 257 + byte), multiplies by the golden-ratio constant 11400714819323198485, keeps the low 64 bits, and selects the bucket from the top bits via (mixed * capacity) >> 64.

    fnv1a_hash — standard 64-bit FNV-1a over _key_to_bytes(key), followed by % capacity. _key_to_bytes encodes strings as UTF-8, passes bytes through unchanged, and encodes integers as little-endian signed bytes.

Capacity strategy. capacity_strategy="prime" starts at 7 and walks _PRIME_CAPACITIES, falling back to _next_prime_capacity (odd numbers upward with trial division) once the list is exhausted. "power_of_two" starts at 8 and doubles.

Rehashing lives in _maybe_rehash: while size / capacity > max_load_factor, it picks the next capacity and rebuilds every bucket using _bucket_for with the new capacity, meaning the currently selected hash function rather than the one in effect at insert time. Switching either strategy therefore never discards entries. set, get, contains, and remove each walk the single bucket the hash points to, and the dunder methods wrap those four operations.
Method

benchmark.py runs the full 3 × 2 × 3 grid: three hash functions, two capacity strategies, and three key sets of 10,000 keys each — sequential integers, seeded random integers, and English words (system dictionary first, then CMUdict, then a built-in fallback list). Each run times all inserts, then times a lookup of every key while asserting each value is correct. It records capacity, load factor, bucket-size variance, normalized variance (variance divided by mean bucket load), empty bucket count, and maximum bucket size. Results are written to a CSV and printed to the console.

test_hash_map.py has four test methods; the first loops over all six function/strategy combinations, inserting 250 string keys, checking size and every value, removing every other key, re-checking the survivors, and confirming the removed keys are gone. The others check that hashes are deterministic across ints, strings, and bytes; that re-setting a key updates rather than duplicates; and that missing keys raise KeyError. All five tests pass, including an LZ78 round-trip that exercises the default HashMap API.
Results and interpretation

Sequential integers with division or multiplicative hashing produced zero collisions — maximum bucket size 1 — under both strategies. This is not a hash-function win: the final capacity (16,384 or 21,911) exceeds the 10,000 consecutive keys, so key % capacity is already injective. FNV-1a did worse here, with a maximum bucket size of 3 and higher variance; the variance chart shows this clearly, with FNV-1a's power-of-two sequential-integer bar standing out near 0.9.

Random integers came out similar across all three functions. Prime capacities show lower absolute variance, but they also have more buckets and a lower load factor (10,000 / 21,911 versus 10,000 / 16,384), which is why normalized variance is included in the CSV. The comparison is not a clean prime-versus-power-of-two test at equal capacity, since the strategies necessarily choose different table sizes.

For English words, division and FNV-1a are close under prime capacities, multiplicative is competitive, and with power-of-two capacities all three are broadly similar, with FNV-1a slightly more variable.

The timing charts are dominated by implementation language rather than distribution. FNV-1a's Python-level byte loop makes it the slowest inserter, while division_hash leans on C-level hash and stays fast; multiplicative falls in between. Those numbers are approximate — the bucket statistics are the more meaningful comparison.

The theoretical point worth keeping: power-of-two indexing only sees the low-order bits of the hash value, so patterned low bits collide badly even when higher bits differ. Prime modulo draws on more of the value and can reduce some of those patterns. But when a hash already spreads the relevant bits well, that advantage shrinks to nothing — as the sequential-integer case shows, where modulo a sufficiently large capacity was already perfect under both strategies.
Conclusion

The pluggable hash function and capacity strategy work independently, and all six combinations preserve associative-array behavior. There is no universally best combination in this experiment. Key distribution matters: sequential integers are already handled perfectly by division modulo a sufficiently large capacity, while arbitrary text and random keys show more ordinary collision behavior. The results also show why bucket distribution, load factor, capacity, and timing should be considered together rather than judging a hash function from a single number.
