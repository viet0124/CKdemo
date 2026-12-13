import unittest
from src.core.interfaces import Sample, examples
from src.core.prompt_builder import build
from src.core.dataset_loader import partition


class PromptTest(unittest.TestCase):
    def test_paired_prompt(self):
        s = Sample("x", "Held out?", "SECRET")
        std = build("commonsenseqa", s, "standard", 7)
        cot = build("commonsenseqa", s, "cot", 7)
        for ex in examples("commonsenseqa"):
            self.assertIn(ex["question"], std)
            self.assertIn(ex["question"], cot)
            self.assertNotIn(ex["cot"], std)
        self.assertNotIn("SECRET", cot)
        with self.assertRaises(ValueError):
            build("commonsenseqa", s, "cot", 6)

    def test_fixed_disjoint_partitions(self):
        rows = [Sample(str(i), f"question {i}", "A") for i in range(20)]
        rows.append(Sample("x", examples("commonsenseqa")[0]["question"], "E"))

        def split():
            return partition("commonsenseqa", rows, lambda x, i: x, 10, 42, 3)
        out = split()
        all_rows = sum(out.values(), [])
        self.assertEqual(out, split())
        self.assertEqual(len(set(s.id for s in all_rows)), 15)
        self.assertNotIn("x", [s.id for s in all_rows])

    def test_commonsense_config_and_exemplars_contract(self):
        from src.core.config import read_config
        cfg = read_config("configs/commonsense.yaml")
        spec = cfg["benchmarks"]["commonsenseqa"]
        self.assertEqual(spec["split"], "validation")
        self.assertEqual(spec["n"], 200)
        self.assertEqual(spec["shots"], 7)
        self.assertEqual(spec["max_new_tokens"], {"standard": 128, "cot": 128})
        self.assertEqual(spec["priorities"], {"0.5B": "P0", "3B": "P0", "14B": "P0"})
        demos = examples("commonsenseqa")
        self.assertEqual(len(demos), 7)
        for ex in demos:
            self.assertTrue(ex["question"] and ex["cot"] and ex["answer"].startswith("("))

    def test_partition_rejects_repeated_id_and_overlap(self):
        rows = [Sample(f"id-{i}", f"unique question {i}?", "A") for i in range(6)]
        rows.append(Sample("id-0", "another unique question?", "B"))
        with self.assertRaisesRegex(ValueError, "Repeated sample ID"):
            partition("commonsenseqa", rows, lambda x, i: x, 2, 42, 2)
        s_leak = Sample("leak", examples("commonsenseqa")[0]["question"], "E")
        with self.assertRaisesRegex(ValueError, "overlaps with a demonstration"):
            build("commonsenseqa", s_leak, "standard", 7)
