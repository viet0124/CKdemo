from pathlib import Path
import re
import yaml
from .interfaces import ROOT


def token_limit(spec, method):
    limits = spec["max_new_tokens"]
    # Older run manifests store one shared limit.
    return limits[method] if isinstance(limits, dict) else limits


def read_config(path="configs/full_experiment.yaml"):
    path = ROOT / path

    def read(p):
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    cfg = read(path.parent / "base.yaml")
    entry = read(path)
    groups = [read(path.parent / f) for f in entry["include"]] if "include" in entry else [entry]
    benches = {}
    for group in groups:
        for name, spec in group["benchmarks"].items():
            if name in benches or min(spec["n"], spec["shots"], *(token_limit(spec, m) for m in cfg["methods"])) <= 0:
                raise ValueError(f"Invalid benchmark: {name}")
            for model, priority in spec["priorities"].items():
                if priority not in ("P0", "P1", "P2") or not re.fullmatch("[0-9a-f]{40}", cfg["model_revisions"][model]):
                    raise ValueError(f"Invalid model/priority: {model}/{priority}")
            benches[name] = spec
    cfg["benchmarks"] = benches
    if cfg["methods"] != ["standard", "cot"] or cfg["batch_size"] < 1 or cfg["pilot_per_cell"] < 2 or not 0 < cfg["budget_reserve"] < 1:
        raise ValueError("Invalid shared configuration")
    plan = cells(cfg)
    if "include" in entry and (len(plan), sum(c["n"] for c in plan)) != (entry["expected_cells"], entry["expected_generations"]):
        raise ValueError("Matrix mismatch")
    return cfg


def cells(cfg):
    jobs = [dict(model=model, bench=name, method=method, priority=priority, n=b["n"])
            for name, b in cfg["benchmarks"].items()
            for model, priority in b["priorities"].items() for method in cfg["methods"]]
    return sorted(jobs, key=lambda c: (c["priority"], float(c["model"][:-1]), c["bench"], c["method"] != "standard"))
