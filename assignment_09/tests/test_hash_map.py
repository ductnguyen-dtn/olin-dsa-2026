import unittest
from hash_table.associative_array import HashMap, division_hash, multiplicative_hash, fnv1a_hash

HASH_FUNCTIONS = (division_hash, multiplicative_hash, fnv1a_hash)

class HashMapStrategyTests(unittest.TestCase):
    def test_cross_product_resize_get_delete(self):
        keys = [f"key-{i}" for i in range(250)]
        for fn in HASH_FUNCTIONS:
            for strategy in ("prime", "power_of_two"):
                with self.subTest(hash_fn=fn.__name__, strategy=strategy):
                    table = HashMap(max_load_factor=.60, hash_fn=fn, capacity_strategy=strategy)
                    for i, key in enumerate(keys): table.set(key, i * 3)
                    self.assertEqual(table.size(), len(keys))
                    for i, key in enumerate(keys):
                        self.assertTrue(table.contains(key)); self.assertEqual(table.get(key), i * 3)
                    for key in keys[::2]: table.remove(key)
                    self.assertEqual(table.size(), len(keys)//2)
                    for key in keys[1::2]: self.assertEqual(table.get(key), int(key.split('-')[1]) * 3)
                    for key in keys[::2]: self.assertFalse(table.contains(key))
    def test_hash_determinism_and_supported_types(self):
        for fn in HASH_FUNCTIONS:
            for key in (0, 1, -1, 123456789, "hello", "robot", b"bytes"):
                self.assertEqual(fn(key, 101), fn(key, 101))
    def test_update_does_not_duplicate(self):
        for fn in HASH_FUNCTIONS:
            table = HashMap(hash_fn=fn); table.set("same", 1); table.set("same", 2)
            self.assertEqual(table.size(), 1); self.assertEqual(table.get("same"), 2)
    def test_missing_key_raises(self):
        table = HashMap()
        with self.assertRaises(KeyError): table.get("missing")
        with self.assertRaises(KeyError): table.remove("missing")

if __name__ == "__main__": unittest.main()
