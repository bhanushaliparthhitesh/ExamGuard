import unittest
from unittest.mock import patch
import pymupdf
from examguard.document import DEMO, COURSES
from examguard.engine import Engine
from examguard import local


def example():
    with pymupdf.open() as doc:
        for text in [
            "Page replacement algorithms include FIFO and LRU.",
            "The graph traversal algorithms are BFS and DFS.",
        ]:
            page = doc.new_page()
            page.insert_text((35, 60), text)
        return Engine(doc.tobytes(), "sample.pdf")


class Tests(unittest.TestCase):
    def setUp(self):
        self.engine = example()

    def test_page_word_is_retained(self):
        self.assertEqual(
            self.engine.audit("Page replacement with FIFO", "bm25")["source"]["page"], 1
        )

    def test_custom_pdf(self):
        self.assertFalse(self.engine.meta["demo"])
        self.assertEqual(self.engine.meta["pages"], 2)
        self.assertEqual(
            self.engine.ask("Which graph traversal algorithms?", "bm25", ai=False)["sources"][0][
                "page"
            ],
            2,
        )

    def test_absent(self):
        with patch.object(local, "generate", side_effect=AssertionError):
            self.assertEqual(
                self.engine.ask("Mars weather forecast", "bm25")["status"], "unverified"
            )

    def test_fake_number(self):
        with patch.object(
            local, "generate", return_value={"answer": "There are 912 graph traversal algorithms."}
        ):
            self.assertEqual(
                self.engine.ask("Graph traversal algorithms", "bm25")["status"], "unverified"
            )

    def test_bad_file(self):
        with self.assertRaises(ValueError):
            Engine(b"not a PDF", "bad.pdf")

    def test_fake_quote(self):
        with patch.object(
            local,
            "generate",
            return_value={"question": "Define BFS", "quote": "BFS fabricated quotation"},
        ):
            with self.assertRaises(ValueError):
                self.engine.correct("Define blockchain", "bm25", "", "BFS")

    @unittest.skipUnless(DEMO.exists(), "run setup_demo.py first")
    def test_course(self):
        demo = Engine(DEMO.read_bytes(), "demo")
        self.assertEqual(demo.meta["pages"], 44)
        self.assertTrue(demo.meta["demo"])
        for q, expected in [
            ("ACID properties", "Topic match"),
            ("Rabin Karp algorithm", "Other course"),
            ("normalization and blockchain", "Review"),
            ("MongoDB sharding", "Unverified"),
        ]:
            self.assertEqual(demo.audit(q, "bm25", COURSES[35])["status"], expected)
        self.assertEqual(
            demo.search("Which module covers ACID properties in DBMS?", "bm25")[0]["page"], 36
        )


if __name__ == "__main__":
    unittest.main()
