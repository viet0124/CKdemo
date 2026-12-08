import unittest
from src.commonsense.commonsenseqa import adapt, extract


class Choices(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="abc", question="Which?", choices=dict(label=list("ABCDE"),
                        text=["red", "hot dog", "bee", "box", "tie"]), answerKey="B")
        self.s = adapt(self.row, 0)

    def test_label_or_option_text(self):
        for raw in ["b", "(B).", "The answer is (b).", "Final answer: HOT DOG."]:
            self.assertEqual(extract(raw, self.s), "B")

    def test_ambiguous_choice(self):
        for raw in ["(f)", "B or A", "the option might be red", ""]:
            self.assertIsNone(extract(raw, self.s))

    def test_missing_label(self):
        self.row["answerKey"] = ""
        with self.assertRaises(ValueError):
            adapt(self.row, 0)

    def test_letter_with_matching_option_text(self):
        for raw, expected in [
            ("a", "A"),
            ("(a)", "A"),
            ("  (B)  ", "B"),
            ("b)", "B"),
            ("option b)", "B"),
            ("The answer is (a)\nBecause red is a color.", "A"),
            ("The answer is (b) hot dog.", "B"),
            ("Final answer: b)   Hot Dog.", "B"),
            ("The answer is option (b): hot dog.", "B"),
            ("The answer is (b) - hot dog.", "B"),
            ("The answer is (b) hot dog.\n\nQ: Next?\nA: (a) red.", "B"),
        ]:
            self.assertEqual(extract(raw, self.s), expected, msg=raw)

    def test_contradictory_or_truncated_outputs_return_none(self):
        for raw in [
            "a or b",
            "B or A",
            "a\nBecause red is a color.",
            "The answer is (b) red.",
            "a) hot dog",
            "The answer is (b), because it is tasty",
            "First we consider the choices.\nMaybe hot dog",
            "The answer is ",
        ]:
            self.assertIsNone(extract(raw, self.s), msg=raw)
