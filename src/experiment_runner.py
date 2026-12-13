"""One entry point for member notebooks, Kaggle Run All and read-only reporting."""
from collections import defaultdict
from dataclasses import asdict
from itertools import groupby
import json
import math
from pathlib import Path
import time

from analysis.report import report, csv_out
from src.core.archive import snapshot, export_results
from src.core.checkpoint import Checkpoint, digest, exclusive, packed, write_atomic
from src.core.config import read_config, cells, token_limit
from src.core.dataset_loader import load
from src.core.evaluator import evaluate
from src.core.inference import is_oom
from src.core.interfaces import ROOT, Sample
from src.core.logger import event
from src.core.model_loader import environment, open_model
from src.core.prompt_builder import build

MODES = {"FULL", "RESUME", "PILOT", "SMOKE_TEST", "REPORT_ONLY"}


def code_hash():
    files = sorted([*(ROOT/"src").rglob("*.py"), *(ROOT/"prompts").glob("*.json")])
    return digest({p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8").replace("\r\n", "\n") for p in files})


def manifest_for(folder, cfg, env, loader):
    path = folder/"manifest.json"
    # Host RAM can vary across otherwise compatible Kaggle sessions.
    signature_env = {k: v for k, v in env.items() if k != "ram_bytes"}
    settings = dict(config=cfg, engine=code_hash(), environment=signature_env)
    if path.exists():
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if packed(manifest["settings"]) != packed(settings):
            raise ValueError(
                "Khác cấu hình, mã nguồn hoặc môi trường. Chọn OUTPUT mới hoặc phục hồi cấu hình cũ.")
    else:
        sets = {}
        for name, spec in cfg["benchmarks"].items():
            parts = loader(name, spec, cfg["seed"], cfg["pilot_per_cell"])
            sets[name] = {p: [asdict(x) for x in v] for p, v in parts.items()}
            if len(parts["main"]) != spec["n"] or len({s.question for group in parts.values() for s in group}) != sum(map(len, parts.values())):
                raise ValueError(f"Partition or overlap error: {name}")
            for s in parts["main"][:1]:
                build(name, s, "cot", spec["shots"])
        manifest = dict(settings=settings, sets=sets)
        manifest["hash"] = digest(manifest)
        write_atomic(path, packed(manifest))
    if manifest["hash"] != digest({k: v for k, v in manifest.items() if k != "hash"}):
        raise ValueError("Damaged sample manifest")
    return manifest


def pilot_table(db, cfg):
    rows = db.rows("pilot")
    records = []
    for job in cells(cfg):
        sample = [r for r in rows if all(r[k] == job[k] for k in ("model", "bench", "method"))]
        sec = sum(r["seconds"] for r in sample)
        if not sec:
            continue
        n = len(sample)
        done = db.ids("main", job["model"], job["bench"], job["method"])
        records.append(dict(**job, pilot_n=n, seconds_per_sample=sec/n, samples_per_minute=60*n/sec,
                            output_tokens_per_second=sum(r["output_tokens"] for r in sample)/sec,
                            estimated_remaining_seconds=(job["n"]-len(done))*sec/n,
                            input_tokens=sum(r["input_tokens"] for r in sample), output_tokens=sum(r["output_tokens"] for r in sample),
                            tested_batch=max(r["batch_size"] for r in sample),
                            selected_batch=1 if any(r.get("batch_answer_mismatch") for r in sample) else max(r["batch_size"] for r in sample),
                            token_limit=token_limit(cfg["benchmarks"][job["bench"]], job["method"]),
                            batch_sizes=",".join(map(str, sorted({r["batch_size"] for r in sample}))),
                            peak_mib=max(max(r["peak_mib"], default=0) for r in sample),
                            invalid_rate=sum(r["answer"] is None for r in sample)/n,
                            truncation_rate=sum(r["truncated"] for r in sample)/n,
                            load_seconds=sample[0]["model_info"]["load_seconds"]))
    return records


class BudgetStop(Exception):
    pass


def run(config="configs/full_experiment.yaml", mode="FULL", hours=3.0, output="outputs/full",
        *, backend=open_model, loader=load, env_fn=environment):
    mode = mode.upper()
    if mode not in MODES:
        raise ValueError(mode)
    folder = Path(output).resolve()
    if mode in {"REPORT_ONLY", "RESUME"} and not all((folder/f).is_file() for f in ("manifest.json", "checkpoint.sqlite3")):
        raise FileNotFoundError("Cần thư mục checkpoint đã khôi phục.")
    folder.mkdir(parents=True, exist_ok=True)
    with exclusive(folder):
        if mode == "REPORT_ONLY":
            m = json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
            if m["hash"] != digest({k: v for k, v in m.items() if k != "hash"}):
                raise ValueError("Damaged manifest")
            db = Checkpoint(folder, m["hash"])
            try:
                summary = report(folder, db, m["settings"]["config"])
                export_results(folder)
                return summary
            finally:
                db.close()
        cfg = read_config(config)
        if not math.isfinite(hours) or hours <= 0:
            raise ValueError("Nhập số giờ GPU còn dùng được cho phiên này.")
        deadline = time.monotonic()+hours*3600*(1-cfg["budget_reserve"])
        env = env_fn()
        event(folder, "environment", **env)
        m = manifest_for(folder, cfg, env, loader)
        sets = {b: {p: [Sample(**s) for s in v] for p, v in parts.items()}
                for b, parts in m["sets"].items()}
        db = Checkpoint(folder, m["hash"])
        try:
            runner = Session(folder, cfg, m["hash"], env, sets, db, deadline, backend)
            try:
                runner.execute(mode)
            except BudgetStop:
                event(folder, "budget_stop")
            finally:
                # Preserve a checkpoint even if a figure library or export fails.
                snapshot(folder)
                summary = report(folder, db, cfg)
                csv_out(folder/"pilot_budget.csv", pilot_table(db, cfg))
                export_results(folder)
                path = snapshot(folder)
                print(
                    f"{sum(r['n'] for r in summary)} / {sum(r['planned'] for r in summary)} official outputs | {path}")
            return summary
        finally:
            db.close()


class Session:
    def __init__(self, folder, cfg, signature, env, sets, db, deadline, backend):
        self.folder, self.cfg, self.signature, self.env = folder, cfg, signature, env
        self.sets, self.db, self.deadline, self.backend = sets, db, deadline, backend
        self.plan = cells(cfg)
        self.next_backup = time.monotonic()+240
        self.unavailable = set()
        self.rate = {}
        self.batch_caps = {}

    def check_time(self, estimate=0):
        if time.monotonic()+estimate >= self.deadline:
            raise BudgetStop()
        if time.monotonic() >= self.next_backup:
            snapshot(self.folder)
            self.next_backup = time.monotonic()+240

    def pending(self, phase, job):
        done = self.db.ids(phase, job["model"], job["bench"], job["method"])
        return [s for s in self.sets[job["bench"]][phase] if s.id not in done]

    def execute(self, mode):
        smoke = [j for j in self.plan if j["model"] in {"0.5B", "14B"}]
        # Group diagnostic stages by size so each model is loaded only once in preflight.
        for size in ("0.5B", "14B", "3B", "1.5B", "7B"):
            tasks = [("smoke", j) for j in smoke if j["model"] == size]
            if mode != "SMOKE_TEST":
                tasks += [("pilot", j) for j in self.plan if j["model"] == size]
            self.group(size, tasks)
        if mode in {"SMOKE_TEST", "PILOT"}:
            return
        estimates = pilot_table(self.db, self.cfg)
        csv_out(self.folder/"pilot_budget.csv", estimates)
        event(self.folder, "pilot_forecast", measured_cells=len(estimates), planned_cells=len(self.plan),
              hours_for_measured_remaining=round(
                  sum(r["estimated_remaining_seconds"] for r in estimates)/3600, 3),
              available_hours=round(max(0, self.deadline-time.monotonic())/3600, 3))
        self.batch_caps = {(r["model"], r["bench"], r["method"]): r["selected_batch"] for r in estimates}
        self.rate = {(r["model"], r["bench"], r["method"]): r["seconds_per_sample"] for r in estimates}
        for (_, size), jobs in groupby(self.plan, key=lambda j: (j["priority"], j["model"])):
            ready = []
            for j in jobs:
                if any(self.pending("pilot", dict(j, method=method)) for method in self.cfg["methods"]):
                    event(self.folder, "deferred_no_complete_pilot",
                          model=size, bench=j["bench"], method=j["method"])
                else:
                    ready.append(("main", j))
            self.group(size, ready)

    def group(self, size, tasks):
        work = [(phase, j) for phase, j in tasks if self.pending(phase, j)]
        if not work or size in self.unavailable:
            return
        self.check_time()
        context = self.backend(size, self.cfg)
        try:
            engine = context.__enter__()
        except Exception as exc:
            self.unavailable.add(size)
            event(self.folder, "model_load_error", model=size, error=repr(exc))
            for phase, j in work:
                self.fail(phase, j, self.pending(phase, j), "model_load_error", exc)
            return
        try:
            event(self.folder, "model_ready", model=size, **engine.info)
            for phase, j in work:
                if phase != "main":
                    self.cell(phase, j, engine)
            by_bench = defaultdict(list)
            for phase, j in work:
                if phase == "main":
                    by_bench[j["bench"]].append(j)
            for jobs in by_bench.values():
                blocked = set()
                while True:
                    active = [j for j in jobs if j["method"] not in blocked and self.pending("main", j)]
                    if not active:
                        break
                    for j in active:
                        if not self.cell("main", j, engine, limit=16):
                            blocked.add(j["method"])
        finally:
            context.__exit__(None, None, None)

    def metadata(self, phase, j, sample):
        bench = j["bench"]
        spec = self.cfg["benchmarks"][bench]
        return dict(experiment_id=f"{self.signature[:12]}-{phase}-{j['model']}-{bench}-{j['method']}",
                    configuration_hash=self.signature, phase=phase, model=j["model"], model_id="Qwen/Qwen2.5-"+j["model"],
                    model_revision=self.cfg["model_revisions"][j["model"]
                                                               ], bench=bench, method=j["method"],
                    seed=self.cfg["seed"], dataset=spec["dataset"], dataset_revision=spec["revision"], split=spec["split"],
                    **asdict(sample))

    def fail(self, phase, job, samples, reason, exc):
        for s in samples:
            self.db.put(dict(**self.metadata(phase, job, s),
                        status=reason, error=repr(exc)), failed=True)

    def cell(self, phase, j, engine, limit=None):
        spec = self.cfg["benchmarks"][j["bench"]]
        todo = self.pending(phase, j)[:limit]
        index = 0
        measure = (j["model"], j["bench"], j["method"])
        cap = min(self.cfg["batch_size"], self.cfg["pilot_batch_caps"][j["model"]])
        if phase == "pilot":
            batch = 1
        elif phase == "main":
            batch = self.batch_caps[measure]
        else:
            batch = 1 if j["model"] == "14B" else min(cap, 2)
        max_tokens = token_limit(spec, j["method"])
        while index < len(todo):
            group = todo[index:index+batch]
            self.check_time(len(group)*self.rate.get(measure, 0))
            prompts = [build(j["bench"], s, j["method"], spec["shots"]) for s in group]
            oom = False
            mismatch = False
            try:
                outputs = engine.generate(prompts, max_tokens)
                if len(outputs) != len(group):
                    raise ValueError("Incomplete generation batch")
                if len(group) > 1 and ((phase == "smoke" and index == 0) or (phase == "pilot" and index == 1)):
                    single = engine.generate(prompts[:1], max_tokens)[0]
                    mismatch = evaluate(j["bench"], group[0], single).answer != evaluate(j["bench"], group[0], outputs[0]).answer
                    event(self.folder, "batch_single_check", model=j["model"], bench=j["bench"], method=j["method"],
                          raw_equal=single.raw == outputs[0].raw, answer_equal=not mismatch)
                    if mismatch and phase == "pilot":
                        cap = 1
            except Exception as exc:
                if is_oom(exc) and len(group) > 1:
                    batch = max(1, len(group)//2)
                    cap = batch
                    if phase == "main":
                        self.batch_caps[measure] = batch
                    oom = True
                    event(self.folder, "smaller_batch", model=j["model"], bench=j["bench"], batch=batch)
                else:
                    self.fail(phase, j, group, "inference_error", exc)
                    event(self.folder, "inference_error", model=j["model"], error=repr(exc))
                    # Avoid repeating a failing kernel for hundreds of remaining samples.
                    return False
            if oom:
                import gc
                gc.collect()
                try:
                    import torch
                    torch.cuda.empty_cache()
                except ImportError:
                    pass
                continue
            for s, prompt, r in zip(group, prompts, outputs, strict=True):
                ev = evaluate(j["bench"], s, r)
                rec = dict(**self.metadata(phase, j, s), prompt=prompt, **asdict(r), **asdict(ev),
                           batch_answer_mismatch=mismatch, quantization="nf4", compute_dtype=self.cfg["dtype"], model_info=engine.info, gpus=self.env["gpus"],
                           decoding=dict(do_sample=False, num_beams=1, max_new_tokens=max_tokens, use_cache=True))
                self.db.put(rec)
            index += len(group)
            if phase == "pilot":
                batch = min(cap, batch * 2)
            if index % 40 == 0 or index == len(todo):
                print(phase, j["model"], j["bench"], j["method"], index, "/", len(todo), flush=True)
        return True
