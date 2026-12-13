"""Unit tests & pre-submission guard for demo/ package.

Run unit tests:
    python -m unittest demo/test_demo.py -v

Run strict pre-submission guard (MUST PASS before final defense/submission):
    python demo/test_demo.py --check-submission
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from demo.build_data import build_demo_files, inspect_report_dir, pair_prediction_records
from demo.charts import build_interactive_scaling_chart, compute_label_offset, plot_scaling_chart
from demo.data_loader import check_ready_for_submission, load_demo_bundle
from demo.live_runner import build_live_prompts, extract_live_answer


class DemoUnitTests(unittest.TestCase):
    def test_mock_fallback_sets_is_mock_true_and_loads_all_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = load_demo_bundle(
                report_dir=Path(tmp) / "no_report",
                demo_data_dir=Path(tmp) / "no_data",
                allow_mock_fallback=True,
            )
            self.assertTrue(bundle.is_mock)
            self.assertIsNotNone(bundle.accuracy_df)
            self.assertIsNotNone(bundle.paired_df)
            self.assertIsNotNone(bundle.ood_df)
            self.assertIsNotNone(bundle.calculator_df)
            self.assertGreater(len(bundle.samples), 0)
            self.assertIn("tab2_pinned", bundle.pinned)
            self.assertIn("tab3_pinned", bundle.pinned)

    def test_graceful_missing_files_does_not_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            r_dir = Path(tmp) / "report"
            d_dir = Path(tmp) / "data"
            r_dir.mkdir()
            d_dir.mkdir()
            # Only create accuracy_completion.csv; leave other 3 CSVs and samples.jsonl missing
            (r_dir / "accuracy_completion.csv").write_text(
                "model,bench,method,n,planned,complete,accuracy\n0.5B,gsm8k,standard,10,10,True,5.0\n",
                encoding="utf-8",
            )
            bundle = load_demo_bundle(report_dir=r_dir, demo_data_dir=d_dir, allow_mock_fallback=True)
            self.assertFalse(bundle.is_mock)
            self.assertIsNotNone(bundle.accuracy_df)
            self.assertIsNone(bundle.paired_df)
            self.assertIsNone(bundle.ood_df)
            self.assertIsNone(bundle.calculator_df)
            self.assertEqual(bundle.samples, [])
            self.assertGreaterEqual(len(bundle.missing_files), 4)

    def test_pre_submission_guard_blocks_mock_data_and_passes_clean_real_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Fallback to mock must fail guard
            ok, issues = check_ready_for_submission(Path(tmp) / "missing_r", Path(tmp) / "missing_d")
            self.assertFalse(ok)
            self.assertTrue(any("MOCK" in i for i in issues))

            # Clean real data must pass guard
            r_dir = Path(tmp) / "real_r"
            d_dir = Path(tmp) / "real_d"
            r_dir.mkdir()
            d_dir.mkdir()
            (r_dir / "accuracy_completion.csv").write_text(
                "model,bench,method,n,planned,complete,accuracy\n3B,gsm8k,cot,200,200,True,31.5\n",
                encoding="utf-8",
            )
            (d_dir / "samples.jsonl").write_text(
                json.dumps({"sample_id": "1", "bench": "gsm8k", "model": "3B", "cot_correct": True}) + "\n",
                encoding="utf-8",
            )
            (d_dir / "pinned.json").write_text(json.dumps({"is_mock": False, "tab2_pinned": [], "tab3_pinned": []}), encoding="utf-8")
            ok_real, issues_real = check_ready_for_submission(r_dir, d_dir)
            self.assertTrue(ok_real, msg=issues_real)

            # Copying a mock CSV into real dir MUST STILL be caught (cannot bypass guard)
            (r_dir / "accuracy_completion.csv").write_text(
                "model,bench,method,n,planned,complete,accuracy,source\n3B,gsm8k,cot,200,200,True,31.5,MOCK\n",
                encoding="utf-8",
            )
            bundle_copied = load_demo_bundle(r_dir, d_dir, allow_mock_fallback=True)
            self.assertTrue(bundle_copied.is_mock)
            ok_copied, _ = check_ready_for_submission(r_dir, d_dir)
            self.assertFalse(ok_copied)

    def test_build_data_pairs_predictions_and_inspects_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            pred_dir = Path(tmp) / "preds"
            out_dir = Path(tmp) / "out"
            pred_dir.mkdir()
            # Test the agreed minimal team JSONL schema (dataset/mode/output/id/prompt)
            raw_rows = [
                {"dataset": "gsm8k", "model": "Qwen2.5-3B", "mode": "standard", "id": "gsm8k_0042", "question": "1+1?", "prompt": "Q: ...", "output": "The answer is 3.", "pred": "3", "gold": "2", "correct": False},
                {"dataset": "gsm8k", "model": "Qwen2.5-3B", "mode": "cot", "id": "gsm8k_0042", "question": "1+1?", "prompt": "Q: ...", "output": "1+1=2. The answer is 2.", "pred": "2", "gold": "2", "correct": True},
            ]
            (pred_dir / "gsm8k.jsonl").write_text("\n".join(json.dumps(r) for r in raw_rows) + "\n", encoding="utf-8")
            samples_path, pinned_path = build_demo_files(pred_dir, out_dir)
            self.assertTrue(samples_path.is_file())
            self.assertTrue(pinned_path.is_file())
            paired = pair_prediction_records(raw_rows)
            self.assertEqual(len(paired), 1)
            self.assertEqual(paired[0]["model"], "3B")
            self.assertEqual(paired[0]["sample_id"], "gsm8k_0042")
            self.assertTrue(paired[0]["cot_correct"])
            self.assertFalse(paired[0]["std_correct"])

            # Inspect mock report dir
            report_text = inspect_report_dir(Path("demo/data/mock"))
            self.assertIn("accuracy_completion.csv", report_text)

    def test_charts_render_for_gsm8k_and_csqa(self):
        # Dynamic label placement: higher value above (+10), lower value below (-16)
        self.assertEqual(compute_label_offset(83.5, 78.5), 10)
        self.assertEqual(compute_label_offset(78.5, 83.5), -16)
        self.assertEqual(compute_label_offset(46.0, 45.5), 10)
        self.assertEqual(compute_label_offset(45.5, 46.0), -16)

        bundle = load_demo_bundle(report_dir="nonexistent", demo_data_dir="nonexistent", allow_mock_fallback=True)
        for bench in ("gsm8k", "commonsenseqa"):
            fig = plot_scaling_chart(bundle.accuracy_df, bench, show_palm_ref=True, is_mock=True)
            self.assertIsNotNone(fig)
            self.assertEqual(fig.axes[0].get_xscale(), "log")
            # Verify Altair interactive chart builds cleanly when altair is installed
            try:
                import altair  # noqa: F401
                alt_chart = build_interactive_scaling_chart(bundle.accuracy_df, bench, show_palm_ref=True, is_mock=True)
                self.assertIsNotNone(alt_chart)
                spec = alt_chart.to_dict()
                self.assertIn("layer", spec)
            except ImportError:
                pass

    def test_empty_zero_byte_csv_does_not_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            r_dir = Path(tmp) / "report"
            r_dir.mkdir()
            (r_dir / "accuracy_completion.csv").write_text(
                "model,bench,method,n,planned,complete,accuracy\n0.5B,commonsenseqa,cot,200,200,True,46.0\n",
                encoding="utf-8",
            )
            (r_dir / "symbolic_ood_drop.csv").write_text("", encoding="utf-8")
            bundle = load_demo_bundle(report_dir=r_dir, demo_data_dir=Path(tmp) / "data", allow_mock_fallback=True)
            self.assertFalse(bundle.is_mock)
            self.assertTrue(bundle.ood_df.empty)
            self.assertEqual(len(bundle.empty_files), 1)
            inspected = inspect_report_dir(r_dir)
            self.assertIn("EMPTY 0 bytes", inspected)

    def test_live_runner_prompts_and_extractors(self):
        p_gsm = build_live_prompts("gsm8k", "How many apples?")
        self.assertIn("Q: How many apples?\nA:", p_gsm["standard"])
        self.assertIn("Q: How many apples?\nA:", p_gsm["cot"])
        self.assertNotEqual(p_gsm["standard"], p_gsm["cot"])
        self.assertEqual(extract_live_answer("gsm8k", "3 + 6 = 9. The answer is 9."), "9")
        self.assertEqual(
            extract_live_answer("commonsenseqa", "So the answer is (d).", options={"A": "a", "B": "b", "C": "c", "D": "d", "E": "e"}),
            "D",
        )
        self.assertEqual(extract_live_answer("coin_flip", "So the answer is no."), "no")
        self.assertEqual(
            extract_live_answer("last_letter", "So the answer is ya.", question='Take the last letters of "Lady Gaga".'),
            "ya",
        )


if __name__ == "__main__":
    if "--check-submission" in sys.argv:
        ok, issues = check_ready_for_submission()
        if ok:
            print("PASS: Demo is using clean REAL data (no MOCK markers detected).")
            sys.exit(0)
        print("FAIL — CHƯA ĐƯỢC NỘP / BẢO VỆ:")
        for issue in issues:
            print(f" - {issue}")
        sys.exit(1)
    unittest.main()
