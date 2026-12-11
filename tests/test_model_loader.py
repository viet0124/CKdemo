import unittest
from src.core.model_loader import placement
from src.core.inference import is_oom, trim_block


class HardwarePlan(unittest.TestCase):
    def test_per_device(self):
        self.assertEqual(placement([16*2**30, 8*2**30]), {0: "14848MiB", 1: "6656MiB"})
        with self.assertRaises(ValueError):
            placement([])

    def test_trim(self):
        self.assertEqual(trim_block("7.\n\nQ: 100?"), "7.")
        self.assertTrue(is_oom(RuntimeError("CUDA out of memory")))
        self.assertFalse(is_oom(ValueError("bad data")))


class StopBoundaries(unittest.TestCase):
    def test_blank_line_keeps_cot(self):
        self.assertEqual(trim_block("First step.\n\nSecond step. The answer is 5."),
                         "First step.\n\nSecond step. The answer is 5.")

    def test_question_boundary(self):
        for prefix in ("\nQ:", "\n\n  Question:", "\nq:"):
            self.assertEqual(trim_block("The answer is 2."+prefix+" another problem"),"The answer is 2.")
        self.assertEqual(trim_block("Q: a new problem"),"")
        self.assertEqual(trim_block("An inline Q: label"),"An inline Q: label")


# Lightweight deterministic doubles: exercise Engine.generate even in CPU_CHECK
# without torch/transformers. They simulate the per-row stopping and padding
# contract, not numerical equivalence of a real LLM on GPU.
class _Tensor:
    device = "cpu"

    def __init__(self, rows):
        self.rows = rows
        self.shape = (len(rows), len(rows[0]))

    def __getitem__(self, index):
        rows, cols = index
        chosen = self.rows[rows] if isinstance(rows, slice) else [self.rows[i] for i in rows]
        return _Tensor([row[cols] for row in chosen])

    def tolist(self):
        return self.rows


class _Encoding(dict):
    def __getattr__(self, name):
        return self[name]

    def to(self, device):
        if device != "cpu":
            raise AssertionError(device)
        return self


class _Tokenizer:
    pad_token_id = eos_token_id = 0  # same contract as open_model
    prompts = {"short": [100], "boundary": [101, 201, 202],
               "long": [102, 201], "inline": [103, 201, 202, 203]}
    pieces = {1: "The answer is ", 2: "5.", 3: "7.", 4: "\n", 5: "Q", 6: ":",
              7: " another problem", 8: "First step.", 9: "\n\n", 10: "Second step.",
              11: " More", 12: " work", 13: " here", 14: " Inline Q", 15: " answer",
              100: "Q: prompt", 101: "Q: prompt", 102: "Q: prompt", 103: "Q: prompt",
              201: " example", 202: " example", 203: " example"}

    def __call__(self, prompts, padding, return_tensors, add_special_tokens):
        assert padding and return_tensors == "pt" and not add_special_tokens
        rows = [self.prompts[p] for p in prompts]
        width = max(map(len, rows))
        return _Encoding(input_ids=_Tensor([[0]*(width-len(r))+r for r in rows]),
                         attention_mask=_Tensor([[0]*(width-len(r))+[1]*len(r) for r in rows]))

    def decode(self, ids, skip_special_tokens=True):
        return "".join(self.pieces[i] for i in ids if i != 0)

    def batch_decode(self, ids, skip_special_tokens=True):
        return [self.decode(row, skip_special_tokens) for row in ids.tolist()]


class _Model:
    streams = {100: [1, 2, 0], 101: [1, 3, 4, 5, 6, 7, 0],
               102: [8, 9, 10, 11, 12, 13], 103: [8, 14, 6, 15, 0]}

    def __init__(self):
        from types import SimpleNamespace
        self.config = SimpleNamespace(max_position_embeddings=64)
        self.flags = []
        self.calls = 0

    def get_input_embeddings(self):
        from types import SimpleNamespace
        return SimpleNamespace(weight=SimpleNamespace(device="cpu"))

    def generate(self, input_ids, attention_mask, do_sample, num_beams, max_new_tokens,
                 use_cache, pad_token_id, eos_token_id, stopping_criteria):
        assert not do_sample and num_beams == 1 and use_cache
        assert pad_token_id == eos_token_id == 0
        self.calls += 1
        rows = [r[:] for r in input_ids.tolist()]
        streams = [self.streams[next(i for i in r if i)] for r in rows]
        done = [False]*len(rows)
        for step in range(max_new_tokens):
            for i, (row, stream) in enumerate(zip(rows, streams)):
                token = 0 if done[i] or step >= len(stream) else stream[step]
                row.append(token)
                done[i] = done[i] or token == eos_token_id
            flags = stopping_criteria[0](_Tensor(rows), None)
            self.flags.append(list(flags))
            done = [a or b for a, b in zip(done, flags)]
            if all(done):
                break
        return _Tensor(rows)


