import unittest

from src.evaluator import (
    apply_external_calculator,
    compute_accuracy,
    extract_answer,
    safe_eval_arithmetic,
)
from src.llm_client import MockLLMClient
from src.prompts import build_prompt
from src.symbolic_data import (
    generate_coin_flip_dataset,
    generate_last_letter_dataset,
)


class TestPrompts(unittest.TestCase):
    def test_math_standard_vs_cot_and_ablations(self):
        q = "The cafeteria had 23 apples. If they used 20 to make lunch and bought 6 more, how many apples do they have?"
        std_prompt = build_prompt("math", q, mode="standard", num_shots=2)
        cot_prompt = build_prompt("math", q, mode="cot", num_shots=2)
        eq_prompt = build_prompt("math", q, mode="equation_only", num_shots=2)
        dots_prompt = build_prompt("math", q, mode="variable_compute", num_shots=2)
        after_prompt = build_prompt("math", q, mode="cot_after_answer", num_shots=2)

        self.assertIn("The answer is 6.", std_prompt)
        self.assertNotIn("21 - 15 = 6", std_prompt)
        self.assertIn("21 - 15 = 6", cot_prompt)
        self.assertIn("21 - 15 = 6", eq_prompt)
        self.assertIn("...", dots_prompt)
        self.assertIn("The answer is 6. Reason:", after_prompt)
        self.assertTrue(cot_prompt.endswith(f"Q: {q}\nA:"))

    def test_annotators_abc_differ(self):
        q = "Test question?"
        p_a = build_prompt("math", q, mode="cot", annotator="A", num_shots=1)
        p_b = build_prompt("math", q, mode="cot", annotator="B", num_shots=1)
        p_c = build_prompt("math", q, mode="cot", annotator="C", num_shots=1)
        self.assertNotEqual(p_a, p_b)
        self.assertNotEqual(p_a, p_c)
        self.assertNotEqual(p_b, p_c)

    def test_commonsense_and_symbolic_tasks_supported(self):
        for task in ["aqua", "csqa", "strategyqa", "date", "sports", "last_letter", "coin_flip"]:
            prompt = build_prompt(task, "Sample question?", mode="cot", num_shots=2)
            self.assertIn("Q: Sample question?\nA:", prompt)


class TestEvaluator(unittest.TestCase):
    def test_extract_numeric_answers(self):
        self.assertEqual(extract_answer("5 + 6 = 11. The answer is 11.", "numeric"), "11")
        self.assertEqual(extract_answer("Total is $1,392. The answer is $1,392.", "numeric"), "1392")
        self.assertEqual(extract_answer("So the answer is -19.", "numeric"), "-19")
        self.assertEqual(extract_answer("The answer is 3.50.", "numeric"), "3.5")
        self.assertIsNone(extract_answer("I do not know how to solve this.", "numeric"))

    def test_extract_choice_yesno_and_string(self):
        self.assertEqual(extract_answer("So the answer is (b).", "multiple_choice"), "b")
        self.assertEqual(extract_answer("Thus, it will float. So the answer is no.", "yes_no"), "no")
        self.assertEqual(extract_answer("Concatenating them is 'ya'. So the answer is ya.", "string"), "ya")

    def test_safe_eval_arithmetic_and_external_calculator(self):
        self.assertAlmostEqual(safe_eval_arithmetic("3 * 25 * 8"), 600.0)
        self.assertAlmostEqual(safe_eval_arithmetic("(4 + 20) * 0.25"), 6.0)
        self.assertIsNone(safe_eval_arithmetic("10 / 0"))
        self.assertIsNone(safe_eval_arithmetic("__import__('os').system('echo hi')"))

        # Paper Table 10 calculator error example: 3 x 25 x 8 = 300 -> corrected to 600
        wrong_cot = "Dan plants 3 rose bushes. Each has 25 roses and 8 thorns. So 3 * 25 * 8 = 300. The answer is 300."
        fixed = apply_external_calculator(wrong_cot)
        self.assertEqual(extract_answer(fixed, "numeric"), "600")

    def test_compute_accuracy(self):
        metrics = compute_accuracy(["11", "9", None, "42"], ["11", "9.0", "5", "40"], "numeric")
        self.assertEqual(metrics["correct"], 2)
        self.assertEqual(metrics["total"], 4)
        self.assertAlmostEqual(metrics["accuracy"], 50.0)


class TestSymbolicData(unittest.TestCase):
    def test_last_letter_deterministic_and_ood(self):
        d1 = generate_last_letter_dataset(n=10, num_words=2, seed=42)
        d2 = generate_last_letter_dataset(n=10, num_words=2, seed=42)
        self.assertEqual(d1, d2)
        self.assertEqual(len(d1), 10)
        for item in d1:
            self.assertEqual(len(item["answer"]), 2)

        d_ood = generate_last_letter_dataset(n=10, num_words=4, seed=42)
        for item in d_ood:
            self.assertEqual(len(item["answer"]), 4)

    def test_coin_flip_deterministic_and_ood(self):
        c1 = generate_coin_flip_dataset(n=10, num_flips=2, seed=42)
        c2 = generate_coin_flip_dataset(n=10, num_flips=2, seed=42)
        self.assertEqual(c1, c2)
        for item in c1:
            self.assertIn(item["answer"], {"yes", "no"})
            flips = item["question"].count(" flips the coin.")
            expected = "yes" if flips % 2 == 0 else "no"
            self.assertEqual(item["answer"], expected)

        c_ood = generate_coin_flip_dataset(n=10, num_flips=4, seed=42)
        self.assertEqual(len(c_ood), 10)
        for item in c_ood:
            flips = item["question"].count(" flips the coin.")
            self.assertEqual(item["answer"], "yes" if flips % 2 == 0 else "no")


class TestMockClient(unittest.TestCase):
    def test_mock_client_returns_string(self):
        client = MockLLMClient(model_name="mock-7b")
        out = client.generate("Q: Test?\nA:")
        self.assertIsInstance(out, str)
        self.assertIn("The answer is", out)


if __name__ == "__main__":
    unittest.main()
