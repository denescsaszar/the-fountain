import json
import unittest
from pathlib import Path
from validator import parse, MAX_BYTES

EXAMPLE = Path(__file__).parent / "examples" / "memory-of-rain.json"

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.raw = EXAMPLE.read_bytes()
        self.value = json.loads(self.raw)

    def test_example(self):
        self.assertEqual(parse(self.raw)["version"], "0.1")

    def test_invalid_fields(self):
        for key, value in [("energy", True), ("energy", -1), ("energy", float("inf")), ("form", "script"), ("palette", ["url(x)"]), ("unknown", "x"), ("space", {"density": 1}), ("time", {"period_seconds": 0})]:
            with self.subTest(key=key, value=value):
                with self.assertRaises(ValueError):
                    parse(json.dumps(dict(self.value, **{key:value})).encode())

    def test_bad_inputs(self):
        for raw in [b" "*(MAX_BYTES+1), b'{"a":1,"a":2}', b'{"energy":NaN}', b"\xff", b"[]", b"["*4000+b"]"*4000]:
            with self.subTest(raw=raw[:30]):
                with self.assertRaises(ValueError):
                    parse(raw)

if __name__ == "__main__":
    unittest.main()
