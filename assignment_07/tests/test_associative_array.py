import pytest

from hash_table.associative_array import HashMap, _PRIME_CAPACITIES


def test_set_get_roundtrip() -> None:
    m: HashMap[str, int] = HashMap()
    m.set("a", 1)
    m.set("b", 2)
    assert m.get("a") == 1
    assert m.get("b") == 2


def test_set_overwrites_existing_key() -> None:
    m: HashMap[str, int] = HashMap()
    m.set("a", 1)
    m.set("a", 2)
    assert m.get("a") == 2
    assert m.size() == 1


def test_contains() -> None:
    m: HashMap[str, int] = HashMap()
    m.set("a", 1)
    assert m.contains("a")
    assert not m.contains("b")


def test_get_missing_key_raises() -> None:
    m: HashMap[str, int] = HashMap()
    with pytest.raises(KeyError):
        m.get("missing")


def test_remove() -> None:
    m: HashMap[str, int] = HashMap()
    m.set("a", 1)
    m.remove("a")
    assert not m.contains("a")
    assert m.size() == 0


def test_remove_missing_key_raises() -> None:
    m: HashMap[str, int] = HashMap()
    with pytest.raises(KeyError):
        m.remove("missing")


def test_size_tracks_inserts_and_removes() -> None:
    m: HashMap[str, int] = HashMap()
    assert m.size() == 0
    m.set("a", 1)
    m.set("b", 2)
    assert m.size() == 2
    m.remove("a")
    assert m.size() == 1


def test_key_value_pairs_returns_everything_once() -> None:
    m: HashMap[str, int] = HashMap()
    entries = {"a": 1, "b": 2, "c": 3}
    for k, v in entries.items():
        m.set(k, v)
    assert dict(m.key_value_pairs()) == entries
    assert len(m.key_value_pairs()) == len(entries)


def test_dunder_methods() -> None:
    m: HashMap[str, int] = HashMap()
    m["a"] = 1
    assert m["a"] == 1
    assert "a" in m
    assert len(m) == 1
    del m["a"]
    assert "a" not in m
    assert len(m) == 0


def test_rehash_preserves_all_entries_across_several_growths() -> None:
    """Insert enough keys to force the table through several of the
    doubling-prime capacities in _PRIME_CAPACITIES, then check every
    key is still retrievable and the reported capacity actually grew."""
    m: HashMap[int, int] = HashMap()
    n = 2000
    for i in range(n):
        m.set(i, i * i)

    assert m.size() == n
    for i in range(n):
        assert m.get(i) == i * i
    assert m._capacity > _PRIME_CAPACITIES[0]
    assert m._capacity in _PRIME_CAPACITIES


def test_load_factor_stays_under_max_after_growth() -> None:
    m: HashMap[int, int] = HashMap(max_load_factor=0.75)
    for i in range(500):
        m.set(i, i)
    assert m.size() / m._capacity <= 0.75


def test_invalid_max_load_factor_rejected() -> None:
    with pytest.raises(ValueError):
        HashMap(max_load_factor=0.0)
    with pytest.raises(ValueError):
        HashMap(max_load_factor=1.5)
