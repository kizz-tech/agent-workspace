import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from greeting import greet


class Greet(unittest.TestCase):
    def test_greets_by_name(self):
        self.assertEqual(greet(" world "), "Hello, world!")

    def test_refuses_an_empty_name(self):
        with self.assertRaises(ValueError):
            greet("  ")


if __name__ == "__main__":
    unittest.main()
