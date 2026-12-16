import json
import unittest
from pathlib import Path
from language.validator import parse, load

EXAMPLE = Path(__file__).parent / "examples/memory-of-rain.json"

class ValidatorTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(load(EXAMPLE)["version"], "0.1")

    def test_invalid_fields(self):
        for key, value in [
            ("energy", True), ("energy", -1), ("energy", 2),
            ("energy", float("inf")), ("energy", float("nan")),
            ("palette", ["url(https://example.com)"]), ("palette", []),
            ("form", "script"), ("title", ""), ("title", "x"*101),
            ("intention", "\ud800"), ("space", {"density": 1}),
            ("time", {"period_seconds": 121}), ("extra", "code"),
        ]:
            with self.subTest(key=key, value=repr(value)):
                v = load(EXAMPLE)
                v[key] = value
                with self.assertRaises(ValueError):
                    parse(json.dumps(v).encode())

    def test_invalid_bytes(self):
        for raw in [b" "*8193, b"\xff", b'{"a":1,"a":2}',
                    b"["*4000+b"]"*4000, b"null", b"{}"]:
            with self.subTest(size=len(raw)):
                with self.assertRaises(ValueError):
                    parse(raw)

    def test_text_is_inert_data(self):
        v = load(EXAMPLE)
        v["intention"] = "<script>example</script>"
        self.assertEqual(parse(json.dumps(v).encode())["intention"], v["intention"])

if __name__ == "__main__":
    unittest.main()