class InferenceContract(unittest.TestCase):
    def setUp(self):
        import sys
        from contextlib import nullcontext
        from types import SimpleNamespace
        from unittest.mock import patch
        from src.core.inference import Engine
        torch = SimpleNamespace(cuda=SimpleNamespace(device_count=lambda: 0),
                                inference_mode=nullcontext, bool=bool,
                                tensor=lambda flags, **kwargs: list(flags))
        transformers = SimpleNamespace(StoppingCriteria=object, StoppingCriteriaList=list)
        self.modules = patch.dict(sys.modules, {"torch": torch, "transformers": transformers})
        self.modules.start()
        self.addCleanup(self.modules.stop)
        self.model = _Model()
        self.engine = Engine(self.model, _Tokenizer())

    def test_batch_matches_single_with_eos_and_independent_stops(self):
        from src.arithmetic.gsm8k import extract
        prompts = ["short", "boundary", "long", "inline"]
        batch = self.engine.generate(prompts, 6)
        self.assertIn([False, True, False, False], self.model.flags)
        self.assertEqual(self.model.calls, 1)
        single = [self.engine.generate([p], 6)[0] for p in prompts]
        self.assertEqual(self.model.calls, 5)
        for b, s in zip(batch, single):
            self.assertEqual((b.raw, extract(b.raw), b.input_tokens, b.output_tokens, b.truncated),
                             (s.raw, extract(s.raw), s.input_tokens, s.output_tokens, s.truncated))
            self.assertEqual((b.batch_size, s.batch_size), (4, 1))
        self.assertEqual([b.input_tokens for b in batch], [1, 3, 2, 4])
        self.assertEqual([b.output_tokens for b in batch], [2, 5, 6, 4])
        self.assertEqual([b.truncated for b in batch], [False, False, True, False])
        self.assertEqual([b.raw for b in batch], ["The answer is 5.", "The answer is 7.",
                         "First step.\n\nSecond step. More work here", "First step. Inline Q: answer"])

    def test_context_window_rejected_before_generation(self):
        self.model.config.max_position_embeddings = 8
        with self.assertRaisesRegex(ValueError, "context window"):
            self.engine.generate(["short", "inline"], 6)
        self.assertEqual(self.model.calls, 0)


class NotebookPreflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import json
        import os
        import sys
        from pathlib import Path
        from contextlib import redirect_stdout
        from io import StringIO
        repo = Path(__file__).resolve().parents[1]
        nb = json.loads((repo / "notebooks/01_arithmetic.ipynb").read_text(encoding="utf-8"))
        source = next("".join(c["source"]) for c in nb["cells"]
                      if c["cell_type"] == "code" and "def source_candidates" in "".join(c["source"]))
        cls.ns = dict(SOURCE=str(repo), CONFIG_NAME="arithmetic.yaml", RUN_MODE="CPU_CHECK")
        cwd, paths = Path.cwd(), sys.path[:]
        try:
            with redirect_stdout(StringIO()):
                exec(compile(source, "notebook preflight", "exec"), cls.ns)
        finally:
            os.chdir(cwd)
            sys.path[:] = paths

    def test_source_names_ambiguity_and_explicit_override(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        find = self.ns["source_candidates"]
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            here = root / "working"
            here.mkdir()
            inputs = root / "input"
            inputs.mkdir()
            old = inputs / "05_full_repository.zip"
            new = inputs / "05_full_repository_integrated.zip"
            new.touch()
            self.assertEqual(find("", here, inputs), [new.resolve()])
            old.touch()
            self.assertEqual(find("", here, inputs), sorted([new.resolve(), old.resolve()]))
            self.assertEqual(find(str(new), here, inputs), [new.resolve()])

    def test_mode_specific_preflight(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        validate = self.ns["validate_repo"]
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            required = ["configs/arithmetic.yaml", "configs/base.yaml", "prompts/gsm8k.json",
                        "src/core/interfaces.py", "src/arithmetic/__init__.py", "src/arithmetic/gsm8k.py",
                        "src/arithmetic/calculator.py", "src/core/inference.py", "src/core/model_loader.py",
                        "tests/test_arithmetic.py", "tests/test_calculator.py", "tests/test_model_loader.py"]
            for name in required:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            validate(root, "CPU_CHECK")
            for mode in ("SMOKE_TEST", "PILOT", "FULL", "RESUME", "REPORT_ONLY"):
                with self.subTest(mode=mode):
                    with self.assertRaisesRegex(ValueError, "src/experiment_runner.py.*src/core/archive.py"):
                        validate(root, mode)
            for name in ("src/experiment_runner.py", "src/core/archive.py", "requirements.txt"):
                (root / name).touch()
            validate(root, "PILOT")
            with self.assertRaisesRegex(ValueError, "RUN_MODE"):
                validate(root, "BAD_MODE")
            (root / "prompts/gsm8k.json").unlink()
            with self.assertRaisesRegex(ValueError, "prompts/gsm8k.json"):
                validate(root, "CPU_CHECK")

    def test_zip_extraction_uses_fresh_directory(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from zipfile import ZipFile
        import shutil
        unpack = self.ns["unpack_source"]
        with TemporaryDirectory() as tmp:
            archive = Path(tmp) / "source.zip"
            with ZipFile(archive, "w") as z:
                z.writestr("configs/arithmetic.yaml", "test")
            one = unpack(archive)
            self.addCleanup(shutil.rmtree, one, True)
            (one / "stale.txt").touch()
            two = unpack(archive)
            self.addCleanup(shutil.rmtree, two, True)
            self.assertNotEqual(one, two)
            self.assertFalse((two / "stale.txt").exists())
            self.assertEqual((two / "configs/arithmetic.yaml").read_text(), "test")
