import csv
import io
import json
import tempfile
import unittest
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from analysis.merge_results import merge, verified_files, check_manifest, check_rows
from src.core.checkpoint import digest
from src.core.config import read_config
from src.core.interfaces import GenerationResult, Sample
from src.experiment_runner import run, code_hash
from src.symbolic.tasks import partitions


class Backend:
    info = {"device_map": {}, "load_seconds": 0, "parameters": 1}

    def generate(self, prompts, limit):
        return [GenerationResult("2 + 3 = 4. The answer is 4.", 10, 7, False, 0.05, len(prompts), [1]) for p in prompts]


@contextmanager
def backend(model, cfg):
    yield Backend()


def fixtures(b, spec, seed, pilot):
    if b in ("coin_flip", "last_letter"):
        return partitions(b, spec["n"], seed, pilot)

    def part(phase, n):
        return [Sample(f"{phase}-{i}", f"{b} fixture {phase} {i}?", "5" if b == "gsm8k" else "A",
                       {"A": "one", "B": "two"} if b == "commonsenseqa" else {}) for i in range(n)]
    return {"main": part("main", spec["n"]), "pilot": part("pilot", pilot), "smoke": part("smoke", 2)}


class Merge(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        cfg = read_config()
        for spec in cfg["benchmarks"].values():
            spec.update(n=6, priorities={"0.5B": "P0"})
        cfg["pilot_per_cell"] = 3
        self.cfg = cfg
        self.files = []
        self.enterContextCompat(patch("analysis.report.charts"))
        self.enterContextCompat(redirect_stdout(io.StringIO()))

    def enterContextCompat(self, cm):
        cm.__enter__()
        self.addCleanup(cm.__exit__, None, None, None)

    def create(self, name, benches, mode="FULL"):
        c = dict(self.cfg, benchmarks={b: self.cfg["benchmarks"][b] for b in benches})
        folder = self.root/name
        with patch("src.experiment_runner.read_config", return_value=c):
            run(mode=mode, output=folder, backend=backend,
                loader=fixtures, env_fn=lambda: {"gpus": [name]})
        return self.root/(name+"-results.zip")

    def members(self):
        return [self.create("a", ["gsm8k"]), self.create("b", ["commonsenseqa"]), self.create("c", ["coin_flip", "last_letter"])]

    def test_team_and_full_agree(self):
        exports = self.members()
        self.create("whole", self.cfg["benchmarks"])
        combined = self.root/"team"
        with patch("analysis.merge_results.read_config", return_value=self.cfg):
            meta = merge(exports, combined)
        self.assertEqual((meta["evaluated"], meta["complete"],
                         meta["heterogeneous_environments"]), (48, True, True))
        for name in ("accuracy_completion.csv", "paired_comparison.csv", "symbolic_ood_drop.csv", "calculator/accuracy.csv"):
            self.assertEqual((combined/"report"/name).read_bytes(),
                             (self.root/"whole"/"report"/name).read_bytes())
        full = json.loads((self.root/"whole"/"manifest.json").read_text())
        for entry in meta["sources"].values():
            for b, h in entry["sample_hashes"].items():
                self.assertEqual(h, digest(full["sets"][b]["main"]))
        with (combined/"report/calculator/accuracy.csv").open() as f:
            result = next(csv.DictReader(f))
        self.assertEqual((result["correct_cot"], result["correct_calculator"]), ("0", "6"))

    def test_missing_role_and_duplicate_role(self):
        z = self.create("a", ["gsm8k"])
        with patch("analysis.merge_results.read_config", return_value=self.cfg):
            for group in ([z], [z, z, z]):
                with self.assertRaises(ValueError):
                    merge(group, self.root/"team")
                self.assertFalse((self.root/"team").exists())

    def test_incompatible_metadata_and_integrity(self):
        z = self.create("a", ["gsm8k"])
        data = verified_files(z)
        m = json.loads(data["manifest.json"])
        _, lookup = check_manifest(m, self.cfg, code_hash())
        records = [json.loads(l) for l in data["report/predictions.jsonl"].splitlines()]
        for changes in ({"seed": 9}, {"model_revision": "bad"}, {"id": "outside"}, {"gold": "888"},
                        {"prompt": "tampered"}, {"phase": "pilot"}, {"correct": "yes"}):
            edited = dict(records[0], **changes)
            bad = dict(data, **{"report/predictions.jsonl": json.dumps(edited).encode()})
            with self.assertRaises(ValueError):
                check_rows(bad, m, self.cfg, lookup)
        bad = dict(data, **{"report/predictions.jsonl": b"\n".join([json.dumps(records[0]).encode()]*2)})
        with self.assertRaises(ValueError):
            check_rows(bad, m, self.cfg, lookup)
        with self.assertRaises(ValueError):
            check_manifest(m, dict(self.cfg, seed=8), code_hash())
        with self.assertRaises(ValueError):
            check_manifest(m, self.cfg, "changed evaluator")
        altered = self.root/"corrupt.zip"
        with ZipFile(z) as src, ZipFile(altered, "w") as dst:
            for n in src.namelist():
                dst.writestr(n, b"{}" if n == "manifest.json" else src.read(n))
        with self.assertRaises(ValueError):
            verified_files(altered)

    def test_incomplete_reports_have_no_imputed_values(self):
        exports = [self.create("a", ["gsm8k"], "PILOT"), self.create("b", ["commonsenseqa"]),
                   self.create("c", ["last_letter", "coin_flip"])]
        with patch("analysis.merge_results.read_config", return_value=self.cfg):
            meta = merge(exports, self.root/"team")
        self.assertEqual((meta["evaluated"], meta["complete"]), (36, False))
        with (self.root/"team/report/accuracy_completion.csv").open() as f:
            gsm = [r for r in csv.DictReader(f) if r["bench"] == "gsm8k"]
        self.assertTrue(all(r["accuracy"] == "" and r["n"] == "0" for r in gsm))

    def test_software_and_protocol_mismatch(self):
        from analysis.merge_results import LEGACY_ENGINE, settings_for_export
        from src.core.archive import export_results
        a = self.create("a", ["gsm8k"], "PILOT")
        b = self.create("b", ["commonsenseqa"], "PILOT")
        path = self.root/"b"/"manifest.json"
        manifest = json.loads(path.read_text())
        for test_case in ("software", "protocol"):
            m = json.loads(json.dumps(manifest))
            if test_case == "software":
                m["settings"]["environment"]["torch"] = "different"
            else:
                m["settings"]["engine"] = LEGACY_ENGINE
                m["settings"]["config"] = settings_for_export(
                    m["settings"]["config"], LEGACY_ENGINE, code_hash())
            m["hash"] = digest({k: v for k, v in m.items() if k != "hash"})
            path.write_text(json.dumps(m))
            export_results(path.parent)
            with patch("analysis.merge_results.read_config", return_value=self.cfg), self.assertRaisesRegex(ValueError, "protocol or software"):
                merge([a, b], self.root/"team")

    def test_legacy_settings_use_original_batch_and_scalar_limits(self):
        from analysis.merge_results import LEGACY_ENGINE, settings_for_export
        old = settings_for_export(read_config(), LEGACY_ENGINE, code_hash())
        self.assertEqual(old["pilot_per_cell"], 4)
        self.assertEqual(old["benchmarks"]["gsm8k"]["max_new_tokens"], 256)
        self.assertNotIn("pilot_batch_caps", old)
