import unittest
from src.core.interfaces import Prompt, Sample, normalize_question


class Contracts(unittest.TestCase):
    def test_prompt_holds_out_answer(self):
        sample = Sample("x", "Which?", "secret")
        demos = [dict(question="Demo?", answer="A", cot="Because B.")]
        prompt = Prompt(sample.question, demos, "standard").render()
        self.assertNotIn("secret", prompt)
        self.assertNotIn("Because", prompt)
        self.assertTrue(prompt.endswith("Q: Which?\nA:"))
        with self.assertRaises(ValueError):
            Prompt(sample.question, demos, "zero_shot").render()

    def test_stem(self):
        self.assertEqual(normalize_question("  Cat?  Answer Choices: (a) one"), "cat?")
