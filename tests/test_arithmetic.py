import unittest
from src.arithmetic.gsm8k import extract, adapt


class Arithmetic(unittest.TestCase):
    def test_exact_numbers(self):
        for raw, gold in [("The answer is 1,200 dollars.", "1200"), ("-3", "-3"), ("#### -0.25", "-1/4"),
                          ("The answer is 2/8.", "1/4"), ("Final answer: $3.50", "7/2"), ("6 km.", "6")]:
            with self.subTest(raw=raw):
                self.assertEqual(extract(raw), gold)

    def test_intermediate_or_truncated(self):
        for text in ("12 + 3 = 15, then", "The answer is", "1,24", "1 or 3", "2/0", "I tried 7."):
            self.assertIsNone(extract(text))
        self.assertEqual(extract("Used 2 and 5. The answer is 7.\nQ: New? 99"), "7")

    def test_reference(self):
        self.assertEqual(adapt(dict(question="?", answer="Steps. #### 2.5"), 17).gold, "5/2")
        with self.assertRaises(ValueError):
            adapt(dict(question="?", answer="3"), 0)

    def test_answer_without_period_and_units(self):
        for raw, expected in [("The answer is 5", "5"), ("The answer is 0.", "0"),
                              ("The answer is −0.25.", "-1/4"), ("5 DOLLARS", "5"),
                              ("The answer is 5 dollars.", "5")]:
            with self.subTest(raw=raw):
                self.assertEqual(extract(raw), expected)

    def test_strict_answer_policy(self):
        for raw in ("The answer is 5. Actually 6.", "1.5/2", "5 bananas", "**5**", "1 or 3"):
            with self.subTest(raw=raw):
                self.assertIsNone(extract(raw))
        with self.assertRaises(ValueError):
            adapt(dict(question="?", answer="Steps. #### 2/0"), 0)
