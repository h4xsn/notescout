from pathlib import Path
import unittest
from notescout import paragraphs, search, tokenize


class SearchTests(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(tokenize("C++, C# & Stack"), ["c++", "c#", "stack"])

    def test_ranking(self):
        docs = [("a", "stack frame"), ("b", "stack push")]
        self.assertEqual(search(docs, "push STACK", 1)[0][1], "b")

    def test_absent(self):
        self.assertEqual(search([], "hello"), [])
        self.assertEqual(search([("a", "hello")], "tree"), [])

    def test_example(self):
        self.assertEqual(search(paragraphs(Path("notes")), "XOR")[0][1], "logic.txt")
