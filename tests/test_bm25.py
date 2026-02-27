import unittest

from food_delivery_agent.rag.bm25 import BM25Index


class TestBM25(unittest.TestCase):
    def test_search_returns_best_doc(self) -> None:
        docs = ["apple banana", "banana orange", "car truck"]
        idx = BM25Index.from_corpus(docs)
        top = idx.search("orange", k=1)
        self.assertEqual(top, [1])


if __name__ == "__main__":
    unittest.main()


