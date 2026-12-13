from collections import Counter
import csv
import io
import json
from statistics import mean
from src.core.checkpoint import write_atomic
from src.core.config import cells
from .statistics import wilson, paired
from .visualization import charts
from .compare_with_paper import comparison


def csv_out(path, rows, fields=None):
    rows = list(rows)
    with io.StringIO() as s:
        if rows or fields:
            fields = fields or list(dict.fromkeys(k for row in rows for k in row))
            writer = csv.DictWriter(s, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        write_atomic(path, s.getvalue())


def summarize(rows, failures, planned):
    n = len(rows)
    k = sum(r["correct"] for r in rows)
    statuses = Counter(r["status"] for r in rows)
    invalid = n-k-statuses["wrong"]
    lo, hi = wilson(k, n)
    seconds = sum(r["seconds"] for r in rows)
    return dict(planned=planned, n=n, pending=planned-n, complete=n == planned, correct=k,
                incorrect=n-k, wrong=statuses["wrong"], invalid=invalid, technical=len(failures),
                truncated=sum(r["truncated"] for r in rows), accuracy=100*k/n if n else None, lo=lo, hi=hi,
                invalid_pct=100*invalid/n if n else None, wrong_pct=100*statuses["wrong"]/n if n else None,
                truncation_pct=100*sum(r["truncated"] for r in rows)/n if n else None,
                seconds=seconds, seconds_mean=seconds/n if n else None,
                output_tokens=sum(r["output_tokens"] for r in rows), tokens_mean=mean(r["output_tokens"] for r in rows) if n else None,
                peak_mib=max((max(r["peak_mib"], default=0) for r in rows), default=None))


def report(folder, db, cfg):
    rows = db.rows("main")
    failures = db.rows("main", True)
    out = folder/"report"
    out.mkdir(exist_ok=True)
    for filename, records in (("predictions", rows), ("technical_errors", failures), ("pilot", db.rows("pilot")), ("smoke", db.rows("smoke"))):
        write_atomic(out/(filename+".jsonl"),
                     "".join(json.dumps(r, ensure_ascii=False)+"\n" for r in records))
    for phase in ("smoke", "pilot"):
        write_atomic(out/(phase+"_technical_errors.jsonl"),
                     "".join(json.dumps(r, ensure_ascii=False)+"\n" for r in db.rows(phase, True)))
    return render(out, cfg, json.loads((folder/"manifest.json").read_text(encoding="utf-8"))["sets"], rows, failures)


def render(out, cfg, sets, rows, failures):
    """Shared reporting from main-phase observations, including CPU-only team aggregation."""
    columns = ("model", "model_id", "model_revision", "bench", "split", "dataset_revision", "method",
               "id", "length", "question", "gold", "raw", "answer", "correct", "status", "truncated",
               "input_tokens", "output_tokens", "seconds", "batch_size", "configuration_hash")
    csv_out(out/"predictions.csv", ({k:r[k] for k in columns} for r in rows), columns)
    if "gsm8k" in cfg["benchmarks"]:
        from src.arithmetic.calculator import export
        spec = cfg["benchmarks"]["gsm8k"]
        export(rows, out/"calculator", {model: spec["n"] for model in spec["priorities"]})
    summary, strata, pairs = [], [], []
    for job in cells(cfg):
        model, bench, method = (job[k] for k in ("model", "bench", "method"))
        def matches(r): return r["model"] == model and r["bench"] == bench
        target = [r for r in rows if matches(r) and r["method"] == method]
        failed = [r for r in failures if matches(r) and r["method"] == method]
        lengths = [0, 2, 3, 4] if bench in ("last_letter", "coin_flip") else [0]
        for length in lengths:
            def take(r): return not length or r["length"] == length
            expected = job["n"]//3 if length else job["n"]
            group = [r for r in target if take(r)]
            details = summarize(group, [r for r in failed if take(r)], expected)
            (strata if length else summary).append(
                dict(model=model, bench=bench, method=method, length=length, **details))
            if method == "standard":
                comp = [r for r in rows if matches(r) and r["method"] == "cot" and take(r)]
                stats = paired({r["id"]: r["correct"] for r in group},
                               {r["id"]: r["correct"] for r in comp})
                pairs.append(dict(model=model, bench=bench, length=length, planned=expected, complete=stats["pairs"] == expected,
                                  standard_pct=100*sum(r["correct"] for r in group) /
                                  expected if len(group) == expected else None,
                                  cot_pct=100*sum(r["correct"] for r in comp) /
                                  expected if len(comp) == expected else None,
                                  seconds=sum(r["seconds"] for r in group+comp), **stats))
    csv_out(out/"accuracy_completion.csv", summary)
    csv_out(out/"symbolic_lengths.csv", strata)
    domain_drop = []
    for point in strata:
        if point["length"] == 2:
            continue
        base = next(r for r in strata if r["length"] == 2 and all(
            r[k] == point[k] for k in ("model", "bench", "method")))
        comparable = base["complete"] and point["complete"]
        domain_drop.append(dict(model=point["model"], bench=point["bench"], method=point["method"],
                                ood_length=point["length"], in_domain_n=base["n"], ood_n=point["n"], complete=comparable,
                                accuracy_drop_pp=base["accuracy"]-point["accuracy"] if comparable else None))
    csv_out(out/"symbolic_ood_drop.csv", domain_drop)
    diversity = []
    for bench, parts in sets.items():
        if bench in ("last_letter", "coin_flip"):
            freq = Counter((s["length"], s["pattern"]) for s in parts["main"])
            diversity.extend(
                dict(bench=bench, length=k[0], pattern=k[1], samples=v) for k, v in sorted(freq.items()))
    csv_out(out/"symbolic_pattern_counts.csv", diversity)
    csv_out(out/"paired_comparison.csv", pairs)
    csv_out(out/"paper_comparison.csv", comparison(pairs))
    csv_out(out/"error_review.csv", (dict(model=r["model"], bench=r["bench"], method=r["method"], id=r["id"],
                                          status=r["status"], gold=r["gold"], answer=r["answer"], question=r["question"], output=r["raw"],
                                          manual_category="", note="") for r in rows if not r["correct"]))
    counts = Counter((r["bench"], r["model"], r["method"], r["status"]) for r in rows)
    csv_out(out/"error_counts.csv",
            (dict(bench=k[0], model=k[1], method=k[2], status=k[3], n=v) for k, v in counts.items()))
    charts(summary, pairs, strata, out/"figures")
    return summary
