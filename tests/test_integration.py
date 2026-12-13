from contextlib import contextmanager, redirect_stdout
import csv
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from src.core.archive import restore
from src.core.config import read_config, cells
from src.core.interfaces import GenerationResult, ROOT, Sample
from src.experiment_runner import run
from src.symbolic.tasks import partitions


class Pipeline(unittest.TestCase):
    def test_real_matrix(self):
        plan = cells(read_config())
        self.assertEqual((len(plan), len({(j["model"], j["bench"])
                         for j in plan}), sum(j["n"] for j in plan)), (28, 14, 6000))
        self.assertEqual([sum(j["n"] for j in plan if j["priority"] == x)
                         for x in ("P0", "P1", "P2")], [3900, 1200, 900])

    def test_notebook_entry_points(self):
        for i, script in enumerate(("arithmetic", "commonsense", "symbolic", "run_all_experiments"), 1):
            nb = json.loads((ROOT/f"notebooks/{i:02}_{script}.ipynb").read_text(encoding="utf-8"))
            code = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
            compile(code, "nb", "exec")
            self.assertIn("from src.experiment_runner import run", code)
            self.assertIn(f'CONFIG_NAME = "{script if i < 4 else "full_experiment"}.yaml"', code)

    def test_interruption_resume_report(self):
        # This deterministic test double produces no scientific data.
        cfg = read_config()
        cfg["batch_size"] = 2
        cfg["pilot_per_cell"] = 2
        for spec in cfg["benchmarks"].values():
            spec.update(n=6, priorities={"0.5B": "P0"})

        def test_loader(b, spec, seed, pilot):
            if b in ("coin_flip", "last_letter"):
                return partitions(b, 6, seed, pilot)

            def build(p, n):
                return [Sample(f"{p}-{i}", f"{b} {p} {i}?", "1" if b == "gsm8k" else "A",
                               {"A": "one", "B": "two"} if b == "commonsenseqa" else {}) for i in range(n)]
            return dict(main=build("main", 6), smoke=build("smoke", 2), pilot=build("pilot", 2))

        class Fake:
            info = dict(load_seconds=0, device_map={}, parameters=1)
            broken = True

            def generate(self, prompts, max_tokens):
                if self.broken and any("gsm8k main" in p for p in prompts):
                    raise RuntimeError("test interruption")
                return [GenerationResult("", 10, 2, False, .01, len(prompts), [1]) for p in prompts]
        fake = Fake()

        @contextmanager
        def factory(s, c):
            yield fake

        def no_gpu():
            raise AssertionError("Accessed GPU in REPORT_ONLY")
        with tempfile.TemporaryDirectory() as d, patch("src.experiment_runner.read_config", return_value=cfg), redirect_stdout(io.StringIO()):
            first = Path(d)/"first"
            opts = dict(hours=2, backend=factory, loader=test_loader,
                        env_fn=lambda: {"gpus": ["fixture"]})
            incomplete = run(mode="FULL", output=first, **opts)
            self.assertTrue(any(r["technical"] for r in incomplete))
            next_folder = Path(d)/"next"
            restore(first.parent/"first-checkpoint.zip", next_folder)
            fake.broken = False
            summary = run(mode="RESUME", output=next_folder, **opts)
            self.assertTrue(all(r["complete"] for r in summary))
            self.assertEqual(sum(r["invalid"] for r in summary), 48)
            con = sqlite3.connect(next_folder/"checkpoint.sqlite3")
            rows = con.execute("SELECT * FROM samples ORDER BY phase,model,bench,method,id").fetchall()
            run(mode="RESUME", output=next_folder, **opts)
            self.assertEqual(rows, con.execute(
                "SELECT * FROM samples ORDER BY phase,model,bench,method,id").fetchall())
            con.close()
            rep = run(mode="REPORT_ONLY", output=next_folder, env_fn=no_gpu)
            self.assertEqual(rep, summary)
            self.assertTrue((next_folder/"report"/"figures"/"scaling_gsm8k.png").is_file())
            with (next_folder/"report"/"paired_comparison.csv").open() as f:
                self.assertTrue(all(int(r["pairs"]) == int(r["planned"]) for r in csv.DictReader(f)))


class RuntimeSettings(unittest.TestCase):
    def test_pilot_reduces_batch_and_main_reuses_it(self):
        from tests.test_merge import fixtures, Backend
        cfg = read_config("configs/arithmetic.yaml")
        cfg["benchmarks"]["gsm8k"].update(n=6,priorities={"14B":"P0"})
        cfg["pilot_per_cell"]=4
        calls=[]
        class OneAtATime(Backend):
            def generate(self,prompts,limit):
                calls.append((prompts[-1].split("Q:")[-1],len(prompts),limit))
                if len(prompts)>1:
                    raise RuntimeError("CUDA out of memory")
                return super().generate(prompts,limit)
        @contextmanager
        def open_one(size,cfg):
            yield OneAtATime()
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), patch("analysis.report.charts"), patch("src.experiment_runner.read_config",return_value=cfg):
            run(mode="FULL",output=Path(d)/"run",backend=open_one,loader=fixtures,env_fn=lambda:{"gpus":["fixture"]})
            self.assertTrue(any("pilot" in p and size==2 for p,size,_ in calls))
            self.assertEqual({size for p,size,_ in calls if "main" in p},{1})
            self.assertEqual({n for _,_,n in calls},{256})

    def test_token_limits_are_explicit_for_both_methods(self):
        from src.core.config import token_limit
        cfg=read_config()
        for b,limit in {"gsm8k":256,"commonsenseqa":128,"coin_flip":160,"last_letter":128}.items():
            self.assertEqual([token_limit(cfg["benchmarks"][b],m) for m in cfg["methods"]],[limit,limit])
