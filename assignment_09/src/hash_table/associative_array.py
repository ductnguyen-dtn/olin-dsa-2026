"""Hash-table-backed associative array with pluggable hash and capacity strategies."""

from __future__ import annotations

from typing import Callable, Generic, Hashable, Literal, Protocol, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")

HashFunction = Callable[[K, int], int]
CapacityStrategy = Literal["prime", "power_of_two"]

_PRIME_CAPACITIES: tuple[int, ...] = (
    7, 17, 37, 79, 163, 331, 673, 1361, 2729, 5471, 10949, 21911,
    43853, 87719, 175447, 350899, 701819, 1403641, 2807303, 5614657,
)
_FNV_OFFSET_BASIS = 14695981039346656037
_FNV_PRIME = 1099511628211
_MASK_64 = (1 << 64) - 1


class AssociativeArray(Protocol[K, V]):
    def set(self, key: K, value: V) -> None: ...
    def contains(self, key: K) -> bool: ...
    def get(self, key: K) -> V: ...
    def remove(self, key: K) -> None: ...
    def size(self) -> int: ...
    def key_value_pairs(self) -> list[tuple[K, V]]: ...


def _key_to_bytes(key: Hashable) -> bytes:
    """Encode supported benchmark key types consistently for byte-based hashes."""
    if isinstance(key, bytes):
        return key
    if isinstance(key, str):
        return key.encode("utf-8")
    if isinstance(key, int):
        # Signed encoding handles negative integers; at least one byte is used.
        length = max(1, (key.bit_length() + 8) // 8)
        return key.to_bytes(length, byteorder="little", signed=True)
    # A deterministic representation for common other hashable key types.
    return repr(key).encode("utf-8")


def division_hash(key: K, capacity: int) -> int:
    """Original division method: Python's key hash modulo table capacity."""
    return hash(key) % capacity


def multiplicative_hash(key: K, capacity: int) -> int:
    """64-bit multiplicative hash using the high bits of a golden-ratio product."""
    # Fold every input byte into a 64-bit polynomial pre-hash, then use the
    # high bits of Knuth's golden-ratio multiplication to choose the bucket.
    if isinstance(key, int):
        value = key & _MASK_64
    else:
        value = 0
        for byte in _key_to_bytes(key):
            value = (value * 257 + byte) & _MASK_64
    mixed = (value * 11400714819323198485) & _MASK_64
    return (mixed * capacity) >> 64


def fnv1a_hash(key: K, capacity: int) -> int:
    """FNV-1a 64-bit hash over the UTF-8/raw-byte/integer encoding of a key."""
    value = _FNV_OFFSET_BASIS
    for byte in _key_to_bytes(key):
        value ^= byte
        value = (value * _FNV_PRIME) & _MASK_64
    return value % capacity


def _next_prime_capacity(current: int) -> int:
    candidate = current * 2 + 1
    while True:
        is_prime = candidate >= 2 and all(
            candidate % divisor for divisor in range(2, int(candidate ** 0.5) + 1)
        )
        if is_prime:
            return candidate
        candidate += 2


class HashMap(Generic[K, V]):
    """Separate chaining with independently configurable hashing and growth."""

    def __init__(
        self,
        max_load_factor: float = 0.75,
        hash_fn: HashFunction[K] = division_hash,
        capacity_strategy: CapacityStrategy = "prime",
    ) -> None:
        if not (0.0 < max_load_factor <= 1.0):
            raise ValueError(f"max_load_factor must be in (0, 1], got {max_load_factor}")
        if capacity_strategy not in ("prime", "power_of_two"):
            raise ValueError("capacity_strategy must be 'prime' or 'power_of_two'")
        if not callable(hash_fn):
            raise TypeError("hash_fn must be callable")

        self._max_load_factor = max_load_factor
        self._hash_fn = hash_fn
        self._capacity_strategy = capacity_strategy
        self._capacity_index = 0
        self._capacity = _PRIME_CAPACITIES[0] if capacity_strategy == "prime" else 8
        self._buckets: list[list[tuple[K, V]]] = [[] for _ in range(self._capacity)]
        self._size = 0

    def _bucket_for(self, key: K, capacity: int) -> int:
        # Modulo is a final safety guard for custom hash functions.
        return self._hash_fn(key, capacity) % capacity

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

    def _next_capacity(self) -> int:
        if self._capacity_strategy == "power_of_two":
            return self._capacity * 2
        if self._capacity_index + 1 < len(_PRIME_CAPACITIES):
            self._capacity_index += 1
            return _PRIME_CAPACITIES[self._capacity_index]
        return _next_prime_capacity(self._capacity)

    def _maybe_rehash(self) -> None:
        while self._size / self._capacity > self._max_load_factor:
            new_capacity = self._next_capacity()
            new_buckets: list[list[tuple[K, V]]] = [[] for _ in range(new_capacity)]
            for bucket in self._buckets:
                for key, value in bucket:
                    new_buckets[self._bucket_for(key, new_capacity)].append((key, value))
            self._buckets = new_buckets
            self._capacity = new_capacity

    def __len__(self) -> int:
        return self.size()

    def __contains__(self, key: object) -> bool:
        try:
            return self.contains(key)  # type: ignore[arg-type]
        except (TypeError, AttributeError):
            return False

    def __getitem__(self, key: K) -> V:
        return self.get(key)

    def __setitem__(self, key: K, value: V) -> None:
        self.set(key, value)

    def __delitem__(self, key: K) -> None:
        self.remove(key)
