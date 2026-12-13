import unittest
from fractions import Fraction
from src.arithmetic.calculator import compute, correct, postprocess
from src.arithmetic.gsm8k import extract


class Calculator(unittest.TestCase):
    def derive(self, text):
        return correct(text, extract(text))

    def test_multistep_propagation(self):
        text = "Start with 2 + 3 = 4. Then 4 x 2 = 9. The answer is 9."
        result, rule, audit = self.derive(text)
        self.assertEqual((result, rule), ("10", "updated"))
        self.assertEqual([v["calculated"] for v in audit], ["5", "10"])

    def test_precedence_and_numbers(self):
        for expr, expected in [("(8 - 2) ÷ 4", Fraction(3, 2)), ("-3 × 2 + 1", -5),
                               ("1,200 / 4", 300), ("0.1 + 0.2", Fraction(3, 10)), ("1/2 * 8", 4)]:
            with self.subTest(expr=expr):
                self.assertEqual(compute(expr, {}), expected)

    def test_formatted_or_separate_final(self):
        self.assertEqual(self.derive("<<4*4=15>>. The answer is 15.")[0], "16")
        self.assertEqual(self.derive("3 x 25 x 8 = 300.\nThe answer is 300.")[0], "600")
        self.assertEqual(self.derive("2 + 3 = 4. The answer is 14.")[0], "14")
        self.assertEqual(self.derive("2 + 3 = 4. This is incomplete.")[0], None)

    def test_non_arithmetic_and_ambiguous(self):
        for s in ("2 ** 8 = 6", "1 / 0 = 6", "abs(2) + 4 = 6", "y^2 + 1 = 6"):
            with self.subTest(s=s):
                self.assertEqual(self.derive(s+". The answer is 6.")
                                 [:2], ("6", "unsupported_or_ambiguous"))
        self.assertEqual(self.derive("2+2=3. Then 8+1=3. The answer is 3.")
                         [:2], ("3", "no_unique_final_match"))

    def test_previous_fraction_and_punctuation(self):
        text = "1 / 4 = 1/2, then 1/2 * 8 = 4. The answer is 4."
        self.assertEqual(self.derive(text)[0],"2")
        self.assertEqual(self.derive("1+3 = 6 - 2. The answer is 6.")[0],"6")

    def test_no_gold_leak_or_modification(self):
        base = dict(phase="main", bench="gsm8k", method="cot", model="3B", id="x", configuration_hash="abc",
                    raw="2 + 3 = 4. The answer is 4.", answer="4", correct=False, gold="5")
        original = base.copy()
        rows = list(postprocess([base, dict(base, gold="99"), dict(base, method="standard"),
                                 dict(base, phase="pilot")]))
        self.assertEqual([r["calculator_answer"] for r in rows], ["5", "5"])
        self.assertEqual([r["calculator_correct"] for r in rows], [True, False])
        self.assertEqual(original, base)

    def test_currency_prefix_validation(self):
        for expr in ("$20 - $5", "$ 20 - $ 5", "20 - $5"):
            with self.subTest(expr=expr):
                self.assertEqual(compute(expr, {}), 15)
        for expr in ("2$3 + 1", "2 $3 + 1", "$$5 + 2", "2 + $"):
            with self.subTest(expr=expr):
                with self.assertRaises(ValueError):
                    compute(expr, {})
        self.assertEqual(self.derive("2$3 + 1 = 3. The answer is 3.")[:2],
                         ("3", "unsupported_or_ambiguous"))

    def test_rhs_must_be_single_number(self):
        for suffix in (" x 2", " X 2", " x2", "(2)", " (2 + 1)", " - 2"):
            with self.subTest(suffix=suffix):
                self.assertEqual(self.derive("2 + 3 = 4" + suffix + ". The answer is 4.")[:2],
                                 ("4", "unsupported_or_ambiguous"))
        for suffix in (" xylophones", " dollars", " (apples)"):
            with self.subTest(suffix=suffix):
                self.assertEqual(self.derive("2 + 3 = 4" + suffix + ". The answer is 4.")[:2],
                                 ("5", "updated"))

    def test_negative_fraction_propagation(self):
        for sign in ("-", "−"):
            with self.subTest(sign=sign):
                text = f"3 - 5 = {sign}1/2. Then {sign}1/2 * 8 = -4. The answer is -4."
                result, rule, trace = self.derive(text)
                self.assertEqual((result, rule), ("-16", "updated"))
                self.assertEqual([v["calculated"] for v in trace], ["-2", "-16"])
        mapping = {Fraction(-1, 2): Fraction(-2)}
        self.assertEqual(compute("3-1/2*8", mapping), -1)  # binary minus is not a signed operand
        self.assertEqual(compute("3 - -1/2", mapping), 5)
        self.assertEqual(compute("-1/2 * 8", {}), -4)  # ordinary division retains precedence
        self.assertEqual(compute("-1/20 * 8", mapping), Fraction(-2, 5))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            compute("-1/2 * 8", {Fraction(-1, 2): None})

    def test_value_mapping_known_semantic_limitation(self):
        # The method deliberately maps by numeric value, not by semantic identity.
        # This test documents the current limitation, not a desired mathematical answer.
        text = "2 + 3 = 4. Then independent counts give 4 + 4 = 8. The answer is 8."
        self.assertEqual(self.derive(text)[:2], ("10", "updated"))
