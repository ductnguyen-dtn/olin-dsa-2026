"""A hash-table-backed associative array: separate chaining, the division
method for bucket placement, and rehashing into the next prime-sized table
as the element count grows.

`AssociativeArray` mirrors the assignment's Kotlin interface one to one,
just spelled in snake_case: `set`, `contains`, `get`, `remove`, `size`, and
`key_value_pairs` (`keyValuePairs` in the original). `HashMap` is the one
implementation of it in this file.
"""

from __future__ import annotations

from typing import Generic, Hashable, Protocol, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")

# A doubling sequence of table sizes, each rounded up to the next prime past
# 2x the one before it. Primes avoid the pathological clustering that a
# power-of-2 table size produces with the division method whenever keys
# share a common factor with the table size (for example, every even hash
# landing only in even-indexed buckets of a power-of-2 table).
_PRIME_CAPACITIES: tuple[int, ...] = (
    7, 17, 37, 79, 163, 331, 673, 1361, 2729, 5471, 10949, 21911, 43853,
    87719, 175447, 350899, 701819, 1403641, 2807303, 5614657,
)


class AssociativeArray(Protocol[K, V]):
    def set(self, key: K, value: V) -> None: ...

    def contains(self, key: K) -> bool: ...

    def get(self, key: K) -> V: ...

    def remove(self, key: K) -> None: ...

    def size(self) -> int: ...

    def key_value_pairs(self) -> list[tuple[K, V]]: ...


class HashMap(Generic[K, V]):
    """Separate-chaining hash table. Each bucket is a list of (key, value)
    pairs; a key's bucket is `hash(key) % capacity` (the division method).
    The table grows to the next size in `_PRIME_CAPACITIES` once the load
    factor (size / capacity) would exceed `max_load_factor`, rehashing every
    existing entry into the new, larger set of buckets."""

    def __init__(self, max_load_factor: float = 0.75) -> None:
        if not (0.0 < max_load_factor <= 1.0):
            raise ValueError(f"max_load_factor must be in (0, 1], got {max_load_factor}")
        self._max_load_factor = max_load_factor
        self._capacity_index = 0
        self._capacity = _PRIME_CAPACITIES[0]
        self._buckets: list[list[tuple[K, V]]] = [[] for _ in range(self._capacity)]
        self._size = 0

    def _bucket_for(self, key: K, capacity: int) -> int:
        return hash(key) % capacity

    def set(self, key: K, value: V) -> None:
        bucket = self._buckets[self._bucket_for(key, self._capacity)]
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1
        self._maybe_rehash()

    def contains(self, key: K) -> bool:
        bucket = self._buckets[self._bucket_for(key, self._capacity)]
        return any(existing_key == key for existing_key, _ in bucket)

    def get(self, key: K) -> V:
        bucket = self._buckets[self._bucket_for(key, self._capacity)]
        for existing_key, value in bucket:
            if existing_key == key:
                return value
        raise KeyError(key)

    def remove(self, key: K) -> None:
        bucket = self._buckets[self._bucket_for(key, self._capacity)]
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                del bucket[i]
                self._size -= 1
                return
        raise KeyError(key)

    def size(self) -> int:
        return self._size

    def key_value_pairs(self) -> list[tuple[K, V]]:
        return [pair for bucket in self._buckets for pair in bucket]

    def _maybe_rehash(self) -> None:
        if self._size / self._capacity <= self._max_load_factor:
            return
        if self._capacity_index + 1 >= len(_PRIME_CAPACITIES):
            return  # out of precomputed sizes; keep chaining longer buckets instead
        self._capacity_index += 1
        new_capacity = _PRIME_CAPACITIES[self._capacity_index]
        new_buckets: list[list[tuple[K, V]]] = [[] for _ in range(new_capacity)]
        for bucket in self._buckets:
            for key, value in bucket:
                new_buckets[self._bucket_for(key, new_capacity)].append((key, value))
        self._buckets = new_buckets
        self._capacity = new_capacity

    # Pythonic conveniences, each a thin wrapper over the interface above.
    def __len__(self) -> int:
        return self.size()

    def __contains__(self, key: object) -> bool:
        return any(existing_key == key for bucket in self._buckets for existing_key, _ in bucket)

    def __getitem__(self, key: K) -> V:
        return self.get(key)

    def __setitem__(self, key: K, value: V) -> None:
        self.set(key, value)

    def __delitem__(self, key: K) -> None:
        self.remove(key)
