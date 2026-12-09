import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from textkit import normalize_space, word_count  # noqa: E402


class NormalizeSpaceTest(unittest.TestCase):
    def test_collapses_runs(self):
        self.assertEqual(normalize_space("  a \t b\n\nc  "), "a b c")

    def test_empty(self):
        self.assertEqual(normalize_space("   "), "")


class WordCountTest(unittest.TestCase):
    def test_counts_words(self):
        self.assertEqual(word_count("one two  three"), 3)

    def test_empty(self):
        self.assertEqual(word_count(""), 0)


if __name__ == "__main__":
    unittest.main()
