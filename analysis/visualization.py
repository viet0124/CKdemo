from collections import defaultdict
from pathlib import Path


def charts(summary, pairs, strata, folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    palette = {"standard": "#2666a8", "cot": "#cf631b"}

    def dots(name, rows, value, title, ylabel, group, xkey, xlabel, interval=False):
        data = [r for r in rows if r["complete"] and r.get(value) is not None]
        if not data:
            return
        fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
        groups = defaultdict(list)
        for r in data:
            groups[group(r)].append(r)
        for j, (label, points) in enumerate(sorted(groups.items())):
            xs = [xkey(r) for r in points]
            ys = [r[value] for r in points]
            color = palette.get(label, None)
            err = None
            if interval:
                err = [[max(0, r[value]-r["lo"]) for r in points],
                       [max(0, r["hi"]-r[value]) for r in points]]
            ax.errorbar(xs, ys, yerr=err, fmt=["o", "s", "^", "D", "x", "v", "P", "*"][j % 8], linestyle="none",
                        alpha=.8, capsize=2, color=color, label=label)
        sizes = sorted({r.get("n", r.get("pairs")) for r in data})
        ax.set(title=title+"  ·  n="+"/".join(map(str, sizes)), xlabel=xlabel, ylabel=ylabel)
        ax.grid(axis="y", alpha=.2)
        ax.legend(loc="best", fontsize=7, ncol=2)
        fig.savefig(folder/(name+".png"), dpi=165)
        plt.close(fig)

    def size(r): return float(r["model"][:-1])
    def method(r): return r["method"]
    def both(r): return r["bench"]+" / "+r["method"]
    for bench in sorted({r["bench"] for r in summary}):
        dots("scaling_"+bench, [r for r in summary if r["bench"] == bench], "accuracy", bench+" · model scaling",
             "Accuracy (%)", method, size, "Qwen2.5 Base (B)", True)
    for name, field, title, unit in [
        ("standard_vs_cot", "accuracy", "Standard / CoT", "Accuracy (%)"),
        ("time", "seconds_mean", "Inference", "Seconds per sample (amortized)"),
        ("vram", "peak_mib", "Peak allocated memory", "MiB on busiest GPU"),
        ("tokens", "tokens_mean", "Generated output", "Tokens per sample"),
        ("invalid", "invalid_pct", "Invalid answers", "Invalid (%)"),
            ("errors", "wrong_pct", "Valid but incorrect answers", "Wrong (%)")]:
        dots(name, summary, field, title, unit, both, size, "Qwen2.5 Base (B)")
    dots("gain", [r for r in pairs if not r["length"]], "gain_pp", "Paired CoT improvement", "Percentage points",
         lambda r: r["bench"], size, "Qwen2.5 Base (B)", True)
    dots("length", strata, "accuracy", "Length generalization", "Accuracy (%)",
         lambda r: r["bench"]+" "+r["model"]+" "+r["method"], lambda r: r["length"], "Steps / words", True)
    dots("domain", strata, "accuracy", "In-domain (2) and OOD (3, 4)", "Accuracy (%)",
         lambda r: r["bench"]+" "+r["method"]+" "+str(r["length"]), size, "Qwen2.5 Base (B)", True)
    domains = {"gsm8k": "Arithmetic", "commonsenseqa": "Commonsense",
               "coin_flip": "Symbolic", "last_letter": "Symbolic"}
    dots("domains", summary, "accuracy", "Reasoning domains by benchmark", "Accuracy (%)",
         lambda r: domains[r["bench"]]+" / "+both(r), size, "Qwen2.5 Base (B)")
