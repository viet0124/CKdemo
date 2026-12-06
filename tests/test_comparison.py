import unittest

from scripts.generate_comparison_table import (
    build_comparison_rows,
    render_markdown_tables,
)


class TestComparisonTable(unittest.TestCase):
    def test_build_rows_computes_gains_and_handles_missing_values(self):
        original = {
            "reference_model": "PaLM 540B",
            "benchmarks": {
                "GSM8K": {"category": "Arithmetic", "standard": 17.9, "cot": 56.9},
                "SVAMP": {"category": "Arithmetic", "standard": 69.4, "cot": 79.0},
            },
        }
        reproduced = {
            "model": "Qwen2.5-7B-Instruct",
            "benchmarks": {
                "GSM8K": {"standard": 42.0, "cot": 78.5, "n_eval": 200},
                "SVAMP": {"standard": None, "cot": None, "n_eval": 200},
            },
        }

        rows = build_comparison_rows(original, reproduced)
        self.assertEqual(len(rows), 2)

        gsm = rows[0]
        self.assertEqual(gsm["benchmark"], "GSM8K")
        self.assertAlmostEqual(gsm["orig_gain"], 39.0)
        self.assertAlmostEqual(gsm["repro_gain"], 36.5)
        self.assertAlmostEqual(gsm["gap_cot_vs_paper"], 21.6)

        svamp = rows[1]
        self.assertIsNone(svamp["repro_gain"])
        self.assertIsNone(svamp["gap_cot_vs_paper"])

    def test_render_markdown_outputs_tbd_for_unrun_tasks(self):
        original = {
            "reference_model": "PaLM 540B",
            "benchmarks": {
                "GSM8K": {"category": "Arithmetic", "standard": 17.9, "cot": 56.9},
            },
        }
        reproduced = {
            "model": "TBD-Model",
            "benchmarks": {},
        }
        md = render_markdown_tables(original, reproduced)
        self.assertIn("GSM8K", md)
        self.assertIn("56.9", md)
        self.assertIn("TBD", md)


if __name__ == "__main__":
    unittest.main()
